"""PORT_ONLY training marks in installed image pixels, never input targets."""
from PIL import ImageDraw


def marked_frame(base, view, covered, preview):
    """Draw over the clean fitted frame, preserving body and HUD pixels."""
    image = base.copy()
    draw = ImageDraw.Draw(image)
    edge = '#101622'
    left, top = view.image_rect[:2]
    spacing = 9 * view.fit_scale[1] / view.scale
    dot = max(1, round(spacing / 3))
    radius = max(3, round(spacing * .6))

    def center(cell):
        x, y = view.world_to_widget((cell[0] * 12 + 6, cell[1] * 9 + 4))
        return round(x - left), round(y - top)

    x, y = center(preview['target'])
    r = radius
    box = (x - r, y - r, x + r, y + r)
    if not preview['ok']:
        for width, color in ((4, edge), (2, '#ff5464')):
            for d in (-r, r):
                draw.line((x - r, y - d, x + r, y + d), color, width)
    else:
        for cell in preview['cells'][1:-1]:
            a, b = center(cell)
            draw.ellipse((a - dot, b - dot, a + dot, b + dot),
                         fill='#64f6ff', outline=edge)
        if preview['reached']:
            draw.ellipse(box, outline=edge, width=3)
            draw.ellipse((x-r+1, y-r+1, x+r-1, y+r-1),
                         outline='#aaff60', width=2)
        else:
            draw.rectangle(box, outline=edge, width=3)
            draw.rectangle((x-r+1, y-r+1, x+r-1, y+r-1),
                           outline='#ff8750', width=1)
            a, b = center(preview['stop_cell'])
            draw.polygon(((a, b-r), (a+r, b), (a, b+r), (a-r, b)),
                         fill='#ffdc42', outline=edge)
    image.paste(base, mask=covered)
    return image
