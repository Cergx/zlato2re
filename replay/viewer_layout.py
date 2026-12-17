"""Map/panel geometry for the RL_5 Viewer window.

One place decides how the rendered map is displayed and where the
details panel sits, so the drawn frame, the markers and the click
mapping share the same numbers. Pure functions: the caller hands in
the sizes it actually has (container sizes) and gets rectangles back;
nothing here reads the screen or fixes a size for one monitor.

Coordinates, in order:

- *world*: scene pixels, the space the movement and camera use;
- *source frame*: the composed render, world shifted by the camera;
- *displayed image*: the source frame after ``fit_render_size``
  (downscale only) - what the label actually shows;
- *widget*: the label's own pixels; the image sits at
  :func:`displayed_image_rect` inside it (the label anchor places it,
  it may be larger than the image).
"""
from ui_panel import fit_render_size, image_point_to_frame

#: Width of the details panel when it stands beside the map.
SIDE_PANEL_WIDTH = 380
#: The map keeps at least this width before the panel moves to the side.
SIDE_PANEL_MIN_MAP_WIDTH = 560
#: Height of the details strip when the panel is stacked below a narrow map.
COMPACT_PANEL_HEIGHT = 150


def plan_layout(view_size, frame_size, panel_min_height=60):
    """Plan the map area and the details panel for one window size.

    view_size: (width, height) available below the always-visible top
    controls. frame_size: the rendered map's source size. Returns the
    chosen mode, the map area, the fitted display size and the panel
    size. The map is never clipped: the display is fitted into its
    area, and the panel only takes the side when the map keeps
    SIDE_PANEL_MIN_MAP_WIDTH.
    """
    width, height = int(view_size[0]), int(view_size[1])
    if width <= 0 or height <= 0:
        raise ValueError('view size must be positive')
    if width >= SIDE_PANEL_MIN_MAP_WIDTH + SIDE_PANEL_WIDTH:
        mode = 'side'
        panel = (SIDE_PANEL_WIDTH, height)
        map_area = (width - SIDE_PANEL_WIDTH, height)
    else:
        mode = 'stacked'
        panel_height = min(COMPACT_PANEL_HEIGHT,
                           max(panel_min_height, height // 3))
        panel = (width, panel_height)
        map_area = (width, max(1, height - panel_height))
    return {'mode': mode, 'map_area': map_area, 'panel': panel,
            'display_size': fit_render_size(frame_size, map_area)}


def displayed_image_rect(widget_size, image_size, anchor='center'):
    """Rectangle (left, top, width, height) of the image inside a label.

    The label anchor decides the placement when the widget is larger
    than the image; a smaller widget clips it and the offsets go
    negative. Only 'center' (the Viewer labels' default) and 'nw' are
    needed; anything else is refused rather than guessed.
    """
    width, height = int(widget_size[0]), int(widget_size[1])
    image_width, image_height = int(image_size[0]), int(image_size[1])
    if image_width <= 0 or image_height <= 0:
        raise ValueError('image size must be positive')
    if anchor == 'center':
        return ((width - image_width) // 2, (height - image_height) // 2,
                image_width, image_height)
    if anchor == 'nw':
        return (0, 0, image_width, image_height)
    raise ValueError('unsupported label anchor %r' % (anchor,))


class MapView:
    """world -> widget -> world for one displayed map frame.

    The single transformation the map drawing, the markers and the
    clicks use: the camera shifts world to source, the render scale
    relates source to the label's pixel convention (unchanged from the
    original handler), the fit factor shrinks the source to the
    displayed image and the image rectangle places it inside the label.
    """

    def __init__(self, camera, scale, image_rect, fit_scale=(1.0, 1.0)):
        if scale < 1:
            raise ValueError('render scale must be positive')
        if fit_scale[0] <= 0 or fit_scale[1] <= 0:
            raise ValueError('fit factors must be positive')
        self.camera = (camera[0], camera[1])
        self.scale = scale
        self.image_rect = tuple(image_rect)
        self.fit_scale = (float(fit_scale[0]), float(fit_scale[1]))

    def world_to_widget(self, world):
        source_x = (world[0] - self.camera[0]) / self.scale
        source_y = (world[1] - self.camera[1]) / self.scale
        return (self.image_rect[0] + source_x * self.fit_scale[0],
                self.image_rect[1] + source_y * self.fit_scale[1])

    def widget_to_source(self, widget_x, widget_y):
        """Source-frame point, or None when the point is outside the image."""
        point = image_point_to_frame(self.image_rect, widget_x, widget_y)
        if point is None:
            return None
        return (point[0] / self.fit_scale[0], point[1] / self.fit_scale[1])

    def widget_to_world(self, widget_x, widget_y):
        """World point, or None when the widget point is outside the image."""
        source = self.widget_to_source(widget_x, widget_y)
        if source is None:
            return None
        return (source[0] * self.scale + self.camera[0],
                source[1] * self.scale + self.camera[1])
