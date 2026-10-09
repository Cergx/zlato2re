"""Portable scene viewer over the recovered GoldenLand resource slice.

Arrow keys only nudge the port's debug player state; native movement and
interaction triggers are not implemented. D cycles two captured Kotar
type-12 checkpoints, rendered from their record-backed SDB keys. Q exits.
"""
import os
import sys

_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO not in sys.path:
    sys.path.insert(0, _REPO)
OUT_DIR = os.path.join(_REPO, '.tmp', 'out')

_REPLAY = os.path.dirname(os.path.abspath(__file__))
if _REPLAY not in sys.path:
    sys.path.insert(0, _REPLAY)

from host_data import pak_data_dir
from scene_render import (DEBUG_MARK, Player, _composite_persons,
                          load_player_bmp, render_with_player)

KEYMAP = {
    'right': (1, 0),
    'left': (-1, 0),
    'down': (0, 1),
    'up': (0, -1),
}

SUB_X, SUB_Y = 24, 18


def apply_keys(player, keys):
    """Step the player for a sequence of key names. Returns the path taken."""
    path = [(player.x, player.y)]
    for k in keys:
        d = KEYMAP.get(k)
        if d is None:
            raise KeyError('unbound key %r' % k)
        player.step(*d)
        path.append((player.x, player.y))
    return path


def _player_sprite(engine_resources=None):
    """The port's player cutout from the configured engine-resource archive."""
    from pak_reader import Pak
    if engine_resources is None:
        base = pak_data_dir()
        engine_resources = Pak(os.path.join(base, 'engineres.pak'))
    return load_player_bmp(
        engine_resources.read('engineres\\hero_generator\\main.bmp'))


def compose(scene, player, sprite, scale=1, debug=False):
    """Compose real level actors and an optional port-controlled player."""
    import io
    from PIL import Image, ImageDraw
    base = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    if debug:
        draw = ImageDraw.Draw(base)
        for p in scene.placements:
            x, y = p['x'], p['y']
            draw.rectangle([x, y, x + SUB_X - 1, y + SUB_Y - 1],
                           outline=DEBUG_MARK, width=1)
    player_record = None
    if player is not None:
        if sprite is None:
            raise ValueError('a player sprite is required when composing a player')
        player_record = {'_sprite': sprite, 'y': player.y, 'x': player.x,
                         '_is_player': True}
    out = _composite_persons(base, scene, player=player_record, scale=scale)
    out = out.convert('RGB')
    if scale and scale != 1:
        out = out.resize((out.width // scale, out.height // scale),
                         Image.NEAREST)
    return out


def _wrap_dialogue(lines, font, width):
    wrapped = []
    for line in lines:
        current = ''
        for word in line.split():
            candidate = word if not current else current + ' ' + word
            if current and font.getlength(candidate) > width:
                wrapped.append(current)
                current = word
            else:
                current = candidate
        if current:
            wrapped.append(current)
    return wrapped


def compose_with_dialogue(scene, player, sprite, lines, scale=1,
                          box=(12, 12, 1010, 235), speaker=None):
    """Render a clearly labelled, record-backed dialogue checkpoint panel."""
    from PIL import ImageDraw
    img = compose(scene, player, sprite, scale)
    if lines:
        font = _ui_font()
        d = ImageDraw.Draw(img)
        d.rectangle(list(box), fill=(8, 8, 16), outline=(210, 180, 90))
        y = box[1] + 8
        if speaker:
            d.text((box[0] + 10, y), speaker, fill=(255, 220, 130),
                   font=font)
            y += 24
        for line in _wrap_dialogue(lines, font, box[2] - box[0] - 20):
            if y + 22 > box[3] - 4:
                break
            d.text((box[0] + 10, y), line, fill=(255, 240, 190), font=font)
            y += 24
    return img




def _ui_font(size=18):
    """A font that actually has Cyrillic, pinned so the frame is reproducible.

    PIL's default bitmap font renders every Cyrillic character as a tofu box,
    which silently produces an unreadable frame. The game ships no font file at
    all, so the font is a port choice - and an unordered glob would make the
    frame change with the OS font set. Try a fixed, verified order first and
    only fall back to a scan.
    """
    import glob
    from PIL import ImageFont
    pinned = ['C:/Windows/Fonts/times.ttf', 'C:/Windows/Fonts/arial.ttf',
              'C:/Windows/Fonts/tahoma.ttf', 'C:/Windows/Fonts/verdana.ttf']
    candidates = pinned + sorted(glob.glob('C:/Windows/Fonts/*.ttf'))
    for p in candidates:
        try:
            f = ImageFont.truetype(p, size)
        except Exception:
            continue
        if f.getmask('Привет').getbbox():
            return f
    raise RuntimeError('no Cyrillic-capable font found')


def walk_until_trigger(scene, start, keys):
    """Apply keys until the player reaches an occupied sub-cell.

    Returns (path, placement). placement is None if the walk never triggered.
    """
    from interaction import nearest_placement
    p = Player(scene, start[0], start[1])
    path = []
    for k in keys:
        if not p.step(*KEYMAP[k]):
            break
        path.append((p.x, p.y))
        hit = nearest_placement(scene, p.x, p.y)
        if hit is not None:
            return path, hit
    return path, None


def walk_from_outside_reach(scene, seed, direction='left'):
    """Walk onto `seed` from clearly outside trigger range.

    The start offset is derived from the trigger reach, not guessed: reaching
    takes REACH px, so a start only REACH+24 px away guarantees the player is
    outside range before the first step. Returns (path, placement).
    """
    from interaction import REACH, nearest_placement
    steps = (REACH + 24) // Player.STEP
    sx = seed['x'] + steps * Player.STEP
    sy = seed['y']
    p = Player(scene, sx, sy)
    # Refuse to run if the start is already in range - the walk must be real.
    if nearest_placement(scene, sx, sy) is not None:
        raise AssertionError('start is already inside trigger reach')
    path = []
    for _ in range(steps + 2):
        if not p.step(*KEYMAP[direction]):
            break
        path.append((p.x, p.y))
        hit = nearest_placement(scene, p.x, p.y)
        if hit is not None:
            return path, hit
    return path, None


def play(scene, scale=5, out_dir=OUT_DIR, start=(2088, 1566),
         dialogue_pages=()):
    """Show the real-resource port viewer; Q closes, D cycles captured pages."""
    import tkinter
    from PIL import ImageDraw, ImageTk

    if scene.lightmap_bytes is None:
        raise ValueError('no layer.jpg for %s' % scene.name)
    sprite = _player_sprite()
    player = Player(scene, start[0], start[1])
    state = {'done': False, 'dialogue_index': None}

    root = tkinter.Tk()
    root.title('zlato2re port viewer — ' + scene.name)
    label = tkinter.Label(root)
    label.pack()
    holder = {}
    frame_width = scene.width if scale == 1 else scene.width // scale
    frame_height = scene.height if scale == 1 else scene.height // scale
    dialogue_box = (
        12, 12, max(24, min(1010, frame_width - 12)),
        max(50, min(235, frame_height - 12)))

    def refresh():
        if state['done']:
            root.destroy()
            return
        index = state['dialogue_index']
        img = compose(scene, player, sprite, scale)
        if index is not None:
            page = dialogue_pages[index]
            img = compose_with_dialogue(
                scene, player, sprite, page['lines'], scale, dialogue_box,
                speaker=page['speaker'])
        overlay_y = 8 if index is None else img.height - 20
        ImageDraw.Draw(img).text(
            (8, overlay_y), 'PORT VIEW — arrows: debug nudge / D: captured Kotar '
            'page / Q: quit  (%d,%d)' % (player.x, player.y),
            fill=(255, 255, 0))
        holder['img'] = ImageTk.PhotoImage(img)
        label.configure(image=holder['img'])
        root.update()
        root.focus_force()

    def show_kotar_page():
        if not dialogue_pages:
            return
        old = state['dialogue_index']
        state['dialogue_index'] = (
            0 if old is None else (old + 1) % len(dialogue_pages))
        refresh()

    def quit_viewer():
        state['done'] = True
        refresh()

    def on_key(event):
        key = (event.keysym or '').lower()
        if key == 'q':
            quit_viewer()
        elif key == 'd':
            show_kotar_page()
        elif key in KEYMAP:
            player.step(*KEYMAP[key])
            refresh()

    root.bind_all('<Key>', on_key)
    tkinter.Button(root, text='Show captured Kotar checkpoint',
                   command=show_kotar_page).pack()
    tkinter.Button(root, text='Quit viewer', command=quit_viewer).pack()

    root.focus_force()
    output_dir = _project_output_dir(out_dir)
    os.makedirs(output_dir, exist_ok=True)
    compose(scene, player, sprite, scale).save(
        os.path.join(output_dir, 'play_start.png'))
    refresh()
    root.mainloop()
    compose(scene, player, sprite, scale).save(
        os.path.join(output_dir, 'play_last.png'))
    return player


def _project_output_dir(path):
    from pathlib import Path
    from automation.host_paths import immutable_input_roots

    output = Path(path).expanduser().resolve()
    project = Path(_REPO).resolve()
    if not output.is_relative_to(project):
        raise ValueError('output must stay inside the resolved project root')
    for key, root in immutable_input_roots().items():
        protected = Path(root).resolve()
        if output == protected or output.is_relative_to(protected):
            raise ValueError('output overlaps immutable input %s' % key)
    return os.fspath(output)


def _observed_kotar_pages(pak_levels, pak_sdb, level):
    """Resolve the two captured type-12 checkpoints; no dialogue VM is claimed."""
    import json
    from interaction import dialogue_phrase_keys, type12_dialogue_keys

    if level.lower() != 'l1_3':
        return []
    fixture_path = os.path.join(_REPO, 'evidence', 'scenarios',
                                'startup-kotar.json')
    with open(fixture_path, encoding='utf-8') as stream:
        fixture = json.load(stream)
    native = fixture['native']
    if native.get('status') != 'PROVEN_RUNTIME':
        raise ValueError('Kotar checkpoint lacks native runtime provenance')
    records = [
        ('captured Kotar checkpoint 1/2', native['type12_record'],
         native['checkpoint']),
        ('captured Kotar checkpoint 2/2',
         native['followup_checkpoint']['type12_record'],
         native['followup_checkpoint']),
    ]
    pages = []
    for index, (title, record_data, checkpoint) in enumerate(records):
        record = (bytes.fromhex(record_data['record_prefix_hex'])
                  + bytes.fromhex(record_data['reply_entries_hex']))
        phrase_key, reply_keys = type12_dialogue_keys(record)
        expected_phrase = record_data.get('phrase_key')
        if expected_phrase is not None and phrase_key != int(expected_phrase, 0):
            raise ValueError('%s phrase key disagrees with captured bytes' % title)
        expected_replies = record_data.get('reply_keys_offered')
        if expected_replies is not None and [
                hex(key) for key in reply_keys] != expected_replies:
            raise ValueError('%s reply keys disagree with captured bytes' % title)
        selected = record_data.get('selected_reply_key')
        if selected is not None and int(selected, 0) not in reply_keys:
            raise ValueError('%s selected reply is not offered' % title)

        rows = dialogue_phrase_keys(pak_levels, pak_sdb, level, record)
        if len(rows) != 1 + len(reply_keys) or any(row[2] is None for row in rows):
            raise ValueError('%s keys did not resolve to SDB text' % title)
        speakers = {row[0] for row in rows}
        if len(speakers) != 1:
            raise ValueError('%s record resolved inconsistent speakers' % title)
        lines = [row[2] for row in rows]
        if index == 0 and '%%HeroName' in lines[0]:
            observed = ' '.join(checkpoint['visible_text'][0].split())
            if 'Вертас' not in observed:
                raise ValueError('captured player name is unavailable for substitution')
            lines[0] = lines[0].replace('%%HeroName .', 'Вертас.')
            lines[0] = lines[0].replace('%%HeroName', 'Вертас')
        pages.append({'title': title, 'speaker': next(iter(speakers)),
                      'lines': lines,
                      'keys': [phrase_key, *reply_keys]})
    return pages


def _smoke(scene, sprite, pages, output_dir, scale=4):
    import hashlib
    from pathlib import Path
    from PIL import ImageChops, ImageStat

    output_dir = _project_output_dir(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    player = Player(scene, 2088, 1566)
    background = compose(scene, None, None, scale)
    frame = compose(scene, player, sprite, scale)
    if frame.size != (scene.width // scale, scene.height // scale):
        raise AssertionError('scaled frame dimensions disagree with scene')
    if ImageChops.difference(background, frame).getbbox() is None:
        raise AssertionError('player composition did not alter the real scene')
    if not any(value > 0 for value in ImageStat.Stat(frame).stddev):
        raise AssertionError('rendered scene is blank')

    frame_path = os.path.join(output_dir, 'l1_3-scene-player.png')
    frame.save(frame_path)
    print('scene=%s source=authoritative_zlato2 size=%dx%d actors=%d '
          'resolved_actors=%d' %
          (scene.name, scene.width, scene.height, len(scene.persons),
           sum(bool(person.get('res_name')) for person in scene.persons)))
    print('frame=%s sha256=%s renderable=yes' %
          (frame_path, hashlib.sha256(Path(frame_path).read_bytes()).hexdigest()))

    for index, page in enumerate(pages):
        dialogue = compose_with_dialogue(
            scene, player, sprite, page['lines'], scale,
            speaker=page['speaker'])
        if ImageChops.difference(frame, dialogue).getbbox() is None:
            raise AssertionError('dialogue checkpoint did not alter the frame')
        path = os.path.join(output_dir, 'kotar-checkpoint-%d.png' % (index + 1))
        dialogue.save(path)
        print('%s speaker=%s keys=%s frame_sha256=%s' %
              (page['title'], page['speaker'],
               ','.join(hex(key) for key in page['keys']),
               hashlib.sha256(Path(path).read_bytes()).hexdigest()))
    print('playable resource smoke passed; process exits without game launch')

def self_check(scene, out_dir=OUT_DIR):
    """Headless verification: scripted keys move the player, bounds hold."""
    p = Player(scene, 2088, 1566)
    start = (p.x, p.y)

    path = apply_keys(p, ['right'] * 8)
    assert path[-1] == (start[0] + 8 * p.STEP, start[1]), \
        'right did not move 8 steps'
    assert all(b[0] - a[0] == p.STEP and a[1] == b[1]
               for a, b in zip(path, path[1:])), 'x stepped unevenly'

    q = Player(scene, 2000, 1566)
    walked = 0
    while q.step(-1, 0):
        walked += 1
        assert walked < 500, 'never hit a boundary'
    assert q.blocked(q.x - p.STEP, q.y), 'stopped with no blocking cell ahead'

    for x, y in path:
        assert 0 <= x < scene.width and 0 <= y < scene.height, 'left the frame'
        assert not scene.void_mask[y // SUB_Y][x // SUB_X], 'ended on void'

    os.makedirs(out_dir, exist_ok=True)
    shot = os.path.join(out_dir, 'input_frame.png')
    render_with_player(scene, shot, p.x, p.y)

    # Negative control: an unbound key must raise, not silently no-op.
    try:
        apply_keys(p, ['jump'])
    except KeyError:
        pass
    else:
        raise AssertionError('unbound key was accepted')

    print('8 x right: %s -> %s (STEP=%d)' % (start, path[-1], p.STEP))
    print('walked left %d steps before the void refused at x=%d' % (walked, q.x))
    print('frame: %s' % shot)
    print('input self-check passed')


def _approachable(scene):
    """First placement walkable from a start that is outside trigger reach.

    Checks the two properties that actually matter - the start is clear of
    every placement, and the run to the placement is walkable - rather than
    scoring neighbours by row, which misses off-row neighbours.
    """
    from interaction import REACH, nearest_placement
    steps = (REACH + 24) // Player.STEP
    for seed in scene.placements:
        sx = seed['x'] + steps * Player.STEP
        if sx >= scene.width:
            continue
        if nearest_placement(scene, sx, seed['y']) is not None:
            continue
        p = Player(scene, sx, seed['y'])
        ok = 0
        for _ in range(steps):
            if not p.step(-1, 0):
                break
            ok += 1
        if ok >= steps:
            return seed
    return None



def _lit_pixels(img, box):
    """Bright pixels inside a box - the dialogue ink is (255,240,190)."""
    crop = img.crop(box).convert('RGB')
    return sum(1 for r, g, b in crop.getdata()
               if r > 200 and g > 180 and b > 120)


def slice_check(pak_scripts, level, scene, out_dir=OUT_DIR):
    """Prove the vertical slice end to end: walk -> placement -> dialogue.

    Uses a level whose persons yield lines passing the is_prose filter. The
    older wording here said tag-22 prose and all tag 22; both were wrong.
    **Tag 22 is a generic string-value tag, not a prose tag**, and across the
    reachable link graph only ONE Cyrillic sentence exists in total, so the
    count of "prose" here is whatever a Cyrillic-length heuristic admits.
    """
    from interaction import (REACH, dialogue_for_level, level_persons,
                            nearest_person)
    lines = dialogue_for_level(pak_scripts, level)
    assert lines, '%s has no person with prose' % level
    persons = level_persons(pak_scripts, level)
    assert persons, '%s has no person scripts' % level

    # Choose a placement that can actually be APPROACHED: several here sit
    # against void, and neighbours sit close enough that a fixed start is
    # already inside some placement's trigger reach. Rather than score a proxy
    # metric, pick the first placement whose east start is verifiably clear
    # and which has walkable room between the start and the placement.
    seed = _approachable(scene)
    assert seed is not None, (
        'no placement in %s can be approached from outside trigger reach'
        % scene.name)
    path, hit = walk_from_outside_reach(scene, seed)
    assert hit is not None, 'walked back without triggering a placement'
    assert (hit['x'], hit['y']) == (seed['x'], seed['y']), (
        'triggered on id=%s (%d,%d) but seeded id=%s (%d,%d) - the walk hit a '
        'neighbour, so this proves nothing about the intended cell'
        % (hit['id'], hit['x'], hit['y'], seed['id'], seed['x'], seed['y']))
    p = Player(scene, path[-1][0], path[-1][1])
    sprite = _player_sprite()
    # The start is REACH+24px away and STEP is 12, so the first in-range
    # position is ceil((REACH+24-REACH)/STEP) = 2 steps. Requiring more would
    # be arbitrary; the real guarantee is that the START was out of range,
    # which walk_from_outside_reach refuses to run without.
    assert len(path) >= 2, 'trigger fired with no movement at all'

    # Pixel control: "saved without throwing" is not "the line is visible".
    # Render the same frame with and without the dialogue and require the
    # panel region to actually change, so tofu boxes or a silently skipped
    # draw call cannot pass as a rendered panel.
    box = (12, 12, 700, 150)
    # Attribute the panel to the nearest RENDERED person: geometry, not a
    # native speaker claim. Falls back to no speaker line when nobody is
    # in reach (placements carry no names; honesty over completeness).
    who = nearest_person(scene, path[-1][0], path[-1][1])
    speaker = (who.get('display_name') or who.get('name')) if who else None
    with_text = compose_with_dialogue(scene, p, sprite, lines, 1, box,
                                      speaker=speaker)
    without = compose_with_dialogue(scene, p, sprite, [], 1, box)
    lit = _lit_pixels(with_text, box)
    dark = _lit_pixels(without, box)
    # The threshold counts only the ink colour, not the panel border, so the
    # delta is the glyphs themselves. Require a floor, not just >0: four lines
    # of Cyrillic produce well over a thousand pixels, so a handful of stray
    # antialiased border pixels cannot satisfy this.
    assert lit - dark >= 200, (
        'panel region changed by only %d px (%d vs %d) - text not drawn'
        % (lit - dark, lit, dark))

    os.makedirs(out_dir, exist_ok=True)
    shot = os.path.join(out_dir, 'slice_%s_dialogue.png' % level)
    with_text.save(shot)

    # Deliberately NOT called prose: is_prose only asks whether a string is
    # Cyrillic with three or more letters, so an NPC NAME record passes it
    # exactly as speech does. On l93_4 three of the four lines are the names
    # Veles, Kroner and Belobog and only one is actual speech. Calling these
    # prose lines overstated what has been recovered.
    print('%s: %d persons, %d Cyrillic lines (is_prose is a text heuristic; '
          'names pass it too)' % (level, len(persons), len(lines)))
    print('triggered at x=%d y=%d after %d steps'
          % (hit['x'], hit['y'], len(path)))
    for t in lines[:3]:
        print('   says: %s' % t[:60])
    print('frame: %s' % shot)
    return lines


def controls(pak_scripts, level, scene):
    """Negative controls for slice_check, so the chain cannot pass by luck."""
    from interaction import REACH, dialogue_for_level, nearest_placement
    seed = _approachable(scene)
    assert seed is not None
    sx = seed['x'] + ((REACH + 24) // Player.STEP) * Player.STEP
    assert nearest_placement(scene, sx, seed['y']) is None, \
        'control 1: start must be outside trigger reach'
    path, hit = walk_from_outside_reach(scene, seed)
    assert hit is not None and len(path) >= 2 and path[0] != path[-1], \
        'control 2: the walk must actually move the player'
    assert nearest_placement(scene, 0, 0) is None, \
        'control 3: empty space must not trigger'
    lines = dialogue_for_level(pak_scripts, level)
    assert any(any(0x410 <= ord(ch) <= 0x44F for ch in t) for t in lines), \
        'control 4: text must contain real Cyrillic'
    print('slice controls passed (4)')
    return lines


def main(argv=None):
    import argparse
    from scene_render import Pak, _appearance_paks, load_scene

    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--play', action='store_true',
                       help='open the port scene viewer (arrows are debug nudges)')
    modes.add_argument('--slice', action='store_true',
                       help='run the existing script-dialogue slice checks')
    modes.add_argument('--smoke', action='store_true',
                       help='render real l1_3 resources and captured Kotar pages')
    parser.add_argument('--scale', type=int)
    parser.add_argument('--output', default=OUT_DIR)
    parser.add_argument('level', nargs='?')
    args = parser.parse_args(argv)

    scale = args.scale if args.scale is not None else (5 if args.play else 4)
    if scale < 1:
        parser.error('--scale must be a positive integer')
    default_level = 'l93_4' if args.slice else 'l1_3'
    level = args.level or default_level
    if args.smoke and level.lower() != 'l1_3':
        parser.error('--smoke is pinned to the recovered l1_3 checkpoint')

    data = pak_data_dir()
    levels = Pak(os.path.join(data, 'levels.pak'))
    scripts, persons = _appearance_paks()
    scene = load_scene(levels, level, levels, scripts_pak=scripts,
                       persons_pak=persons)

    if args.play:
        pages = _observed_kotar_pages(
            levels, Pak(os.path.join(data, 'sdb.pak')), level)
        play(scene, scale, args.output, dialogue_pages=pages)
    elif args.smoke:
        pages = _observed_kotar_pages(
            levels, Pak(os.path.join(data, 'sdb.pak')), level)
        if len(pages) != 2:
            raise RuntimeError('expected two record-backed Kotar checkpoints')
        sprite = _player_sprite(Pak(os.path.join(data, 'engineres.pak')))
        _smoke(scene, sprite, pages, args.output, scale)
    elif args.slice:
        controls(scripts, level, scene)
        slice_check(scripts, level, scene)
    else:
        self_check(scene)


if __name__ == '__main__':
    main()