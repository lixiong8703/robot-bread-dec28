import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image, ImageDraw

from palette import S, SIZE
from robot import draw_loaf, draw_robot
from scene import draw_kitchen


def render() -> Image.Image:
    canvas = Image.new("RGB", (SIZE * S, SIZE * S), (250, 222, 180))
    d = ImageDraw.Draw(canvas)
    draw_kitchen(d)
    draw_robot(d)
    draw_loaf(d)
    return canvas.resize((SIZE, SIZE), Image.LANCZOS)


def main() -> None:
    image = render()
    # Hard gates from the kit: exactly 1024x1024, at most 1 MiB.
    assert image.size == (1024, 1024), image.size
    assert image.mode == "RGB", image.mode
    # Cheap focal guards: crust-gold loaf centre, bright flour, dark screen.
    loaf = image.getpixel((500, 586))
    assert loaf[0] > 150 and loaf[0] > loaf[2] + 60, loaf
    assert sum(image.getpixel((512, 320))) < 240, "face screen stays dark"
    assert sum(image.getpixel((120, 852))) > 600, "flour on counter"
    out = Path("/output/entry.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, format="PNG", optimize=True)
    size = out.stat().st_size
    assert 10_000 < size <= 1_048_576, size
    with Image.open(out) as saved:
        saved.load()
        assert saved.format == "PNG" and saved.size == (1024, 1024)


if __name__ == "__main__":
    main()
