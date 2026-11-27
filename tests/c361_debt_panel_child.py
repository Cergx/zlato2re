"""Child-process synthetic-control regression for the nonwalking debt Journey.

The parent test spawns this file so Tk stays out of the terminal-test process.
Controls are widget commands, not acceptance evidence; the real-pointer proof
is a separate gated harness.
"""
import hashlib
import io
import json
import os
import sys
from unittest import mock

repo, output, result_path = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path[:0] = [repo, os.path.join(repo, 'replay')]
import tkinter
import input_play
import placed_terminal

created = []
real_session = placed_terminal.PlacedTerminalSession


def capture(*args, **kwargs):
    session = real_session(*args, **kwargs)
    created.append(session)
    return session


def find_text(widget, text):
    for child in widget.winfo_children():
        try:
            if text in child.cget('text'):
                return child
        except Exception:
            pass
        found = find_text(child, text)
        if found is not None:
            return found
    return None


def find_combo(widget, needle):
    for child in widget.winfo_children():
        if child.winfo_class() == 'TCombobox':
            if any(needle in str(value) for value in child['values']):
                return child
        found = find_combo(child, needle)
        if found is not None:
            return found
    return None


def snapshot():
    buf = io.StringIO()
    created[0].print_inspect(buf)
    return json.loads(buf.getvalue())


def status(panel):
    return panel.journey_status.cget('text')


def choose_ordinal(panel, ordinal):
    button = find_text(panel, '%d.' % ordinal)
    assert button is not None, ('reply button', ordinal)
    button.invoke()
    panel.update()


def dismiss(panel):
    find_text(panel, 'Dismiss').invoke()
    panel.update()


def select_exit(panel, needle):
    combo = find_combo(panel, needle)
    assert combo is not None, ('exit', needle)
    combo.current(next(i for i, value in enumerate(combo['values'])
                       if needle in value))
    combo.event_generate('<<ComboboxSelected>>')
    panel.update()
    return combo.get()


def select_speaker(panel, person_id):
    combo = find_combo(panel, person_id)
    assert combo is not None, ('speaker', person_id)
    combo.current(next(i for i, value in enumerate(combo['values'])
                       if person_id in value))
    combo.event_generate('<<ComboboxSelected>>')
    panel.update()
    find_text(panel, 'Admit selected speaker').invoke()
    panel.update()


def take_exit(panel):
    find_text(panel, 'Take selected exit').invoke()
    panel.update()


def fake_mainloop(root, *args, **kwargs):
    root.update()
    launcher = find_text(root, 'Open nonwalking debt Journey')
    assert launcher is not None
    launcher.invoke()
    root.update()
    panels = [w for w in root.winfo_children()
              if isinstance(w, tkinter.Toplevel)]
    assert len(panels) == 1
    panel = panels[0]
    panel.update()
    session = created[0]
    assert session.level == 'l10_1' and not getattr(session, 'walk_mode', False)
    assert not hasattr(session, 'walker')
    stages = []

    find_text(panel, 'Open / nearest speaker').invoke()
    panel.update()
    assert session.view['phrase_key'] == 7807
    choose_ordinal(panel, 2)
    assert [(i.item_reference, i.amount)
            for i in session.hero_owner.current_owner.items] == [(812, 1000),
                                                                (532, 1)]
    dismiss(panel)
    stages.append('commander-grant')

    selected = select_exit(panel, 'tg_exit_L10_2.scr')
    take_exit(panel)
    assert session.level == 'l10_2' and session.target == (26, 277)
    select_speaker(panel, 'L10.P543_Anarchists_Agent')
    assert session.view['phrase_key'] == 7741
    choose_ordinal(panel, 1)
    assert session.view['phrase_key'] == 7750
    assert [(i.item_reference, i.amount)
            for i in session.hero_owner.current_owner.items] == [(812, 995),
                                                                (532, 1)]
    choose_ordinal(panel, 1)
    assert session.view['phrase_key'] == 7748
    stages.append('paid-debit')

    # Open-page travel refusal must preserve the page, exit choice and state.
    before = snapshot()
    wrong_selected = select_exit(panel, 'tg_exit_L10_1_4.scr')
    exit_combo = find_combo(panel, 'tg_exit_L10_1_4.scr')
    take_exit(panel)
    assert 'Journey exit refused' in status(panel)
    assert session.view['phrase_key'] == 7748
    assert exit_combo.get() == wrong_selected
    for key in ('identity', 'current_owner', 'committed_overrides',
                'quest_requests', 'script_owners', 'page', 'replies'):
        assert snapshot()[key] == before[key], key
    stages.append('open-page-refusal')

    dismiss(panel)
    assert exit_combo.get() == wrong_selected
    take_exit(panel)
    assert session.level == 'l10_1_4'
    assert session.target == (52, 60)
    assert session.entry_point['name'] == 'L10_1_4_e_L10_2'
    assert 'levels\\lvl\\l10_1_4.lvl' not in session.levels.by_name
    assert 'without walking' in status(panel)
    select_speaker(panel, 'L10.P551_Debted_Woman')
    assert session.view['phrase_key'] == 16931
    for _ in range(4):
        choose_ordinal(panel, 1)
    assert session.committed['L11_Turbern_Capital_n3_GetMoney'] == 1.0
    assert session.view is None
    stages.append('sef-assignment')

    find_text(panel, 'Open / nearest speaker').invoke()
    panel.update()
    assert session.view['phrase_key'] == 5175
    choose_ordinal(panel, 1)
    select_exit(panel, 'tg_exit_L10_2.scr')
    take_exit(panel)
    assert session.level == 'l10_2' and session.target == (44, 154)
    select_speaker(panel, 'L10.P552_Debtor')
    assert session.view['phrase_key'] == 8057
    for _ in range(5):
        choose_ordinal(panel, 1)
    assert session.view is None
    assert session._checkpoint_profile() == 'debt_repaid'
    assert session.committed['L11_Kredit_man_povtor'] == 3.0
    assert [(i.item_reference, i.amount)
            for i in session.hero_owner.current_owner.items] == [(812, 1495),
                                                                (532, 1)]
    stages.append('repayment-closed')

    entries = []

    def collect(widget):
        for child in widget.winfo_children():
            if child.winfo_class() == 'Entry':
                entries.append(child)
            collect(child)
    collect(panel)
    assert entries
    entries[0].delete(0, 'end')
    entries[0].insert(0, output)
    panel.update()
    find_text(panel, 'Save journey').invoke()
    panel.update()
    assert 'Journey saved' in status(panel)
    with open(output, 'rb') as fh:
        document = json.load(fh)
    assert document['schema'] == 24
    assert document['profile'] == (
        'calculated-placed-debt-repaid-closed-progress-v1')
    stages.append('visible-save')

    with open(output, 'rb') as fh:
        saved_bytes = fh.read()
    with open(result_path, 'w', encoding='utf-8') as fh:
        json.dump({'stages': stages,
                   'sha256': hashlib.sha256(saved_bytes).hexdigest()},
                  fh, ensure_ascii=False, sort_keys=True, indent=2)
    panel.destroy()
    root.destroy()


with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                       side_effect=fake_mainloop):
    with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                           side_effect=capture):
        input_play.main(['--play', 'l1_3'])
