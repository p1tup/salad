"""Generates the Salad logo files (PNG, ICO, SVG) used by the app.

Run:  python salad-brand/make_logo.py
"""
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "logo"

GREEN = (46, 160, 67)
DARK = (27, 110, 44)
LEAF = (255, 255, 255)

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3fbf5a"/><stop offset="1" stop-color="#1b6e2c"/>
  </linearGradient></defs>
  <rect x="16" y="16" width="480" height="480" rx="112" fill="url(#g)"/>
  <path d="M120 270 H392 A136 136 0 0 1 120 270 Z" fill="#fff"/>
  <path d="M256 250 C200 230 170 170 200 110 C250 130 280 190 256 250 Z" fill="#fff"/>
  <path d="M262 250 C290 200 350 180 400 200 C380 250 320 270 262 250 Z" fill="#dff5e3"/>
</svg>
"""


def draw(size: int) -> Image.Image:
    s = 4  # supersample for smooth edges
    n = size * s
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    grad = Image.new("RGBA", (n, n))
    gd = ImageDraw.Draw(grad)
    for y in range(n):
        t = y / n
        c = tuple(int(a + (b - a) * t) for a, b in zip((63, 191, 90), DARK))
        gd.line([(0, y), (n, y)], fill=c + (255,))
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [n * 0.03, n * 0.03, n * 0.97, n * 0.97], radius=n * 0.22, fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    k = n / 512
    # bowl
    d.chord([120 * k, 134 * k, 392 * k, 406 * k], 0, 180, fill=LEAF)
    d.rectangle([120 * k, 262 * k, 392 * k, 272 * k], fill=LEAF)
    # leaves
    d.ellipse([195 * k, 110 * k, 265 * k, 250 * k], fill=LEAF)
    d.ellipse([262 * k, 185 * k, 400 * k, 250 * k], fill=(223, 245, 227))
    return img.resize((size, size), Image.LANCZOS)


def main():
    OUT.mkdir(exist_ok=True)
    big = draw(1024)
    big.save(OUT / "salad-1024.png")
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    draw(256).save(OUT / "salad.ico", sizes=sizes)
    for px in (32, 64, 128, 256, 512):
        draw(px).save(OUT / f"salad-{px}.png")
    (OUT / "salad.svg").write_text(SVG, encoding="utf-8")
    print("logo written to", OUT)


if __name__ == "__main__":
    main()
