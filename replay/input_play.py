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
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scene_render import Player, render_with_player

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


def compose(scene, player, sprite, scale=1):
    """Background + placements + player, at one position."""
    import io
    from PIL import Image, ImageDraw
    base = Image.open(io.BytesIO(scene.lightmap_bytes)).convert('RGB')
    draw = ImageDraw.Draw(base)
    for p in scene.placements:
        x, y = p['x'], p['y']
        draw.rectangle([x, y, x + SUB_X - 1, y + SUB_Y - 1],
                       outline=(0, 255, 0), width=1)
    x = player.x - sprite.width // 2
    y = player.y - sprite.height
    base.paste(sprite, (x, y), sprite)
    if scale and scale != 1:
        base = base.resize((base.width // scale, base.height // scale),
                           Image.NEAREST)
    return base


def play(scene, scale=2, out_dir='.tmp/out', start=(2088, 1566)):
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


def self_check(scene, out_dir='.tmp/out'):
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


if __name__ == '__main__':
    from scene_render import Pak, load_scene
    data = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    pak = Pak(os.path.join(data, 'levels.pak'))
    if '--play' in sys.argv:
        play(load_scene(pak, 'l1_3', pak))
    else:
        self_check(load_scene(pak, 'l1_3', pak))