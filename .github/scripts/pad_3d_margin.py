"""Crop a 3D board render to its visible content and re-pad it with an even margin.

kicad-cli frames the render on a point that is not exactly the board centre
and keeps the full frame width, so the board ends up off-centre vertically
and surrounded by a lot of empty space sideways. This trims the render to
every pixel above `FAINT` alpha — the board and the visible part of its
ground shadow — and pads it back with `MARGIN_MM` of transparent space on
every side, at the render's own scale (pixels per mm come from the board's
opaque height).

kicad-cli's frame already clips the top view's shadow, so the shadow band
can still touch the cropped top and bottom edges; that is the render's own
clipping, not this trim.

Usage: pad_3d_margin.py <board_height_mm> <png> [<png> ...]

The PNG is rewritten in place.
"""

import sys

from PIL import Image

MARGIN_MM = 2.0
# Opaque pixels used to measure the board and derive the scale.
OPAQUE = 250
# Alpha above this counts as content; lower values are the raytracer's
# tail of near-fully-transparent pixels and are cropped off.
FAINT = 8


def pad(path, board_mm):
    image = Image.open(path).convert("RGBA")
    width, height = image.size
    alpha = image.split()[3]
    board = alpha.point(lambda v: 255 if v > OPAQUE else 0).getbbox()
    box = alpha.point(lambda v: 255 if v > FAINT else 0).getbbox()
    if box is None or board is None:
        raise SystemExit("no visible content in " + path)
    if board[0] == 0 or board[1] == 0 or board[2] == width or board[3] == height:
        print(
            f"warning: board touches the frame edge in {path} "
            "(the render itself is clipped; reduce --zoom)",
            file=sys.stderr,
        )
    px_per_mm = (board[3] - board[1]) / board_mm
    margin = int(round(MARGIN_MM * px_per_mm))
    left, top, right, bottom = box
    content_w = right - left
    content_h = bottom - top
    out = Image.new("RGBA", (content_w + 2 * margin, content_h + 2 * margin), (0, 0, 0, 0))
    out.paste(image.crop(box), (margin, margin))
    out.save(path)
    print(
        f"{path}: content {content_w}x{content_h}px ({px_per_mm:.2f}px/mm), "
        f"margin {margin}px = {margin / px_per_mm:.2f}mm all round -> {out.size[0]}x{out.size[1]}"
    )


if __name__ == "__main__":
    board_height_mm = float(sys.argv[1])
    for png in sys.argv[2:]:
        pad(png, board_height_mm)
