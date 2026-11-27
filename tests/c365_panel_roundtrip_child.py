import io, json, os, sys, tkinter
from unittest import mock

repo, saved, result_path = sys.argv[1:4]
held_load = len(sys.argv) > 4 and sys.argv[4] == 'held'
sys.path[:0] = [repo, os.path.join(repo, 'replay')]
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


def all_widgets(widget):
    for child in widget.winfo_children():
        yield child
        yield from all_widgets(child)


def choose_combo(panel, needle):
    for widget in all_widgets(panel):
        if widget.winfo_class() != 'TCombobox':
            continue
        for index, value in enumerate(tuple(widget['values'])):
            if needle in value:
                widget.current(index)
                widget.event_generate('<<ComboboxSelected>>')
                panel.update()
                return
    raise AssertionError('no combo row: ' + needle)


def take_exit(panel, needle):
    choose_combo(panel, needle)
    find_text(panel, 'Take selected exit').invoke()
    panel.update()


def admit(panel, needle):
    choose_combo(panel, needle)
    button = find_text(panel, 'Admit selected speaker')
    if button is None:
        print('BUTTONS', [w.cget('text') for w in all_widgets(panel)
                         if w.winfo_class() == 'Button'], file=sys.stderr)
    button.invoke()
    panel.update()


def reply(panel, number=1):
    button = find_text(panel, '%d.' % number)
    assert button is not None, 'reply %d' % number
    button.invoke()
    panel.update()



def state():
    buf = io.StringIO()
    created[0].print_inspect(buf)
    rows = json.loads(buf.getvalue())
    return {key: rows.get(key) for key in (
        'current_owner', 'committed_overrides', 'quest_requests',
        'script_owners')}


def fake_mainloop(root, *args, **kwargs):
    root.update()
    launcher = find_text(root, 'Open earned repaid P552 journey')
    assert launcher is not None
    launcher.invoke()
    root.update()
    panels = [w for w in root.winfo_children()
              if isinstance(w, tkinter.Toplevel)]
    assert len(panels) == 1
    panel = panels[0]
    session = created[0]
    if held_load:
        entries = [w for w in all_widgets(panel)
                   if w.winfo_class() == 'Entry']
        assert entries
        old_view = session.view
        entries[0].insert(0, os.path.join(repo, 'runs', 'missing-load.json'))
        panel.update()
        find_text(panel, 'Load journey').invoke()
        panel.update()
        assert 'refused' in panel.journey_status.cget('text')
        assert find_text(panel, 'Admit selected speaker') is None
        assert session.view == old_view
        entries[0].delete(0, 'end')
        entries[0].insert(0, saved)
        find_text(panel, 'Load journey').invoke()
        panel.update()
        assert 'Journey loaded' in panel.journey_status.cget('text')
        assert session.level == 'l10_2'
    before = state()

    find_text(panel, 'Open / nearest speaker').invoke()
    panel.update()
    assert session.view['phrase_key'] == 16934
    take_exit(panel, 'L10_1_4 tg_exit_L10_1_4.scr')
    assert session.view['phrase_key'] == 16934
    assert 'cannot travel while a page is open' in panel.journey_status.cget('text')
    reply(panel)
    assert session.view is None
    exit_combo = None
    for widget in all_widgets(panel):
        if (widget.winfo_class() == 'TCombobox'
                and any('tg_exit_L10_1_4.scr' in value
                        for value in tuple(widget['values']))):
            exit_combo = widget
            break
    assert exit_combo is not None
    choose_combo(panel, 'L10_1_4 tg_exit_L10_1_4.scr')
    selected_index = exit_combo.current()
    real_travel = real_session.travel_to
    fault = {'pending': True}

    def flaky_travel(instance, *args, **kwargs):
        adopted = real_travel(instance, *args, **kwargs)
        if fault['pending']:
            fault['pending'] = False
            raise OSError('injected destination preparation failure')
        return adopted

    with mock.patch.object(real_session, 'travel_to', flaky_travel):
        find_text(panel, 'Take selected exit').invoke()
        panel.update()
    assert session.level == 'l10_2' and session.view is None
    assert 'refused' in panel.journey_status.cget('text')
    assert exit_combo.current() == selected_index
    find_text(panel, 'Take selected exit').invoke()
    panel.update()
    assert session.level == 'l10_1_4' and session.target == (52, 60)

    admit(panel, 'L10.P551_Debted_Woman')
    assert session.view['phrase_key'] == 5175
    reply(panel)
    take_exit(panel, 'L10_2 tg_exit_L10_2.scr')
    assert session.level == 'l10_2'

    admit(panel, 'L10.P552_Debtor')
    assert session.view['phrase_key'] == 16934
    reply(panel)
    take_exit(panel, 'L10_1_4 tg_exit_L10_1_4.scr')
    admit(panel, 'L10.P551_Debted_Woman')
    assert session.view['phrase_key'] == 5175
    assert not getattr(session, 'walk_mode', False)
    assert state() == before
    with open(result_path, 'w', encoding='utf-8') as stream:
        json.dump({'stages': ['restored-ketil', 'open-refusal', 'fault-refusal',
                              'sef-out', 'grimhild-close', 'ketil-return',
                              'reopen'],
                   'owner': before['current_owner']}, stream,
                  ensure_ascii=False)
    panel.destroy()
    root.destroy()


with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                       side_effect=fake_mainloop):
    with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                           side_effect=capture):
        argv = ['--play', 'l10_2']
        if not held_load:
            argv += ['--resume-checkpoint', saved]
        input_play.main(argv)
print('C365_PANEL_ROUNDTRIP_OK')
