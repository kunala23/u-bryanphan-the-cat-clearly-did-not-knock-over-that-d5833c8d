"""Wordless visual gag: an innocent cat beside a toppled coffee mug.

Drawn programmatically with PIL at 2x and downscaled to the gate's
1024x1024 PNG (<=1 MiB). Composition: cat left, evidence right -- the
overturned mug, a glossy spill, and coffee paw prints leading back
to the cat, whose wide eyes look pointedly away.
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw

S = 2  # supersample factor; final image is 1024x1024
W = 1024 * S


def xy(*pts):
    return [(x * S, y * S) for x, y in pts]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def blob(d, cx, cy, rx, ry, wobble, fill, seed=0):
    pts = []
    for i in range(48):
        a = 2 * math.pi * i / 48
        r = 1 + wobble * math.sin(3 * a + seed) + 0.5 * wobble * math.sin(7 * a + seed * 2)
        pts.append(((cx + rx * r * math.cos(a)) * S, (cy + ry * r * math.sin(a)) * S))
    d.polygon(pts, fill=fill)


def paw(d, cx, cy, size, angle, fill):
    """A coffee paw print: one pad plus four toes, rotated by angle."""
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        px, py = cx + dx * ca - dy * sa, cy + dx * sa + dy * ca
        d.ellipse(box(px - rx, py - ry, px + rx, py + ry), fill=fill)

    place(0, size * 0.35, size * 0.62, size * 0.5)
    for dx, dy in [(-0.75, -0.35), (-0.28, -0.62), (0.28, -0.62), (0.75, -0.35)]:
        place(dx * size, dy * size, size * 0.26, size * 0.34)


def draw_cat(d):
    fur, dark, cream, pink = (243, 156, 74), (196, 106, 44), (255, 232, 204), (240, 140, 150)
    outline = (120, 64, 32)
    # Tail curling around the front, tip striped.
    tail = [(250 + 220 * math.sin(t * 1.9), 815 + 105 * math.sin(t * 1.35)) for t in
            [i / 24 for i in range(25)]]
    d.line(xy(*tail), fill=fur, width=50 * S, joint="curve")
    d.line(xy(*tail[-6:]), fill=dark, width=50 * S, joint="curve")
    # Sitting body: haunches wide at the base, chest rising to the head.
    d.ellipse(box(215, 470, 545, 925), fill=fur, outline=outline, width=5 * S)
    d.ellipse(box(300, 560, 470, 900), fill=cream)
    # Haunch curves and back stripes.
    d.arc(box(215, 640, 400, 925), 300, 90, fill=dark, width=7 * S)
    d.arc(box(380, 640, 560, 925), 90, 240, fill=dark, width=7 * S)
    for i, yy in enumerate((540, 600, 660)):
        d.line(xy((232, yy), (300, yy + 18)), fill=dark, width=11 * S)
        d.line(xy((528, yy), (462, yy + 18)), fill=dark, width=11 * S)
    # Front legs straight down, paws side by side -- very well behaved.
    for x in (335, 425):
        d.rounded_rectangle(box(x - 34, 700, x + 34, 905), 30 * S, fill=fur, outline=outline, width=4 * S)
        d.ellipse(box(x - 46, 862, x + 46, 922), fill=cream, outline=outline, width=4 * S)
        for dx in (-18, 0, 18):
            d.line(xy((x + dx, 880), (x + dx, 908)), fill=dark, width=4 * S)
    # Coffee on the right paw: the smoking gun.
    blob(d, 452, 888, 30, 18, 0.25, (101, 58, 30), seed=3)
    # Ears.
    d.polygon(xy((262, 330), (238, 168), (392, 248)), fill=fur, outline=outline, width=5 * S)
    d.polygon(xy((500, 330), (524, 168), (370, 248)), fill=fur, outline=outline, width=5 * S)
    d.polygon(xy((278, 300), (266, 212), (350, 258)), fill=pink)
    d.polygon(xy((484, 300), (496, 212), (412, 258)), fill=pink)
    # Head.
    d.ellipse(box(228, 215, 534, 545), fill=fur, outline=outline, width=5 * S)
    d.ellipse(box(300, 400, 462, 540), fill=cream)
    for dx in (-46, 0, 46):  # forehead stripes
        d.line(xy((381 + dx, 232), (381 + dx, 292)), fill=dark, width=11 * S)
    # Huge innocent eyes, pupils slid away from the crime scene.
    for cx in (318, 444):
        d.ellipse(box(cx - 52, 330, cx + 52, 446), fill=(255, 255, 255), outline=outline, width=4 * S)
        d.ellipse(box(cx - 34, 344, cx + 10, 420), fill=(70, 140, 90))
        d.ellipse(box(cx - 24, 356, cx - 2, 408), fill=(25, 25, 25))
        d.ellipse(box(cx - 30, 350, cx - 12, 372), fill=(255, 255, 255))
    # Raised brows sell the act.
    d.arc(box(262, 300, 374, 370), 200, 320, fill=dark, width=7 * S)
    d.arc(box(388, 300, 500, 370), 220, 340, fill=dark, width=7 * S)
    # Nose and a tiny flat "who, me?" mouth.
    d.polygon(xy((362, 452), (400, 452), (381, 476)), fill=pink, outline=outline, width=3 * S)
    d.line(xy((381, 476), (381, 492)), fill=outline, width=4 * S)
    d.arc(box(340, 472, 381, 512), 20, 110, fill=outline, width=4 * S)
    d.arc(box(381, 472, 422, 512), 70, 160, fill=outline, width=4 * S)
    for side in (-1, 1):  # whiskers
        for i, dy in enumerate((-16, 4, 24)):
            x0 = 381 + side * 70
            d.line(xy((x0, 462 + dy), (x0 + side * 150, 446 + dy * 2)), fill=(255, 250, 240), width=4 * S)


def draw_mug(img):
    """Overturned mug on its own layer, rotated so it lies on its side."""
    layer = Image.new("RGBA", (420 * S, 420 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    teal, dark = (38, 150, 160), (24, 102, 112)
    d.ellipse(box(262, 158, 402, 312), outline=dark, width=28 * S)  # handle, body covers its left half
    d.rounded_rectangle(box(90, 110, 300, 350), 26 * S, fill=teal, outline=dark, width=6 * S)
    d.ellipse(box(90, 82, 300, 150), fill=(70, 42, 24), outline=dark, width=6 * S)  # coffee surface
    d.ellipse(box(118, 96, 272, 136), fill=(101, 58, 30))
    d.rounded_rectangle(box(118, 190, 150, 320), 14 * S, fill=(140, 215, 220))  # highlight
    # A heart on the mug, now sideways like everything else.
    d.ellipse(box(168, 222, 206, 262), fill=(240, 110, 130))
    d.ellipse(box(202, 222, 240, 262), fill=(240, 110, 130))
    d.polygon(xy((170, 248), (238, 248), (204, 300)), fill=(240, 110, 130))
    mug = layer.rotate(102, resample=Image.BICUBIC, expand=True)
    img.paste(mug, (560 * S, 560 * S), mug)


def render():
    img = Image.new("RGB", (W, W), (250, 226, 190))
    d = ImageDraw.Draw(img)
    # Wall, window with morning light, floorboards.
    d.rectangle(box(0, 640, 1024, 1024), fill=(196, 138, 92))
    for x in range(0, 1025, 128):
        d.line(xy((x, 640), (x - 60, 1024)), fill=(172, 116, 74), width=4 * S)
    d.rounded_rectangle(box(660, 70, 960, 400), 18 * S, fill=(255, 248, 220), outline=(150, 100, 60), width=8 * S)
    d.rectangle(box(682, 92, 938, 378), fill=(186, 226, 240))
    d.ellipse(box(830, 120, 920, 210), fill=(255, 214, 90))
    d.line(xy((810, 92), (810, 378)), fill=(150, 100, 60), width=7 * S)
    d.line(xy((682, 235), (938, 235)), fill=(150, 100, 60), width=7 * S)
    # Rug under the scene.
    d.ellipse(box(90, 760, 950, 990), fill=(214, 96, 96))
    d.ellipse(box(140, 790, 900, 965), fill=(228, 128, 116))
    # Coffee spill spreading from where the mug will lie.
    blob(d, 760, 850, 210, 78, 0.22, (92, 52, 28), seed=1)
    blob(d, 700, 832, 130, 48, 0.3, (116, 68, 36), seed=5)
    blob(d, 720, 818, 60, 18, 0.2, (150, 96, 54), seed=2)
    for cx, cy, r in [(540, 900, 16), (585, 935, 11), (955, 790, 13), (905, 925, 18), (640, 790, 9)]:
        d.ellipse(box(cx - r, cy - r // 2, cx + r, cy + r // 2), fill=(101, 58, 30))
    # Paw prints trail from the spill straight to the suspect.
    paw(d, 600, 905, 30, -0.5, (92, 52, 28))
    paw(d, 535, 862, 27, -0.9, (101, 58, 30))
    draw_cat(d)
    draw_mug(img)
    return img.resize((1024, 1024), Image.LANCZOS)


def main() -> None:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.iterdir():
        if old.is_file():
            old.unlink()
    target = out_dir / "entry.png"
    render().save(target, "PNG", optimize=True)
    os.chmod(target, 0o644)
    assert target.stat().st_size <= 1_048_576, target.stat().st_size


if __name__ == "__main__":
    main()
