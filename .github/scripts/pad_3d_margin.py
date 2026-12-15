"""Give a 3D board render equal transparent margins above and below the board.

kicad-cli frames the render on a point that is not exactly the board centre,
so asking for a bit of slack with `--zoom` leaves unequal top and bottom
gaps. This trims the transparent rows and re-pads the image so the board is
vertically centred with `MARGIN_MM` of empty space on each side, at the
render's own scale (pixels per mm are derived from the board height).

Usage: pad_3d_margin.py <board_height_mm> <png> [<png> ...]

The PNG is rewritten in place.
"""

import sys

from PIL import Image

MARGIN_MM = 2.0


def content_rows(alpha):
    """Rows spanned by near-opaque render pixels, ignoring faint shadows."""
    bbox = alpha.point(lambda v: 255 if v > 250 else 0).getbbox()
    if bbox is None:
        return None
    return bbox[1], bbox[3]


def pad(path, board_mm):
    image = Image.open(path).convert("RGBA")
    width, image_height = image.size
    rows = content_rows(image.split()[3])
    if not rows:
        raise SystemExit("no opaque content in " + path)
    top, bottom = rows
    if top == 0 or bottom == image_height:
        print(
            f"warning: content touches the frame edge in {path} "
            "(the render itself is clipped; reduce --zoom)",
            file=sys.stderr,
        )
    content_h = bottom - top
    px_per_mm = content_h / board_mm
    margin = int(round(MARGIN_MM * px_per_mm))
    out = Image.new("RGBA", (width, content_h + 2 * margin), (0, 0, 0, 0))
    out.paste(image.crop((0, top, width, bottom)), (0, margin))
    out.save(path)
    print(
        f"{path}: board {content_h}px ({px_per_mm:.2f}px/mm), "
        f"margin {margin}px = {margin / px_per_mm:.2f}mm top and bottom"
    )


if __name__ == "__main__":
    board_height_mm = float(sys.argv[1])
    for png in sys.argv[2:]:
        pad(png, board_height_mm)
