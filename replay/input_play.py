"""Drive the rendered scene with real keyboard input.

The milestone asks for "basic player movement/input"; programmatic stepping alone
did not satisfy it. This is a Pillow/Tk window whose key handler calls
Player.step, so one code path serves both a human and a scripted headless check.

Proven from the binary: WndProc root 0x120C99D8 and the WH_KEYBOARD_LL hook at
0x120C22D8, with a raw key table at 0x1212555C.

NOT recovered: the key-to-movement mapping. Movement ownership is still
UNKNOWN - the recorded finding is that movement is neither arrow-driven nor
WASD-driven in this build, and must come from the mouse path at 0x120C9A62 or
from DirectInput polling that bypasses the WndProc. The arrow-key mapping below
is this port's own choice, chosen because it is driveable headlessly.
"""
import os

# Slice frames must land inside the project tree regardless of the caller's
# working directory: a bare relative '.tmp/out' writes wherever the process
# happens to be, which can escape the repo and violates the charter rule that
# controllable output stays under G:/ws/zlato2re.
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(_REPO, '.tmp', 'out')
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scene_render import DEBUG_MARK, Player, render_with_player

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


def _player_sprite():
    """The player figure, cut out of the hero_generator creation screen."""
    from pak_reader import Pak
    from scene_render import load_player_bmp
    base = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    pak = Pak(os.path.join(base, 'engineres.pak'))
    return load_player_bmp(pak.read('engineres\\hero_generator\\main.bmp'))


def compose(scene, player, sprite, scale=1, debug=False):
    """Background + player, at one position.

    The placement rectangles are debug scaffolding and are drawn ONLY when
    debug=True. This loop previously ran unconditionally here as well as in
    scene_render, so the shipped slice frame carried green markers.
    """
    import io
    from PIL import Image, ImageDraw
    base = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    if debug:
        draw = ImageDraw.Draw(base)
        for p in scene.placements:
            x, y = p['x'], p['y']
            draw.rectangle([x, y, x + SUB_X - 1, y + SUB_Y - 1],
                           outline=DEBUG_MARK, width=1)
    x = player.x - sprite.width // 2
    y = player.y - sprite.height
    base.paste(sprite, (x, y), sprite)
    if scale and scale != 1:
        base = base.resize((base.width // scale, base.height // scale),
                           Image.NEAREST)
    return base


def compose_with_dialogue(scene, player, sprite, lines, scale=1,
                          box=(12, 12, 700, 150), speaker=None):
    """The play frame plus a dialogue panel drawn over it.

    The panel is this port's own presentation. `speaker` is the display
    name of the nearest rendered person (interaction.nearest_person):
    geometry attribution, NOT a native speaker claim - which person
    speaks, and the placement->dialogue join, are NOT recovered from
    the binary. The trigger stays proximity to an occupied sub-cell
    (interaction.nearest_placement) and the text stays whatever the
    level's persons can say (interaction.dialogue_for_level).
    See the docstring in interaction.py.
    """
    from PIL import Image, ImageDraw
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
        for line in lines[:7]:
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


def play(scene, scale=2, out_dir=OUT_DIR, start=(2088, 1566)):
    """Live window: arrow keys move the player, Q quits."""
    import tkinter
    from PIL import ImageTk

    if scene.lightmap_bytes is None:
        raise ValueError('no layer.jpg for %s' % scene.name)
    sprite = _player_sprite()
    player = Player(scene, start[0], start[1])
    state = {'done': False}

    root = tkinter.Tk()
    root.title('zlato2re ' + scene.name)
    label = tkinter.Label(root)
    label.pack()
    holder = {}

    def refresh():
        if state['done']:
            root.destroy()
            return
        img = compose(scene, player, sprite, scale)
        ImageDraw = __import__('PIL.ImageDraw', fromlist=['ImageDraw'])
        ImageDraw.Draw(img).text((8, 8), 'arrows move / Q quits  (%d,%d)'
                                 % (player.x, player.y), fill=(255, 255, 0))
        holder['img'] = ImageTk.PhotoImage(img)
        label.configure(image=holder['img'])
        root.update()

    def on_key(event):
        k = (event.keysym or '').lower()
        if k == 'q':
            state['done'] = True
        elif k in KEYMAP:
            player.step(*KEYMAP[k])
            refresh()

    root.bind('<Key>', on_key)
    os.makedirs(out_dir, exist_ok=True)
    compose(scene, player, sprite, scale).save(
        os.path.join(out_dir, 'play_start.png'))
    refresh()
    root.mainloop()
    compose(scene, player, sprite, scale).save(
        os.path.join(out_dir, 'play_last.png'))
    return player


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


if __name__ == '__main__':
    from scene_render import Pak, load_scene
    data = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    pak = Pak(os.path.join(data, 'levels.pak'))
    # Bare run = the movement self-check on l1_3, matching the other modules.
    # --slice needs a level whose persons yield lines passing the is_prose
    # filter. l1_3 (the movement scene) yields none, so --slice defaults to
    # l93_4.
    #
    # MEASURED OVER THE COMPLETE POPULATION, and it deflates what this panel
    # can be: every scripts\dialogs\*.cs entry - all 555, all decoding
    # without error - yields 79,633 tag strings, of which only 15 bear ANY
    # Cyrillic (3+ Cyrillic letters, no length floor), and those are single
    # words and proper nouns such as Eduardt, Ilon and Ovtsa - not utterances.
    # Exactly ONE is sentence-length (len>=25 and 20+ Cyrillic letters): the
    # Kotara line. The same single string is what build_index reaches, what the 11
    # RS_StartDialog trigger files hold, and what a decompressed sweep of every
    # pak locates in one file.
    # **So this panel renders a VOICE-ASSET MANIFEST, not a text corpus: the
    # thousands of tag-22 strings are .ogg voice paths and identifiers. An
    # earlier version of this comment claimed 8 of 555 .cs files and 15 lines
    # of prose; that is falsified by the measurement above.**
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if args:
        level = args[0]
    elif '--slice' in sys.argv:
        level = 'l93_4'
    else:
        level = 'l1_3'
    scene = load_scene(pak, level, pak)
    if '--play' in sys.argv:
        play(scene)
    elif '--slice' in sys.argv:
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        controls(scripts, level, scene)
        slice_check(scripts, level, scene)
    else:
        self_check(scene)