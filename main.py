"""One image: a friendly robot trying to bake bread.

Pure-standard-library renderer (canvas.py): the grading image has no
Pillow, so the scene is rasterised by hand at 2x, box-downsampled to
1024x1024 and written as a hand-encoded PNG.  No text in the image.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from canvas import Canvas
from palette import S, SIZE
from robot import draw_loaf, draw_robot
from scene import draw_kitchen


def render() -> Canvas:
    canvas = Canvas(SIZE * S, SIZE * S, (250, 222, 180))
    draw_kitchen(canvas)
    draw_robot(canvas)
    draw_loaf(canvas)
    return canvas.downsample(S)


def main() -> None:
    image = render()
    # Hard gates from the kit: exactly 1024x1024, at most 1 MiB.
    assert (image.width, image.height) == (1024, 1024)
    # Cheap focal guards: crust-gold loaf centre, bright flour, dark screen.
    loaf = image.pixel(500, 586)
    assert loaf[0] > 150 and loaf[0] > loaf[2] + 60, loaf
    assert sum(image.pixel(512, 320)) < 240, "face screen stays dark"
    assert sum(image.pixel(120, 852)) > 600, "flour on counter"
    data = image.png_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    # IHDR width/height sit at bytes 16..24, big-endian.
    assert int.from_bytes(data[16:20], "big") == 1024
    assert int.from_bytes(data[20:24], "big") == 1024
    assert 10_000 < len(data) <= 1_048_576, len(data)
    out = Path("/output/entry.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)


if __name__ == "__main__":
    main()
