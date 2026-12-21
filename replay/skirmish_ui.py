"""The skirmish controller shared by the Viewer callbacks and the tests.

Every method is the callback body the Viewer's skirmish buttons and the
Canvas ground click invoke; the Viewer only supplies widgets (a label, the
training toggle button) and the redraw callback. Tests drive the same
methods with a recording test UI, so the verified path is the registered
one, not a parallel simulator.

One displayed battle lives at a time in ``state['skirmish']``; markers,
ground routing and the battle label all read that same object.
"""
import time

# Everything a training skirmish may mutate outside its own battle object:
# the hero's executor fields, the shared occupancy snapshot, the combat AP
# state it binds and the save-derived cast record. A snapshot restores
# exactly these; the battle object itself lives in state['skirmish'].
_SNAPSHOT_KEY = 'skirmish_training_snapshot'
_MOVEMENT_FIELDS = (
    'current_cell', 'next_cell', '_cell_pending', 'destination', 'route',
    'route_index', 'intermediate_target', 'route_retry', 'route_error',
    'moving', 'turning', '_turn_target', '_turn_sign', 'velocity',
    'tick_ms', 'heading', '_last_tick', '_next_world', '_stop_world',
    'camera', 'camera_follow_enabled')
_COMBAT_FIELDS = ('ap', 'max_ap', 'accumulator', 'turn_active', 'reach',
                  'stopped')


def _capture_training_snapshot(state, movement):
    snap = {'saved_cast': state.get('saved_cast'),
            'skirmish': state.get('skirmish'),
            'cast_index': state.get('cast_index'),
            # the native-shape effect records and their provenance are
            # written copy-on-write, so a captured reference never
            # mutates under the snapshot
            'demo_cast_effects': state.get('demo_cast_effects'),
            'demo_cast_effect_sources':
                state.get('demo_cast_effect_sources'),
            'demo_cast_effect_totals':
                state.get('demo_cast_effect_totals'),
            'combined_effect_totals':
                state.get('combined_effect_totals')}
    if movement is not None:
        world = movement.route_world
        snap['movement'] = {name: getattr(movement, name)
                            for name in _MOVEMENT_FIELDS}
        snap['float_world'] = movement.controlled.float_world
        snap['occupancy'] = dict(world.occupancy)
        snap['control_cell'] = getattr(world, 'control_cell', None)
        snap['combat'] = movement.combat
        snap['combat_fields'] = (
            None if movement.combat is None else
            {name: getattr(movement.combat, name)
             for name in _COMBAT_FIELDS})
    return snap


def _restore_training_snapshot(state, movement, snap):
    state['saved_cast'] = snap['saved_cast']
    state['skirmish'] = snap['skirmish']
    state['cast_index'] = snap['cast_index']
    state['demo_cast_effects'] = snap.get('demo_cast_effects')
    state['demo_cast_effect_sources'] = snap.get(
        'demo_cast_effect_sources')
    state['demo_cast_effect_totals'] = snap.get('demo_cast_effect_totals')
    state['combined_effect_totals'] = snap.get('combined_effect_totals')
    if movement is None or 'movement' not in snap:
        return
    world = movement.route_world
    for name, value in snap['movement'].items():
        setattr(movement, name, value)
    movement.controlled.float_world = snap['float_world']
    world.occupancy = dict(snap['occupancy'])
    if snap['control_cell'] is not None:
        world.control_cell = snap['control_cell']
    movement.combat = snap['combat']
    if snap['combat_fields'] is not None and movement.combat is not None:
        for name, value in snap['combat_fields'].items():
            setattr(movement.combat, name, value)


# PORT_ONLY display intervals of the stepped NPC attack presentation,
# in the caller's monotonic milliseconds. They pace the READOUT only: the
# walker clock and its 53/54/636/637 ms boundaries are untouched.
NPC_ATTACK_DECISION_MS = 400
NPC_ATTACK_RESULT_MS = 800
# PORT_ONLY frame schedule of the attack display (one sheet column per
# 85 ms): columns 0..4 in the decision window (0,85,170,255,340 - the fifth
# interval is shortened to 60 ms by the 400 ms window), columns 5..11 from
# the actual result (0..510), then the standing pose from 595 ms to the end
# of the 800 ms result window. A Viewer convention, not a native mapping.
NPC_ATTACK_FRAME_MS = 85
# PORT_ONLY hero counter-attack presentation: 12 columns of the ss_attack
# row, one per 85 ms of the command's own monotonic clock (c0 at
# publication, c11 from 935 to 1019, the end at 1020). The sheet constants
# live in training_wear (ATTACK_*); this is only the shared display pace.
HERO_ATTACK_COLUMNS = 12
HERO_ATTACK_FRAME_MS = 85
HERO_ATTACK_END_MS = HERO_ATTACK_COLUMNS * HERO_ATTACK_FRAME_MS


def hero_reaction(packet):
    """The hero's reaction to one complete step_attack packet.

    PORT_ONLY training classifier, created once at the publication of the
    packet: the hero's death in this packet wins over everything (a packet
    with death is never first a suffer), a positive-damage hit on the hero
    without death is a suffer. A miss, a refusal, zero damage, another
    target, an approach, a target choice or an end turn has no reaction.
    It reads the packet's own recorded fields - never the attack label.
    """
    if any(e.get('death') == 'hero' for e in packet):
        return 'die'
    for event in packet:
        if (event.get('hit') and event.get('tgt') == 'hero'
                and (event.get('dmg') or 0) > 0):
            return 'suffer'
    return None


def attack_display_frame(stage, elapsed):
    """Column of the PORT_ONLY attack display, or None for standing."""
    if elapsed is None or elapsed < 0:
        return None
    if stage == 'decision':
        return min(4, elapsed // NPC_ATTACK_FRAME_MS)
    if stage == 'result':
        if elapsed >= 595:
            return None
        return 5 + min(6, elapsed // NPC_ATTACK_FRAME_MS)
    return None


class SkirmishUI:
    """Own the displayed skirmish, its training mode and its readout."""

    def __init__(self, state, movement, *, label=None, training_button=None,
                 refresh=None, presentation=None):
        self.state = state
        self.movement = movement
        self.label = label
        self.training_button = training_button
        self.refresh = refresh
        self.presentation = presentation

    # -- widgets -----------------------------------------------------
    def _retain_shot(self, report):
        """The last hero shot text, kept through the NPC response.

        A publication carrying a new hero attack line replaces the
        retained text; every other publication gets it appended to its
        details, so the NPC stages cannot silently replace the player's
        result. It is cleared when the response finishes or Training
        ends, never leaking into a later action or battle.
        """
        lines = (report or '').splitlines()
        if any(line.startswith('hero attack vs ') for line in lines):
            self.state['skirmish_last_shot'] = report
            return report
        return self.state.get('skirmish_last_shot')

    def _show(self, text):
        # The first line is the compact status; the resolver report below
        # it goes to the scrollable details label when the Viewer has one.
        # The training wear detail (active appearance, source, static pose,
        # conditional profile, RGB565, conditional support - or the refusal
        # reason) rides with the details; it never changes the main line.
        main, _, report = text.partition('\n')
        wear = self.state.get('training_wear_detail')
        shot = self._retain_shot(report)
        parts = []
        if report:
            parts.append(report)
        if shot and shot not in (report or ''):
            parts.append(shot)
        if wear:
            parts.append(wear)
        shown = '\n'.join(parts)
        display = main + (('\n' + shown) if shown else '')
        report_label = self.state.get('skirmish_report_label')
        if self.label is not None:
            self.label.configure(text=main)
        if report_label is not None:
            report_label.configure(text=shown)
        elif self.label is not None and shown:
            self.label.configure(text=display)
        # the last published status and its raw details: a refusal repeats
        # them instead of erasing them (the controller is re-created per
        # callback, so they live in the shared state)
        self.state['skirmish_last_main'] = main
        self.state['skirmish_last_report'] = report

    def _show_wait(self, short):
        """Explain a wait without erasing the last result.

        The compact line keeps the last published status (round, turn,
        LIFE, AP) with a short wait suffix, and the details keep their text
        with the reason first. Nothing is replayed, predicted or debited.
        """
        last_main = self.state.get('skirmish_last_main') or ''
        last_report = self.state.get('skirmish_last_report') or ''
        wear = self.state.get('training_wear_detail')
        main = ('%s | wait: %s' % (last_main, short)) if last_main else short
        if self.label is not None:
            self.label.configure(text=main)
        report_label = self.state.get('skirmish_report_label')
        shot = self.state.get('skirmish_last_shot')
        parts = ['wait: ' + short]
        if last_report:
            parts.append(last_report)
        if shot and shot not in (last_report or ''):
            parts.append(shot)
        if wear:
            parts.append(wear)
        if report_label is not None:
            report_label.configure(text='\n'.join(parts))
        elif self.label is not None and (last_report or wear):
            self.label.configure(text=main + '\n' + '\n'.join(parts))

    def _button(self, text):
        if self.training_button is not None:
            self.training_button.configure(text=text)

    def _handover_pending(self, sk):
        """Whether the hero's spent AP has queued a turn handover.

        Live admission only: the hero is current, its AP is zero and the
        battle is not over - the turn is leaving, whether the handover is
        still in the shot's presentation or already the NPC run. A hero
        turn with AP left, an NPC turn and a finished battle carry no
        note.
        """
        from combat_sim import battle_over
        st = sk['state']
        if sk.get('current') != 'hero' or st['pools']['hero'][1] > 0:
            return False
        return not battle_over(st)

    def _handover_note(self, sk):
        """The compact-line suffix: an AP-zero turn that is leaving is not
        a playable hero turn."""
        return ' | handover pending' if self._handover_pending(sk) else ''

    def _refresh(self):
        if self.refresh is not None:
            self.refresh()

    def training(self):
        return bool(self.state.get('skirmish_training'))

    def _guard(self, what, fn):
        # One error surface for every registered callback: the failure is
        # shown on the label and still raised (Tk prints it; a test fails).
        try:
            return fn()
        except Exception as exc:
            self._show('Skirmish %s error: %r' % (what, exc))
            raise

    # -- lifecycle ---------------------------------------------------
    def reset(self, reason=None):
        """Drop the displayed battle and every binding that points at it.

        Semantics: ``state['skirmish']`` becomes None, so the markers
        vanish, ground clicks stop being owned by the battle, and the
        next :meth:`ensure` builds a fresh state from the save (new
        pools, walkers and positions - nothing is carried over). The
        movement executor keeps its last synced arrangement until that
        rebuild re-syncs it from the save's placement; no occupancy is
        silently rolled back.
        """
        self._cancel_walk()
        self._cancel_npc_turn()
        self.state['skirmish'] = None
        if reason is not None:
            self._show(reason)

    def _end_training(self, reason):
        """Leave training: restore the snapshot whole and turn everything off.

        The restore covers the save cast record, the displayed battle, the
        hero's cell/float position, route, heading and combat AP state and
        the occupancy arrangement. A snapshot that is already gone (a new
        save was loaded) restores nothing - the new save is never
        overwritten by an old snapshot.
        """
        self._cancel_walk()
        self._cancel_npc_turn()
        # The shot's presentation (and any pending handover it carries)
        # belongs to the session that ends here: a late tick must not
        # finish it in a later training.
        self.state['hero_attack'] = None
        snapshot = self.state.pop(_SNAPSHOT_KEY, None)
        self.state['skirmish_training'] = False
        self.state.pop('move_preview_cache', None)
        self.state['training_wear_detail'] = None
        self._button('Training skirmish: off')
        if snapshot is not None:
            _restore_training_snapshot(self.state, self.movement, snapshot)
        else:
            self.state['skirmish'] = None
            self.state.pop('demo_cast_effects', None)
            self.state.pop('demo_cast_effect_sources', None)
            self.state.pop('demo_cast_effect_totals', None)
            self.state.pop('combined_effect_totals', None)
        self._show(reason)
        self.state.pop('skirmish_last_shot', None)
        self._refresh()

    def discard(self, reason=None):
        """Forget the training and its snapshot WITHOUT restoring it.

        Used when a different save is loaded: the old snapshot belongs to
        the old save and must never be laid over the new entries.
        """
        self._cancel_walk()
        self._cancel_npc_turn()
        self.state['hero_attack'] = None
        self.state.pop(_SNAPSHOT_KEY, None)
        self.state['skirmish_training'] = False
        self.state.pop('move_preview_cache', None)
        self.state['skirmish'] = None
        self.state.pop('demo_cast_effects', None)
        self.state.pop('demo_cast_effect_sources', None)
        self.state.pop('demo_cast_effect_totals', None)
        self.state.pop('combined_effect_totals', None)
        self.state['training_wear_detail'] = None
        self._button('Training skirmish: off')
        if reason is not None:
            self._show(reason)
        self.state.pop('skirmish_last_shot', None)
        # The discarded battle is no longer hoverable: repaint the frame
        # state (hint/cursor) instead of leaving the last preview behind.
        self._refresh()

    def ensure(self):
        """Build and bind the displayed battle from the loaded save, or None.

        The single construction point: pools/ammo from saved_cast and the
        worn weapon, positions/route world from the save's placement on
        the loaded map, and (training mode) the declared PORT_ONLY inputs.
        A refusal is shown verbatim and leaves no battle.
        """
        from combat_sim import new_skirmish
        from input_play import skirmish_inputs
        sk = self.state.get('skirmish')
        if sk is not None:
            return sk
        kwargs, refusal = skirmish_inputs(
            self.state, movement=self.movement, training=self.training())
        if kwargs is None:
            self._show(refusal)
            return None
        sk = new_skirmish(**kwargs)
        self.state['skirmish'] = sk
        return sk

    def toggle_training(self):
        return self._guard('toggle', self._toggle_training)

    def _toggle_training(self):
        """Switch the declared PORT_ONLY training inputs on/off.

        Turning ON proves the scene BEFORE any click: the battle is created
        and bound now, so the first ground click is routed to it and the
        initial markers are drawn immediately. ON first snapshots the
        coherent pre-training state (save cast entries, executor position,
        route and combat AP, occupancy arrangement); OFF restores that
        snapshot whole, so the training never writes into the ordinary
        game state. On refusal the flag and the button stay OFF, the
        reason is shown and the snapshot is dropped - never half-on. An
        already displayed ordinary battle refuses ON without touching it.
        """
        if self.training():
            self._end_training('Skirmish: ordinary saved inputs '
                               '(training off)')
            return False
        if self.state.get('skirmish') is not None:
            self._show('Skirmish training refused: an ordinary battle is '
                       'active - finish or dismiss it first')
            return False
        snapshot = _capture_training_snapshot(self.state, self.movement)
        self.state['skirmish_training'] = True
        self.state['skirmish'] = None
        sk = self.ensure()
        if sk is None:
            _restore_training_snapshot(self.state, self.movement, snapshot)
            self.state['skirmish_training'] = False
            self._button('Training skirmish: off')
            self._refresh()
            return False
        self.state[_SNAPSHOT_KEY] = snapshot
        from input_play import SKIRMISH_TRAINING
        self._button('Training skirmish: ON (PORT_ONLY)')
        positions = sk['state'].get('positions') or {}
        # Refresh first so a composition-side detail (the training wear
        # status) is current when the ON status is written.
        self._refresh()
        self._show('%s: %s; end turn runs the NPC approach.'
                   % (SKIRMISH_TRAINING['label'],
                      ', '.join('%s %s' % (name, tuple(cell))
                                for name, cell in sorted(positions.items()))))
        return True

    # -- stepped training walk ---------------------------------------
    def walk_pending(self):
        return self.state.get('walk_command') is not None

    def _cancel_walk(self):
        """Drop the pending walk and cancel its route in the executor.

        Only a pending, unfinished command is cancelled; a finished command
        has already handed its state over. The executor keeps its last
        published position, occupancy and camera (Preview wallet loaded a
        new save - it is never overwritten with the old one). The command
        object is marked so a late advance of it is a no-op.
        """
        command = self.state.pop('walk_command', None)
        if command is None:
            return False
        if not command.get('finished'):
            command['cancelled'] = True
            mv = command.get('mv')
            if mv is not None:
                mv.cancel_route()
        return True

    def npc_turn_pending(self):
        return self.state.get('npc_turn') is not None

    def _cancel_npc_turn(self):
        """Drop the stepped NPC turn; the remaining attacks never run.

        The generator is closed (GeneratorExit inside), so an iterator
        cancelled between the last approach step and the attack can
        never execute that attack. The object is marked cancelled, so a
        late tick of it is a no-op. No event is transferred to the next
        training or save.
        """
        turn = self.state.pop('npc_turn', None)
        self.state['npc_attack_line'] = None
        if turn is None:
            return False
        turn['cancelled'] = True
        run = turn.get('run')
        if run is not None:
            run.close()
        return True

    def _abort_npc_turn(self, reason):
        """A finished battle never resumes the run (death between ticks).

        The command's walker is stopped, the iterator is closed (no
        remaining step, debit, decision or attack can run) and the
        training ends through the existing path: the message is shown and
        the pre-training snapshot is restored. The old battle object keeps
        its (synthetic) state for inspection; the UI points at the
        restored one.
        """
        turn = self.state.get('npc_turn')
        sk = self.state.get('skirmish')
        if turn is not None and sk is not None:
            walker = (sk.get('npc_movement') or {}).get(turn.get('actor'))
            if walker is not None:
                walker.stop('battle-over')
        self._cancel_npc_turn()
        if sk is not None and self.training():
            self._end_training(reason)

    def busy_reason(self):
        """Why a new skirmish command is refused right now, or None.

        Pure: reads the pending presentation/walk/NPC state only, so a
        hover preview can ask without showing a message or starting
        anything.
        """
        if self.state.get('hero_attack') is not None:
            return 'hero attack in progress'
        if self.npc_turn_pending():
            return 'NPC turn in progress'
        if self.walk_pending():
            return 'move in progress'
        return None

    def _busy(self):
        from combat_sim import battle_over
        reason = self.busy_reason()
        sk = self.state.get('skirmish')
        if reason is not None and sk is not None and battle_over(sk['state']):
            # A held result after a defeat is not a turn that returns:
            # name the side down and the automatic restore instead.
            st = sk['state']
            down = ' and '.join(a for a in ('hero', 'ilon')
                                if not st['alive'].get(a)) or 'a participant'
            self._show('Skirmish over: %s down - the result is held, then '
                       'training restores; no order can run' % down)
            return True
        if reason == 'hero attack in progress':
            self._show_wait('hero attack in progress; turn Training off '
                            'to stop it')
        elif reason == 'NPC turn in progress':
            # the pending response may be the lethal one: never promise a
            # return that the battle can end instead
            self._show_wait('NPC turn in progress; it may end the battle - '
                            'control returns to the hero only if it does '
                            'not')
        elif reason == 'move in progress':
            self._show_wait('move in progress; turn Training off to '
                            'stop it')
        return reason is not None

    def walk_tick(self, now_ms):
        """Advance the pending training walk by one real tick.

        Returns True while a command is pending and the executor advanced
        exactly once through skirmish_move_advance (the single path).
        The finish runs exactly once, on the tick the executor stops.
        """
        from combat_sim import skirmish_move_advance
        command = self.state.get('walk_command')
        if command is None:
            return False
        sk = self.state.get('skirmish')
        if sk is None or not self.training():
            self._cancel_walk()
            return False
        events = skirmish_move_advance(sk, command, now_ms)
        self._publish_pools(sk)
        if command.get('finished'):
            self.state.pop('walk_command', None)
            self.finish(sk, events)
            if command.get('handover') and self.training():
                # The AP-exhausting handover is the End turn run, stepped
                # through the same mechanism: the first item is pulled by
                # the next movement tick, never executed inside this one.
                self._start_npc_turn(sk, events, refresh=False)
                return True  # one repaint for the boundary publication
            return False
        step = events[-1] if events else None
        if step is not None:
            self._show('Walking: %s AP %d tick %d%s' % (
                tuple(step['cell']), step['ap'], step['ticks'],
                ' (turning)' if step['turning'] else ''))
        return True

    # -- callbacks ---------------------------------------------------
    def attack_preview(self):
        """Read-only hover prediction for the Attack button, or None.

        Executes nothing and draws nothing (attack_admission mirrors
        step_attack's gates; the busy reasons are the same ones the
        command checks). A hit is never promised: an allowed attack
        may still miss. 'text' is the short hint line, 'cursor' the
        map cursor for the state, 'allowed' True/False/None.
        """
        from combat_sim import attack_admission, battle_over
        sk = self.state.get('skirmish')
        if sk is None:
            return None
        st = sk.get('state') or {}
        if not st.get('alive', {}).get('ilon'):
            return None
        life = st.get('life', {}).get('ilon')
        ap_cost = (st.get('weapon_cost') or {}).get('hero')
        ap_have = ((st.get('pools') or {}).get('hero') or [None, None])[1]
        ammo = sum(left for _uid, left in
                   (st.get('ammo') or {}).get('hero', []))
        if battle_over(st):
            allowed, reason, detail = False, 'battle-over', {}
        elif sk.get('current') != 'hero':
            allowed, reason, detail = False, 'not-hero-turn', {}
        elif self.busy_reason() is not None:
            allowed, reason, detail = False, self.busy_reason(), {}

        else:
            allowed, reason, detail = attack_admission(st, 'hero', 'ilon')
        if allowed:
            text = ('LMB Ilon LIFE %d | AP %d (shot %d) | ammo %d'
                    % (life, ap_have, ap_cost or 0, ammo))
        elif reason == 'no-ap':
            text = ('LMB Ilon: no shot - AP %d < shot %d'
                    % (detail.get('ap_have', 0), detail.get('ap_cost', 0)))
        elif reason == 'no-ammo':
            text = 'LMB Ilon: no shot - no ammo for this weapon'
        elif reason == 'out-of-range':
            text = ('LMB Ilon: no shot - out of range (distance %s)'
                    % detail.get('dist'))
        elif reason == 'no-los':
            text = 'LMB Ilon: no shot - no line of sight'
        elif reason == 'spell':
            text = 'LMB Ilon: spell armed - admission not predicted'
        elif reason == 'battle-over':
            text = 'LMB Ilon: no shot - the battle is over'
        elif reason == 'not-hero-turn':
            text = 'LMB Ilon: no shot now - not the hero turn'

        else:
            text = 'LMB Ilon: no shot now - %s' % reason
        return {'target': 'ilon', 'allowed': allowed, 'reason': reason,
                'text': text,
                'cursor': 'crosshair' if allowed else 'X_cursor'}

    # -- ground move preview -----------------------------------------
    def _preview_signature(self):
        """Everything a movement forecast depends on, as one hashable tuple.

        The camera, the executor's published position/route/clock, the
        combat AP state, the turn, the participant arrangement, the hero
        pool, the occupancy mode and the busy state. A changed entry
        invalidates the cached forecast immediately - even while the
        pointer stands still and only a turn, a camera, a position, the
        AP or an obstacle changed. The raw tick phase is left out: the
        processed tick count differs per call shape, but the executed
        state sequence (and so the final cell/float/AP/cost) does not
        depend on the clock phase.
        """
        mv = self.movement
        if mv is None:
            return None
        combat = mv.combat
        sk = self.state.get('skirmish') or {}
        st = sk.get('state') or {}
        world = mv.route_world
        return (
            tuple(mv.camera), tuple(mv.controlled.float_world),
            tuple(mv.current_cell), tuple(mv.next_cell), mv.heading,
            mv.moving, mv.turning, tuple(mv.route), mv.route_index,
            mv.destination, mv.intermediate_target, mv.route_retry,
            tuple(mv.velocity), tuple(mv._next_world), tuple(mv._stop_world),
            mv._cell_pending, mv._turn_target, mv._turn_sign, mv.tick_ms,
            None if combat is None else (
                combat.ap, combat.accumulator, combat.max_ap,
                combat.turn_active),
            world.native_occupancy_enabled, world.frozen_occupancy_enabled,
            sk.get('round'), sk.get('current'),
            tuple(sorted((st.get('positions') or {}).items())),
            tuple((st.get('pools') or {}).get('hero') or ()),
            st.get('alive', {}).get('hero'), st.get('alive', {}).get('ilon'),
            bool(self.state.get('skirmish_training')),
            self.busy_reason(),
        )

    def move_preview(self, target):
        """Read-only forecast of one hero ground command for the hover hint.

        The signature is checked first: 200 Motion events over one cell in
        one state reuse the single cached forecast (no search per pixel);
        a new cell or any dependency change recomputes once and supersedes
        the old entry. Returns None when no order could be given at all;
        a refusal or an early stop comes back with its short reason, so a
        blocked route is told apart from AP shortage. Never runs the
        command and never writes the live movement, occupancy, route,
        pools, cast, journal or RNG.
        """
        target = (int(target[0]), int(target[1]))
        signature = self._preview_signature()
        if signature is None:
            return None
        cache = self.state.get('move_preview_cache') or {}
        if (cache.get('target') == target
                and cache.get('signature') == signature):
            return cache.get('result')
        result = self._compute_move_preview(target)
        # Exactly one entry: a new cell or state supersedes the old one.
        self.state['move_preview_cache'] = {
            'target': target, 'signature': signature, 'result': result}
        return result

    def _compute_move_preview(self, target):
        from combat_sim import battle_over
        import time
        sk = self.state.get('skirmish')
        if sk is None or not self.training():
            return None
        st = sk.get('state') or {}
        if not st.get('alive', {}).get('hero'):
            return None
        if battle_over(st) or sk.get('current') != 'hero':
            return None
        if self.busy_reason() is not None:
            return None
        ap = ((st.get('pools') or {}).get('hero') or [None, None])[1]
        if ap is None:
            return None
        hero_cell = (st.get('positions') or {}).get('hero')
        if (hero_cell is not None
                and tuple(hero_cell) != tuple(self.movement.current_cell)):
            return {'ok': False, 'target': target,
                    'reason': 'the hero position is out of sync'}
        if ap <= 0:
            return {'ok': False, 'target': target,
                    'reason': 'no AP left', 'reached': False}
        forecast = self.movement.preview_command(
            target, int(time.monotonic() * 1000), ap=ap,
            max_ap=(st.get('turn_ap') or {}).get('hero', ap))
        if forecast['bounded']:
            return {'ok': False, 'target': target, 'bounded': True,
                    'reason': 'preview limit reached', 'reached': False}
        if not forecast['accepted']:
            return {'ok': False, 'target': target,
                    'reason': forecast['refusal'] or 'no route',
                    'reached': False}
        stop_reason = ('AP exhausted' if forecast['stopped'] == 'ap-exhausted'
                       else (forecast['stopped'] or 'route ended'))
        # The placement at the final cell is mandatory (finish syncs it
        # after the executor may already have handed the turn over): check
        # it here, on the forecast's own stop, with the ONE shared rule.
        # Only the final cell is judged, never an intermediate centre.
        placement = self.movement.placement_problem(
            st.get('positions') or {}, hero_cell=forecast['cell'])
        if placement is not None and placement['kind'] != 'unsupported':
            return {'ok': False, 'target': target,
                    'stop_cell': forecast['cell'],
                    'stop_reason': stop_reason,
                    'placement': placement,
                    'reason': 'the stop cell %s cannot be placed: %s'
                              % (tuple(forecast['cell']),
                                 placement['reason'])}
        return {'ok': True, 'target': target,
                'reached': forecast['target_reached'],
                'stop_cell': forecast['cell'],
                'stop_reason': stop_reason,
                'cost': forecast['cost'], 'left': forecast['ap_after'],
                'ap_before': forecast['ap_before'],
                'route': forecast['route'],
                'cells': forecast['cells'],
                'accumulator': forecast['accumulator'],
                'float': forecast['float'],
                'ticks': forecast['ticks'],
                'bounded': forecast['bounded'],
                'placement': placement}

    def attack(self):
        self._guard('attack', self._attack)

    def _attack(self):
        from combat_sim import hero_handover_due, skirmish_action
        if self._busy():
            return
        sk = self.ensure()
        if sk is None:
            return
        st = sk['state']
        for actor in ('hero', 'ilon'):
            if not st['alive'].get(actor):
                self._show('Skirmish over: %s down' % actor)
                return
        positions = st.setdefault('positions', {})
        if positions and self.movement is not None:
            positions['hero'] = tuple(self.movement.current_cell)
        before = (sk.get('round'), sk.get('current'),
                  bool(self.state.get('skirmish_training')))
        ap_before = st['pools']['hero'][1]
        stepped = self._stepped_turn_enabled()
        events = skirmish_action(sk, defer_turn=stepped)
        # The last-AP handover is the End turn run, stepped: it starts now
        # or, when the shot has its own presentation, when that ends - so
        # the zero-AP state, the shot and the reaction are shown first.
        handover = stepped and hero_handover_due(st, ap_before)
        lethal = (bool(self.state.get('training_hero_attacks'))
                  and self.training() and self._lethal_hero_packet(events))
        if lethal:
            # The one resolved fight is published here instead of being
            # restored at once: the same AP, LIFE, ammo and saved cast are
            # shown, new orders stay blocked, and the ordinary restore runs
            # exactly once when the presentation ends. Nothing is rolled or
            # debited again and no health is given back for the picture.
            self.sync_occupancy(sk)
            self._publish_pools(sk)
            st = sk['state']
            self._show(
                '[TRAIN] Skirmish r%d turn=%s: hero LIFE %d EP %d AP %d '
                '| Ilon LIFE %d | ammo %d%s'
                % (sk['round'], sk.get('current'), st['life']['hero'],
                   st['pools']['hero'][0], st['pools']['hero'][1],
                   st['life']['ilon'],
                   sum(left for _uid, left in st['ammo']['hero']),
                   self._handover_note(sk)))
            self._refresh()
        else:
            self.finish(sk, events)
        if self.state.get('training_hero_attacks'):
            self._start_hero_attack(sk, events, before, lethal=lethal)
            record = self.state.get('hero_attack')
            if handover and record is not None:
                record['handover'] = events
                handover = False
        if handover:
            self._start_npc_turn(sk, events)

    def _participant_person_id(self, actor):
        """The placed child's person id of one skirmish actor, or None.

        The same forward binding the viewer's participant bodies use: the
        actor's declared label selects exactly ONE saved child and that
        child's placement name is the person id. No archive is needed.
        """
        from combat_sim import AI_ACTOR_PERSON_LABELS
        from person_labels import load_person_labels
        label = AI_ACTOR_PERSON_LABELS.get(actor)
        labels = load_person_labels()
        matched = [child for child in
                   (self.state.get('saved_children') or ())
                   if labels.get(child.name_id) == label]
        return matched[0].name if len(matched) == 1 else None

    def _declared_action_columns(self, actor, anim):
        """The declared PORT_ONLY column count of one bound action.

        Presentation parameters are fixed once, at publication, from the
        declared profile of the bound participant - never as a side effect
        of a later body resolution or cache hit.
        """
        from participant_body import declared_action_columns
        person_id = self._participant_person_id(actor)
        if person_id is None:
            return None
        return declared_action_columns(person_id, anim)

    @staticmethod
    def _lethal_hero_packet(events):
        """True when a hero hit on a target is followed by its death.

        Bound to the events themselves - the target of the positive damage
        and the death of THAT target - never to a label, a text or an
        attempt number.
        """
        for event in events:
            if (event.get('src') == 'hero' and event.get('tgt')
                    and event.get('hit') and (event.get('dmg') or 0) > 0
                    and any(other.get('death') == event['tgt']
                            for other in events)):
                return True
        return False

    def hero_attack_tick(self, now_ms):
        """Advance the hero attack presentation's column; True on change.

        PORT_ONLY display state of ONE already executed attempt, driven by
        the caller's monotonic clock relative to the publication time:
        column = elapsed // 85 clamped to c11, cleared at 1020 ms. A
        repeated reading or a redraw cannot advance it, a skipped
        interval jumps straight to its column (no scrolling), and a late
        tick past the window only clears it. The flag off drops the
        record on this tick; a resource refusal never holds it open.
        """
        record = self.state.get('hero_attack')
        if record is None:
            return False
        if not self.state.get('training_hero_attacks'):
            self.state['hero_attack'] = None
            self._hero_attack_handover(record)
            if record.get('victory') and self.training():
                self._end_training(self._victory_reason(record))
            return True
        elapsed = now_ms - record['started']
        if elapsed < 0:
            return False
        end_ms = HERO_ATTACK_END_MS
        columns = record.get('target_columns')
        if record.get('victory') and columns:
            # the death is not limited by the shot's columns: the whole
            # resolved 16-column action runs on the one command clock
            end_ms = max(end_ms, columns * HERO_ATTACK_FRAME_MS)
        if elapsed >= end_ms:
            self.state['hero_attack'] = None
            self._hero_attack_handover(record)
            if record.get('victory') and self.training():
                self._end_training(self._victory_reason(record))
            return True
        changed = False
        column = (min(HERO_ATTACK_COLUMNS - 1, elapsed // HERO_ATTACK_FRAME_MS)
                  if elapsed < HERO_ATTACK_END_MS else None)
        if record.get('column') != column:
            record['column'] = column
            changed = True
        if record.get('reaction_target') is not None:
            target = min((record.get('target_columns') or 12) - 1,
                         elapsed // HERO_ATTACK_FRAME_MS)
            if record.get('target_column') != target:
                record['target_column'] = target
                changed = True
        return changed

    def _hero_attack_handover(self, record):
        """Start the deferred last-AP turn once the shot's show is over.

        The same single stepped run as End turn; a training that was
        turned off meanwhile restores its snapshot and starts nothing.
        """
        events = record.get('handover')
        sk = self.state.get('skirmish')
        if events and sk is not None and self.training():
            self._start_npc_turn(sk, events)

    @staticmethod
    def _victory_reason(record):
        return ('Training skirmish over: Ilon down (hero LIFE %d); '
                'pre-training state restored'
                % record.get('life_at_end', 0))

    def _start_hero_attack(self, sk, events, before, lethal=False):
        """Classify the executed hero attempt and start its presentation.

        The action is ALREADY resolved by the single skirmish_action call:
        this reads its recorded events (src=hero, tgt=ilon, not refused,
        with an executed hit field - a miss is an executed attempt too) and
        never debits, rolls or re-targets. When the same call cycled the
        turn (the last AP) or ended the training (a death), the ordinary
        synchronous behaviour is kept explicitly: no pose is left over
        another turn, round or restored scene. A refusal or an empty answer
        starts nothing; the reason stays visible on the status line.
        """
        attempt = [ev for ev in events
                   if ev.get('src') == 'hero' and ev.get('tgt') == 'ilon'
                   and not ev.get('refused') and 'hit' in ev]
        if not attempt:
            return
        st = sk['state']
        after = (sk.get('round'), sk.get('current'),
                 bool(self.state.get('skirmish_training')))
        if (after != before or not st['alive'].get('hero')
                or (not lethal and not st['alive'].get('ilon'))
                or not self.state.get('skirmish_training')):
            return
        positions = st.get('positions') or {}
        walker = (sk.get('npc_movement') or {}).get('ilon')
        hero = (tuple(self.movement.controlled.world_position)
                if self.movement is not None else None)
        target = None
        if (walker is not None and walker.float_world is not None
                and positions.get('ilon') is not None
                and tuple(walker.cell) == tuple(positions['ilon'])):
            target = tuple(walker.float_world)
        elif positions.get('ilon') is not None:
            target = (positions['ilon'][0] * 12 + 6,
                      positions['ilon'][1] * 9 + 4)
        if hero is None or target is None:
            self.state['training_wear_detail'] = (
                'hero attack presentation refused: no hero or Ilon '
                'position')
            return
        from participant_body import REACTION_ANIM, attack_direction
        from training_wear import ATTACK_ROWS
        vector = (target[0] - hero[0], target[1] - hero[1])
        direction = attack_direction(vector, ATTACK_ROWS)
        if direction is None:
            self.state['training_wear_detail'] = (
                'hero attack presentation refused: zero direction vector')
            return
        row, mirrored = direction
        event = attempt[0]
        if event.get('hit'):
            outcome = 'hit %s' % event.get('dmg')
        else:
            outcome = 'miss'
        line = 'Hero -> Ilon: %s (AP %s)' % (outcome, event.get('ap_after'))
        life = (event.get('life') or {}).get('ilon')
        if life is not None:
            line += ' | Ilon LIFE %s' % life
        self.state['npc_attack_line'] = line
        record = {
            'started': int(time.monotonic() * 1000),
            'column': 0, 'row': row, 'mirrored': mirrored,
            'vector': vector, 'events': [dict(ev) for ev in attempt],
            'line': line}
        # The target's reaction is frozen HERE, at the attempt start, and
        # only for a real positive-damage hit on a living target: a miss, a
        # zero hit, a refusal, an empty answer, a death or a turn handover
        # (excluded above) never create one. No roll, target choice or
        # RNG is touched again: this is the already executed event.
        target = event.get('tgt')
        if (event.get('hit') and (event.get('dmg') or 0) > 0
                and target and (st['alive'].get(target) or lethal)):
            record['reaction_target'] = target
            # target -> shooter: the opposite of the shot vector
            record['reaction_vector'] = (-vector[0], -vector[1])
            record['target_column'] = 0
            # The display's own length, fixed HERE before the first
            # refresh: the declared profile of the bound participant and
            # action. An unknown pair leaves the shot window only (a safe
            # end, never a late extension from the compositor).
            columns = self._declared_action_columns(
                target, 'die' if lethal else REACTION_ANIM)
            if columns is not None:
                record['target_columns'] = columns
        if lethal:
            # the killing packet: only the death of the target, no extra
            # suffer, and the battle LIFE of the hero at the kill
            record['victory'] = True
            record['target_anim'] = 'die'
            record['life_at_end'] = st['life']['hero']
        self.state['hero_attack'] = record
        # c0 is shown at publication: the action's own refresh ran before
        # this record existed, so the first column needs its own repaint.
        self._refresh()

    def move(self, screen_x, screen_y, now_ms=None):
        self._guard('move', lambda: self._move(screen_x, screen_y, now_ms))

    def _move(self, screen_x, screen_y, now_ms=None):
        from combat_sim import skirmish_move
        if self._busy():
            return
        sk = self.ensure()
        if sk is None:
            return
        if self.movement is None:
            self._show('Skirmish move unavailable: no movement executor')
            return
        world_x, world_y = self.movement.screen_to_world(screen_x, screen_y)
        target = (world_x // 12, world_y // 9)
        clock = int(time.monotonic() * 1000) if now_ms is None else now_ms
        if self.training():
            # One decision for click, hover and overlay: the cached
            # forecast is keyed by the live state signature, so a click
            # without Motion re-reads it, and a refused mandatory placement
            # stops the order before the first tick, the AP spend and the
            # turn handover.
            preview = self.move_preview(target)
            if (preview is not None and not preview['ok']
                    and preview.get('placement') is not None):
                self._show('Move (%d,%d) refused: %s' % (
                    target[0], target[1], preview['reason']))
                return
        if self.state.get('training_walk') and self.training():
            from combat_sim import skirmish_move_begin
            command = skirmish_move_begin(
                sk, target, clock, movement=self.movement, record=True,
                defer_turn=self._stepped_turn_enabled())
            if command.get('finished'):
                self.finish(sk, command['events'])
                return
            self.state['walk_command'] = command
            self._show('Walking to %s: AP %d' % (
                tuple(target), sk['state']['pools']['hero'][1]))
            return
        self.finish(sk, skirmish_move(
            sk, target, clock, movement=self.movement))

    def end_turn(self):
        self._guard('end_turn', self._end_turn)

    def _stepped_turn_enabled(self):
        """Whether the NPC turn is presented step by step right now."""
        return bool(self.state.get('training_npc_walk') and self.training())

    def _start_npc_turn(self, sk, events=(), refresh=True):
        """Start the ONE stepped turn run (shared by End turn and the walk).

        The run is the same _cycle_turns_steps the synchronous finish
        drains, advanced one item per movement tick. events are the
        already executed events of this turn (the hero's last move), so
        the final report and journal are the combined one, exactly once.
        """
        from combat_sim import _cycle_turns_steps
        # published: the events already shown and reported by the caller
        # (the shot's own finish) - the final finish presents only the
        # turn's new ones, so no attack frame is drawn twice.
        turn = {'run': None, 'events': list(events), 'token': object(),
                'actor': None, 'now': 0, 'published': len(events)}
        # The run reads the turn's OWN clock: movement_tick hands in its
        # monotonic reading, the approach derives its relative start from
        # it and keeps the walker's carried phase.
        turn['run'] = _cycle_turns_steps(sk, clock=lambda: turn['now'])
        self.state['npc_turn'] = turn
        self._show('NPC turn running: stepping the approach...')
        if refresh:
            self._refresh()
        return turn

    def _end_turn(self):
        from combat_sim import skirmish_end_turn
        from combat_sim import battle_over
        if self._busy():
            return
        sk = self.ensure()
        if sk is None:
            return
        if (self._stepped_turn_enabled()
                and not battle_over(sk['state'])):
            self._start_npc_turn(sk)
            return
        self.finish(sk, skirmish_end_turn(sk))

    def _attack_stage_line(self, sk, payload, stage, packet=None):
        """Compact visible line: participant, target, outcome, LIFE, AP.

        PORT_ONLY training presentation; it reads the live model at the
        moment of the stage and changes no state.
        """
        st = sk['state']
        turn = self.state.get('npc_turn') or {}
        src = (payload.get('src') or turn.get('actor') or '?')
        tgt = payload.get('tgt') or turn.get('target') or '?'
        if payload.get('tgt'):
            turn['target'] = payload['tgt']
        src_ap = (st.get('pools') or {}).get(src, [None, None])[1]
        tgt_life = (st.get('life') or {}).get(tgt)
        tgt_ap = (st.get('pools') or {}).get(tgt, [None, None])[1]
        head = '%s -> %s: ' % (str(src).capitalize(), str(tgt).capitalize())
        if stage == 'decision':
            outcome = payload.get('outcome') or 'decision'
            if payload.get('approach'):
                outcome += ' (approach)'
            line = head + 'decide %s' % outcome
        elif stage == 'approach':
            line = head + 'approach %s' % (payload.get('stopped')
                                          or payload.get('move') or '')
        else:
            if any(e.get('death') for e in (packet or [payload])):
                who = [e['death'] for e in (packet or [payload])
                       if e.get('death')][0]
                line = head + '%s DOWN' % str(who).capitalize()
            elif payload.get('refused'):
                line = head + 'refused %s' % payload['refused']
            elif payload.get('hit'):
                line = head + 'hit %s' % payload.get('dmg')
            else:
                line = head + 'miss'
        line += ' (AP %s)' % (str(src_ap) if src_ap is not None else '?')
        if tgt_life is not None:
            line += ' | %s LIFE %s' % (str(tgt).capitalize(), tgt_life)
        if tgt_ap is not None:
            line += ' AP %s' % tgt_ap
        self.state['npc_attack_line'] = line
        self._publish_pools(sk)  # the cast mirror follows the live model
        self._show(line)
        return line

    def _reaction_tick(self, turn, now_ms):
        """Advance the hero reaction's column; True when it changed.

        The reaction is PORT_ONLY presentation state of the current turn:
        the column is (elapsed * 12) // 800 over its own 800 ms window,
        computed from the publication time. It runs independently of
        Ilon's pose and display frame, keeps the record's identity, and
        clears it at +800 or as soon as the flag is off.
        """
        reaction = turn.get('hero_reaction')
        if reaction is None:
            return False
        if not self.state.get('training_hero_reactions'):
            turn['hero_reaction'] = None
            return True
        elapsed = now_ms - reaction['started']
        if elapsed >= 800:
            turn['hero_reaction'] = None
            return True
        column = (elapsed * 12) // 800
        if reaction.get('column') != column:
            reaction['column'] = column
            return True
        return False

    def npc_turn_tick(self, now_ms=None):
        """Advance the stepped NPC turn by at most one executed step.

        now_ms is the caller's monotonic clock (movement_tick passes its
        own reading). The approach consumes it through its relative start
        and the walker's carried phase: a paused clock, a repeated
        refresh or a late call of a cancelled turn executes nothing. The
        model position/AP are published by combat_sim with each step, so
        this method writes nothing itself; the one repaint is driven by
        movement_tick from the returned flag.
        """
        turn = self.state.get('npc_turn')
        if turn is None or turn.get('cancelled'):
            return False
        sk = self.state.get('skirmish')
        if sk is None or not self.training():
            self._cancel_npc_turn()
            return False
        from combat_sim import battle_over
        attacks = bool(self.state.get('training_npc_attacks'))
        if battle_over(sk['state']) and not (attacks
                                            and turn.get('finish_pending')):
            alive = sk['state']['alive']
            self._abort_npc_turn(
                'Training skirmish over: %s down (hero LIFE %d, Ilon LIFE '
                '%d); pre-training state restored'
                % ('hero' if not alive.get('hero') else 'Ilon',
                   sk['state']['life']['hero'], sk['state']['life']['ilon']))
            return False
        if now_ms is None:
            now_ms = int(time.monotonic() * 1000)
        turn['now'] = now_ms
        if attacks and turn.get('due') is not None:
            if now_ms < turn['due']:
                # The stage is on display: the generator is not pulled
                # ahead. Only the display frame may advance, and only when
                # its 85 ms slot changed (the map is then repainted).
                pose_changed = False
                pose = turn.get('pose')
                if pose is not None:
                    frame = attack_display_frame(pose['stage'],
                                                 now_ms - pose['started'])
                    if frame != pose['frame']:
                        pose['frame'] = frame
                        pose_changed = True
                # both updates run before their flags merge: the hero's
                # column never rides on Ilon's changed frame
                reaction_changed = self._reaction_tick(turn, now_ms)
                return reaction_changed or pose_changed
            turn['due'] = None
            self._reaction_tick(turn, now_ms)

        while True:
            try:
                if attacks and turn.get('pending') is not None:
                    kind, payload = turn['pending']
                    turn['pending'] = None
                else:
                    kind, payload = next(turn['run'])
            except StopIteration:
                self.state['npc_turn'] = None
                if attacks and not battle_over(sk['state']):
                    # the handoff rides in the details: the status line of
                    # finish (round, LIFE, AP) stays the visible main line
                    self.finish(
                        sk, turn['events'][turn.get('published', 0):],
                        note='control returned to %s'
                        % str(sk.get('current', 'hero')).capitalize())
                else:
                    self.finish(sk, turn['events'][turn.get('published', 0):])
                # the response is over: its stages may no longer carry the
                # last shot into a later action
                self.state.pop('skirmish_last_shot', None)
                return False
            if kind == 'wait':
                return False
            if kind == 'packet_end':
                continue  # only meaningful inside a packet drain
            if kind == 'event':
                turn['events'].append(payload)
                if payload.get('src') and turn.get('actor') is None:
                    turn['actor'] = payload['src']
                if payload.get('via') == 'approach':
                    # The arrival frame is its own tick: the following
                    # decision and the first attack wait for the next one,
                    # so a cancellation here can still stop them.
                    if attacks:
                        self._attack_stage_line(sk, payload, 'approach')
                    return True
                if not attacks:
                    continue
                if (payload.get('via') in ('mean', 'chain')
                        or 'death' in payload):
                    # ONE step_attack packet: a hit and its death event
                    # are drained together, never split by the next tick's
                    # battle-over check.
                    packet = [payload]
                    while True:
                        try:
                            kind2, payload2 = next(turn['run'])
                        except StopIteration:
                            break
                        if kind2 == 'packet_end':
                            break  # the explicit end of this step_attack
                        if kind2 == 'event':
                            turn['events'].append(payload2)
                            packet.append(payload2)
                            continue
                        turn['pending'] = (kind2, payload2)
                        break
                    pose = turn.get('pose')
                    if pose is not None:
                        if any(e.get('refused') for e in packet):
                            # late refusal of step_attack itself: stand at
                            # once, the reason is in the line
                            turn['pose'] = None
                        else:
                            pose['stage'] = 'result'
                            pose['started'] = now_ms
                            pose['frame'] = 5
                    self._attack_stage_line(sk, packet[-1], 'result',
                                            packet)
                    if self.state.get('training_hero_reactions'):
                        # once per complete packet, at the same point where
                        # the saved cast is published and the hold starts
                        turn['hero_reaction'] = None
                        action = hero_reaction(packet)
                        if action is not None:
                            turn['hero_reaction'] = {
                                'action': action, 'started': now_ms,
                                'column': 0}
                    if battle_over(sk['state']):
                        # The killing packet is complete and its result is
                        # shown before the run is finished - exactly once,
                        # never split by the next tick's battle-over check.
                        turn['finish_pending'] = True
                    turn['due'] = now_ms + NPC_ATTACK_RESULT_MS
                    return True
                self._attack_stage_line(sk, payload, 'decision')
                if attacks:
                    if (payload.get('outcome') == 'execute'
                            and not payload.get('approach')):
                        self._start_attack_pose(sk, turn, payload, now_ms)
                    else:
                        # not an attempt: decision with approach, refusal,
                        # end turn, undecided or no route
                        turn['pose'] = None
                turn['due'] = now_ms + NPC_ATTACK_DECISION_MS
                return True
            # One executed step: the model already published it.
            turn['actor'] = payload.get('actor') or turn.get('actor')
            self._show('NPC %s walking: %s AP %s' % (
                payload.get('actor'), tuple(payload.get('cell') or ()),
                payload.get('ap')))
            return True

    def _start_attack_pose(self, sk, turn, payload, now_ms):
        """Freeze the orientation vector at the start of ONE attempt.

        Only an admitted in-range action with a known source and target
        starts a pose; the row is derived from this frozen vector later.
        """
        st = sk['state']
        src, tgt = payload.get('src'), payload.get('tgt')
        positions = st.get('positions') or {}
        walker = (sk.get('npc_movement') or {}).get(src)
        if walker is not None and walker.float_world is not None:
            origin = tuple(walker.float_world)
        elif positions.get(src) is not None:
            origin = (positions[src][0] * 12 + 6, positions[src][1] * 9 + 4)
        else:
            turn['pose'] = None
            return
        if not src or not tgt or positions.get(tgt) is None:
            turn['pose'] = None
            return
        target = (positions[tgt][0] * 12 + 6, positions[tgt][1] * 9 + 4)
        turn['pose'] = {'actor': src,
                        'vector': (target[0] - origin[0],
                                   target[1] - origin[1]),
                        'stage': 'decision', 'started': now_ms, 'frame': 0}

    # -- readout -----------------------------------------------------
    def markers(self):
        from input_play import skirmish_markers
        return skirmish_markers(self.state.get('skirmish'))

    def report(self, events):
        # One line per resolver decision and approach: who moved or
        # refused, from where to where, the AP before/after and why it
        # stopped. Built only from recorded events, never a forecast.
        lines = []
        for ev in events:
            if ev.get('via') == 'approach':
                if ev.get('refused'):
                    lines.append('%s approach vs %s refused: %s'
                                 % (ev['src'], ev['tgt'], ev['refused']))
                else:
                    lines.append(
                        '%s approached %s: %s->%s AP %s->%s stopped=%s '
                        '(%s ticks)'
                        % (ev['src'], ev['tgt'], tuple(ev['from']),
                           tuple(ev['to']), ev.get('ap_before'),
                           ev.get('ap_after'), ev.get('stopped'),
                           ev.get('ticks')))
            elif ev.get('via') == 'resolver':
                lines.append('%s resolver vs %s: %s%s'
                             % (ev['src'], ev['tgt'], ev.get('outcome'),
                                (' (%s)' % ev['reason'])
                                if ev.get('reason') else ''))
            elif ev.get('death'):
                lines.append('death: %s down' % ev['death'])
            elif (self.state.get('training_npc_attacks')
                    and 'hit' in ev):
                # One executed step_attack, exactly as its own event
                # recorded it: the historical LIFE of the target and the
                # remaining AP of the source, never the current model.
                if ev.get('refused'):
                    what = 'refused %s' % ev['refused']
                elif ev['hit']:
                    what = 'hit %s' % ev['dmg']
                else:
                    what = 'miss'
                life = (ev.get('life') or {}).get(ev['tgt'])
                lines.append('%s attack vs %s: %s (LIFE %s, AP %s)'
                             % (ev['src'], ev['tgt'], what, life,
                                ev.get('ap_after')))
        return lines

    def _tick_demo_effects(self, sk):
        """Age the applied cast records by the battle's round clock.

        The port's stated convention is one elapsed minute per combat
        round; FUN_1405719c (the ported record loop) is the model, not a
        wall clock. Each record is ticked with its own round delta, so a
        record appended later never ages for earlier rounds, and the
        provenance table stays aligned by rebuilding both lists in order.
        """
        from effect_rows import (active_totals, combined_totals,
                                 tick_timed_durations)
        records = list(self.state.get('demo_cast_effects') or [])
        if not records or sk is None:
            return
        sources = list(self.state.get('demo_cast_effect_sources') or [])
        kept_records = []
        kept_sources = []
        for index, record in enumerate(records):
            source = (sources[index] if index < len(sources)
                      else {'entry': None, 'source': 'unknown',
                            'ticked_round': sk['round']})
            last = source.get('ticked_round')
            elapsed = 0 if last is None else sk['round'] - last
            ticked = (tick_timed_durations([record], elapsed)
                      if elapsed > 0 else [record])
            if ticked:
                kept_records.append(ticked[0])
                kept_sources.append({**source, 'ticked_round': sk['round']})
        self.state['demo_cast_effects'] = kept_records
        self.state['demo_cast_effect_sources'] = kept_sources
        clock = self.state.get('saved_effect_clock') or (0.0, 0, 0)
        phase = clock[0]
        level = int((self.state.get('saved_hero_sheet') or {}).get('level') or 0)
        self.state['demo_cast_effect_totals'] = active_totals(
            kept_records, phase=phase, level=level, sublevel=0)
        self.state['combined_effect_totals'] = combined_totals(
            self.state.get('saved_worn_mods'), kept_records,
            phase=phase, level=level, sublevel=0)

    def _publish_pools(self, sk):
        """One narrow sync: the saved cast mirror of the skirmish pools.

        Only entry 0 (hero life, EP, AP) is replaced; the rest of the saved
        cast record is the loaded save's data and is never rewritten. Called
        on every published walk step, at each staged attack result and at
        each finish.
        """
        cast = self.state.get('saved_cast')
        if cast is None or sk is None:
            return
        st = sk['state']
        self.state['saved_cast'] = (
            (st['life']['hero'], st['pools']['hero'][0],
             st['pools']['hero'][1]),) + tuple(cast[1:])

    def sync_occupancy(self, sk):
        # One current arrangement after every action: the hero cell is the
        # executor's ACTUAL cell (it may have walked away from the saved
        # start), the other participants' cells are the executed positions.
        if self.movement is None or sk is None:
            return
        positions = sk['state'].setdefault('positions', {})
        if not positions:
            return
        positions['hero'] = tuple(self.movement.current_cell)
        self.movement.sync_participants(positions)

    def finish(self, sk, events, note=None):
        """Apply one action's events: occupancy, pools mirror, report.

        note is appended to the details report only (the visible status
        line is never replaced by it).
        """
        self.sync_occupancy(sk)
        st = sk['state']
        tick = 0
        for ev in events:
            if (ev.get('src') == 'hero' and ev.get('hit')
                    and self.presentation is not None
                    and self.movement is not None):
                tick += 250
                try:
                    self.presentation.update(
                        False, False, self.movement.heading, tick,
                        action='ss_attack')
                except Exception:
                    raise
        self._publish_pools(sk)
        self._tick_demo_effects(sk)
        if self.label is None:
            return
        report = self.report(events)
        if note:
            report.append(note)
        if not st['alive'].get('hero'):
            if self.training():
                self._end_training(
                    'Training skirmish over: hero down (Ilon LIFE %d); '
                    'pre-training state restored' % st['life']['ilon']
                    + (('\n' + '\n'.join(report)) if report else ''))
                return
            self._show('Skirmish over: hero down (LIFE ilon %d)'
                       % st['life']['ilon'])
            self._refresh()
            return
        if not st['alive'].get('ilon'):
            if self.training():
                self._end_training(
                    'Training skirmish over: Ilon down (hero LIFE %d); '
                    'pre-training state restored' % st['life']['hero'])
                return
            self._show('Skirmish over: Ilon down (LIFE hero %d)'
                       % st['life']['hero'])
            self._refresh()
            return
        refused = next((e.get('refused') for e in events
                        if e.get('refused')), None)
        ammo_left = sum(left for _uid, left in st['ammo']['hero'])
        if refused is not None:
            self._show(
                'Skirmish refused: %s (r%d %s turn: hero LIFE %d AP %d '
                '| Ilon LIFE %d)'
                % (refused, sk['round'], sk.get('current'),
                   st['life']['hero'], st['pools']['hero'][1],
                   st['life']['ilon']))
            self._refresh()
            return
        self._show(
            '%sSkirmish r%d turn=%s: hero LIFE %d EP %d AP %d | Ilon LIFE %d '
            '| ammo %d%s'
            % ('[TRAIN] ' if self.training() else '',
               sk['round'], sk.get('current'),
               st['life']['hero'], st['pools']['hero'][0],
               st['pools']['hero'][1], st['life']['ilon'], ammo_left,
               self._handover_note(sk))
            + (('\n' + '\n'.join(report)) if report else ''))
        self._refresh()
