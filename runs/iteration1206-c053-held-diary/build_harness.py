from pathlib import Path
import ast
import hashlib

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'runs/iteration1194-c052-composed-journal/viewer_verify.py'
OUT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)
source = SOURCE.read_text(encoding='utf-8')

def sub(old, new, count=1):
    global source
    actual = source.count(old)
    assert actual == count, (old[:120], actual, count)
    source = source.replace(old, new)

sub("OUT = (ROOT / 'runs' / 'iteration1194-c052-composed-journal').resolve()",
    "OUT = (ROOT / 'runs' / 'iteration1206-c053-held-diary').resolve()")
sub("    journal_events = []\n    route_dir = OUT / active_route",
    "    journal_events = []\n    held_clock_snapshot = None\n    held_poll_receipts = []\n    route_dir = OUT / active_route")
sub("            'dialogue_error': state.get('dialogue_error'),\n",
    "            'dialogue_error': state.get('dialogue_error'),\n"
    "            'clock_snapshot': (None if state.get('game_clock') is None else\n"
    "                               list(state['game_clock'].snapshot())),\n"
    "            'clock_active': (None if state.get('game_clock') is None else\n"
    "                             state['game_clock'].active),\n")
old = '''    def await_closed():
        quests = state.get('current_quests')
        if quests is None:
            raise AssertionError('calculated Kotar quest session disappeared')
        if quests.notification_count:
            root.after(200, lambda: guarded(await_closed))
            return
        event = snapshot('closed-after-settlement')
        assert event['presentation_closed'] is True, event
        assert event['dialogue_index'] is None, event
        assert event['script_state']['L1_Svetlograd_s1_MainQuest'] == 1.0, event
        assert event['script_state']['L1_Svetlograd_n1_GetWeapon'] == 0.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0 and event['quest_roots'], event
        diary = state['current_diary']
        matches = [row for row in diary.roots if row.key == 482]
        assert len(matches) == 1, diary
        row = matches[0]
        assert row.date_words == (1124, 5, 11), row
        assert row.children == (483,), row
        assert quests.pending == (), quests
        send_j('open-earned-journal-key')
        later(earned_journal_opened)
'''
new = '''    def await_closed():
        quests = state.get('current_quests')
        if quests is None:
            raise AssertionError('calculated Kotar quest session disappeared')
        if quests.notification_count:
            root.after(200, lambda: guarded(await_closed))
            return
        event = snapshot('closed-after-settlement-while-held')
        assert event['presentation_closed'] is True, event
        assert event['dialogue_index'] is None, event
        assert event['script_state']['L1_Svetlograd_s1_MainQuest'] == 1.0, event
        assert event['script_state']['L1_Svetlograd_n1_GetWeapon'] == 0.0, event
        assert event['owner_ref1019_count'] == 1 and event['owner_money'] == 1000, event
        assert event['quest_pending'] == 0 and event['quest_roots'], event
        assert event['clock_active'] is False, event
        diary = state['current_diary']
        matches = [row for row in diary.roots if row.key == 482]
        assert len(matches) == 1, diary
        row = matches[0]
        assert tuple(row.date_words) == tuple(held_clock_snapshot[:3]), (row, held_clock_snapshot)
        assert row.date_words == (1124, 5, 11), row
        assert row.children == (483,), row
        assert quests.pending == (), quests
        click_widget(live_button('Resume calculated clock (PORT_ONLY)'),
                     'resume-after-held-diary-enqueue')
        later(resumed_after_diary)

    def resumed_after_diary():
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('same live session clock did not resume')
        diary = state['current_diary']
        row = next(row for row in diary.roots if row.key == 482)
        if tuple(row.date_words) != tuple(held_clock_snapshot[:3]):
            raise AssertionError('resume changed already-earned diary date')
        snapshot('resumed-clock-diary-date-preserved')
        send_j('open-earned-journal-key')
        later(earned_journal_opened)
'''
sub(old, new)
old = '''    def initial_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x40A2, 0x3551], page
        snapshot('initial-page')
        choose(0x3551, second_page)
'''
new = '''    def initial_page():
        page = state['dialogue_page']
        assert page['keys'] == [0x40A2, 0x3551], page
        snapshot('initial-page-running')
        clock = state.get('game_clock')
        if clock is None or not clock.active:
            raise AssertionError('ordinary dialogue did not expose a running session clock')
        click_widget(live_button('Hold calculated clock (PORT_ONLY)'),
                     'hold-before-ordinary-kotar-progression')
        later(begin_held_poll, delay=250)

    def begin_held_poll():
        nonlocal held_clock_snapshot
        held = state.get('game_clock')
        if held is None or held.active:
            raise AssertionError('visible hold control did not suspend the live session clock')
        held_clock_snapshot = tuple(held.snapshot())
        snapshot('held-clock-before-progression')
        root.after(75, lambda: guarded(check_held_poll))
    def check_held_poll():
        clock = state.get('game_clock')
        if clock is None or clock.active:
            raise AssertionError('held session clock resumed before diary enqueue')
        held_poll_receipts.append({
            'after_id': state.get('clock_after_id'),
            'snapshot': list(clock.snapshot()),
        })
        if len(held_poll_receipts) < 6:
            root.after(75, lambda: guarded(check_held_poll))
            return
        ids = [row['after_id'] for row in held_poll_receipts]
        if len(set(ids)) < 2:
            raise AssertionError('existing clock timer did not continue polling while held')
        if any(tuple(row['snapshot']) != held_clock_snapshot
               for row in held_poll_receipts):
            raise AssertionError('live held clock words changed before dialogue choices')
        choose(0x3551, second_page)
'''
sub(old, new)
sub("    def earned_journal_reopened_closed():\n"
    "        if state.get('quest_window') is not None:\n"
    "            raise AssertionError('Journal should be closed before HUD access')\n"
    "        click_hud_journal()\n"
    "        later(earned_journal_hud_opened)\n",
    "    def earned_journal_reopened_closed():\n"
    "        if state.get('quest_window') is not None:\n"
    "            raise AssertionError('Journal should be closed before retained repeat')\n"
    "        start_retained_repeat()\n")
sub("        'foreground_restored': (not foreground_before\n                                or foreground_after == foreground_before),\n",
    "        'foreground_restored': (not foreground_before\n                                or foreground_after == foreground_before),\n"
    "        'held_clock_snapshot': (None if held_clock_snapshot is None else\n"
    "                                list(held_clock_snapshot)),\n"
    "        'held_poll_receipts': held_poll_receipts,\n")
sub("active_route = 'attempt2-scale%d-context-b' % active_scale",
    "active_route = 'held-diary-scale%d' % active_scale")
sub("'schema': 1, 'iteration': 1194, 'cycle': 'RE-C052 r2/G6',",
    "'schema': 1, 'iteration': 1206, 'cycle': 'RE-C053 r2/G1',")
sub("    'iteration': 1194,\n    'cycle': 'RE-C052 r2/G6',",
    "    'iteration': 1206,\n    'cycle': 'RE-C053 r2/G1',")
sub("    'attempt': 2,\n", "    'attempt': 1,\n")
sub("    'scope': ('Visible calculated-port Journal after the supported 31B4 -> '\n              '52/3AAD -> 3B2F/3583 dialogue route; not native world execution.'),",
    "    'scope': ('Visible calculated-port diary earned through supported Kotar '\n              'dialogue while the ordinary session clock is visibly held, then resumed; '\n              'not native world execution.'),")
sub("    'prior_attempts': [{\n        'attempt': 1,\n        'route': 'scale1-context-b',\n        'status': 'failed',\n        'manifest': 'runs/iteration1194-c052-composed-journal/scale1-context-b-manifest.json',\n        'failure': ('HUD point validation used pre-fit source dimensions '\n                    'instead of realized display dimensions; cleanup also '\n                    'captured the active root rather than pre-run foreground.'),\n    }],",
    "    'prior_attempts': [],")
sub("        'empty_before_progression': True,\n        'ordinary_supported_dialogue_choices': True,",
    "        'empty_before_progression': True,\n        'ordinary_supported_dialogue_choices': True,\n"
    "        'clock_held_before_and_during_ordinary_progression': True,\n"
    "        'existing_poll_timer_continued_while_held': True,\n"
    "        'held_diary_date_matches_live_clock': True,\n"
    "        'resume_preserved_earned_diary_date': True,")
sub("    assert roots[0]['date_words'] == (1124, 5, 11), roots[0]\n",
    "    assert roots[0]['date_words'] == tuple(run['held_clock_snapshot'][:3]), roots[0]\n"
    "    assert run['held_clock_snapshot'][:3] == [1124, 5, 11], run['held_clock_snapshot']\n"
    "    assert len(run['held_poll_receipts']) >= 6, run['held_poll_receipts']\n"
    "    assert len({row['after_id'] for row in run['held_poll_receipts']}) >= 2, run['held_poll_receipts']\n"
    "    assert all(row['snapshot'] == run['held_clock_snapshot']\n"
    "               for row in run['held_poll_receipts']), run['held_poll_receipts']\n"
    "    assert any(event['name'] == 'resumed-clock-diary-date-preserved'\n"
    "               and event['clock_active'] is True\n"
    "               and event['diary_roots'][0]['date_words'] == roots[0]['date_words']\n"
    "               for event in run['events']), run['events']\n")
sub("if event['name'] == 'initial-page')",
    "if event['name'] == 'initial-page-running')")
sub("if event['name'] == 'closed-after-settlement']",
    "if event['name'] == 'closed-after-settlement-while-held']")
sub("Iteration1194 composed diary consumer route timed out",
    "Iteration1206 held-diary consumer route timed out")
sub("assert len(earned) == 3, (route, run['journal_events'])",
    "assert len(earned) == 2, (route, run['journal_events'])")
sub("    assert any(event['kind'] == 'mouse_hud_click'\n"
    "               for event in run['input_events']), run",
    "    assert any(event['kind'] == 'keyboard_sendinput'\n"
    "               and event['action'] == 'reopen-earned-journal-key'\n"
    "               for event in run['input_events']), run")
sub("        'mouse_hud_open': True,",
    "        'keyboard_journal_reopen': True,")
TARGET = OUT / 'viewer_verify.py'
TARGET.write_text(source, encoding='utf-8')
ast.parse(source, filename=str(TARGET))
print({'target': TARGET.as_posix(), 'sha256': hashlib.sha256(TARGET.read_bytes()).hexdigest(),
       'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
       'bytes': TARGET.stat().st_size})
