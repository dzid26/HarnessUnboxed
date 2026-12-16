"""Crop a 3D board render to the board and re-pad it with an even margin.

kicad-cli frames the render on a point that is not exactly the board centre
and keeps the full frame width, so the board ends up off-centre vertically
and surrounded by a lot of empty space sideways. This trims the render to
the board plus a hair (near-opaque pixels only) and pads it back with
`MARGIN_MM` of transparent space on every side, at the render's own scale
(pixels per mm come from the board height).

Usage: pad_3d_margin.py <board_height_mm> <png> [<png> ...]

The PNG is rewritten in place.
"""

import sys

from PIL import Image

MARGIN_MM = 2.0
# Render pixels up to this alpha are the raytracer's soft ground shadow,
# which drags a blurred copy of the board far outside it; keeping it would
# put the board off-centre again.
OPAQUE = 250


def pad(path, board_mm):
    image = Image.open(path).convert("RGBA")
    width, height = image.size
    alpha = image.split()[3]
    box = alpha.point(lambda v: 255 if v > OPAQUE else 0).getbbox()
    if box is None:
        raise SystemExit("no opaque content in " + path)
    left, top, right, bottom = box
    if left == 0 or top == 0 or right == width or bottom == height:
        print(
            f"warning: content touches the frame edge in {path} "
            "(the render itself is clipped; reduce --zoom)",
            file=sys.stderr,
        )
    content_w = right - left
    content_h = bottom - top
    px_per_mm = content_h / board_mm
    margin = int(round(MARGIN_MM * px_per_mm))
    out = Image.new("RGBA", (content_w + 2 * margin, content_h + 2 * margin), (0, 0, 0, 0))
    out.paste(image.crop(box), (margin, margin))
    out.save(path)
    print(
        f"{path}: board {content_w}x{content_h}px ({px_per_mm:.2f}px/mm), "
        f"margin {margin}px = {margin / px_per_mm:.2f}mm all round -> {out.size[0]}x{out.size[1]}"
    )


if __name__ == "__main__":
    board_height_mm = float(sys.argv[1])
    for png in sys.argv[2:]:
        pad(png, board_height_mm)
