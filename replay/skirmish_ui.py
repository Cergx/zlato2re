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
    def _show(self, text):
        if self.label is not None:
            self.label.configure(text=text)

    def _button(self, text):
        if self.training_button is not None:
            self.training_button.configure(text=text)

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
        self.state['skirmish'] = None
        if reason is not None:
            self._show(reason)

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
        initial markers are drawn immediately. On refusal the flag and the
        button stay OFF and the reason is shown - never half-on.
        Turning OFF drops the battle (see :meth:`reset`).
        """
        if self.training():
            self.state['skirmish_training'] = False
            self._button('Training skirmish: off')
            self.reset('Skirmish: ordinary saved inputs (training off)')
            self._refresh()
            return False
        self.state['skirmish_training'] = True
        self.state['skirmish'] = None
        sk = self.ensure()
        if sk is None:
            self.state['skirmish_training'] = False
            self._button('Training skirmish: off')
            self._refresh()
            return False
        from input_play import SKIRMISH_TRAINING
        self._button('Training skirmish: ON (PORT_ONLY)')
        positions = sk['state'].get('positions') or {}
        self._show('%s: %s; end turn runs the NPC approach.'
                   % (SKIRMISH_TRAINING['label'],
                      ', '.join('%s %s' % (name, tuple(cell))
                                for name, cell in sorted(positions.items()))))
        self._refresh()
        return True

    # -- callbacks ---------------------------------------------------
    def attack(self):
        self._guard('attack', self._attack)

    def _attack(self):
        from combat_sim import skirmish_action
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
        self.finish(sk, skirmish_action(sk))

    def move(self, screen_x, screen_y, now_ms=None):
        self._guard('move', lambda: self._move(screen_x, screen_y, now_ms))

    def _move(self, screen_x, screen_y, now_ms=None):
        from combat_sim import skirmish_move
        sk = self.ensure()
        if sk is None:
            return
        if self.movement is None:
            self._show('Skirmish move unavailable: no movement executor')
            return
        world_x, world_y = self.movement.screen_to_world(screen_x, screen_y)
        target = (world_x // 12, world_y // 9)
        self.finish(sk, skirmish_move(
            sk, target, int(time.monotonic() * 1000) if now_ms is None
            else now_ms, movement=self.movement))

    def end_turn(self):
        self._guard('end_turn', self._end_turn)

    def _end_turn(self):
        from combat_sim import skirmish_end_turn
        sk = self.ensure()
        if sk is None:
            return
        self.finish(sk, skirmish_end_turn(sk))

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
        return lines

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

    def finish(self, sk, events):
        """Apply one action's events: occupancy, pools mirror, report."""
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
        cast = self.state.get('saved_cast')
        if cast is not None:
            self.state['saved_cast'] = (
                (st['life']['hero'], st['pools']['hero'][0],
                 st['pools']['hero'][1]),) + tuple(cast[1:])
        if self.label is None:
            return
        if not st['alive'].get('hero'):
            self._show('Skirmish over: hero down (LIFE ilon %d)'
                       % st['life']['ilon'])
            self._refresh()
            return
        if not st['alive'].get('ilon'):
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
        report = self.report(events)
        self._show(
            'Skirmish r%d turn=%s: hero LIFE %d EP %d AP %d | Ilon LIFE %d '
            '| ammo %d'
            % (sk['round'], sk.get('current'),
               st['life']['hero'], st['pools']['hero'][0],
               st['pools']['hero'][1], st['life']['ilon'], ammo_left)
            + (('\n' + '\n'.join(report)) if report else ''))
        self._refresh()
