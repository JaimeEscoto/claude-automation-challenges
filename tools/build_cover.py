"""Render the repository cover image (1280x640, GitHub social preview size).

Usage (from the repository root, macOS fonts):
    python tools/build_cover.py          # writes assets/cover.png
"""
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "assets", "cover.png")

W, H, S = 1280, 640, 2  # logical size and supersampling factor
AVENIR = "/System/Library/Fonts/Avenir Next.ttc"
MENLO = "/System/Library/Fonts/Menlo.ttc"

BG_TOP = (14, 17, 38)
BG_BOTTOM = (27, 31, 75)
WHITE = (245, 246, 252)
MUTED = (168, 174, 205)
ACCENT = (139, 155, 255)
ACCENT_2 = (255, 158, 122)
CARD = (22, 26, 58)
CARD_LINE = (58, 64, 120)
GREEN = (120, 220, 160)


def font(path, size, index=0):
    return ImageFont.truetype(path, size * S, index=index)


F_TAG = font(AVENIR, 15, 2)        # Demi Bold
F_TITLE = font(AVENIR, 66, 8)      # Heavy
F_SUB = font(AVENIR, 23, 5)        # Medium
F_PILL = font(AVENIR, 17, 2)
F_MONO = font(MENLO, 16, 0)
F_MONO_B = font(MENLO, 16, 1)
F_CARD_HEAD = font(MENLO, 13, 0)


def s(v):
    return int(v * S)


def gradient_bg():
    img = Image.new("RGB", (s(W), s(H)))
    px = img.load()
    for y in range(s(H)):
        for x in range(0, s(W)):
            t = min(1.0, (y / s(H)) * 0.7 + (x / s(W)) * 0.3)
            px[x, y] = tuple(int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOTTOM))
    return img


def glow(img, center, radius, color, alpha):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = s(center[0]), s(center[1])
    r = s(radius)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(s(radius) * 0.6))
    return Image.alpha_composite(img.convert("RGBA"), layer)


def dot_grid(img):
    d = ImageDraw.Draw(img)
    for y in range(24, H, 32):
        for x in range(24, W, 32):
            d.ellipse((s(x) - 2, s(y) - 2, s(x) + 2, s(y) + 2), fill=(255, 255, 255, 14))


def text(d, xy, value, f, fill):
    d.text((s(xy[0]), s(xy[1])), value, font=f, fill=fill)


def text_w(d, value, f):
    return d.textlength(value, font=f) / S


def pill(d, x, y, label, num):
    pad, h = 14, 38
    w = text_w(d, label, F_PILL) + pad * 2 + 30
    d.rounded_rectangle((s(x), s(y), s(x + w), s(y + h)), radius=s(h / 2),
                        fill=(34, 39, 84), outline=CARD_LINE, width=s(1))
    cx, cy, r = x + pad + 10, y + h / 2, 11
    d.ellipse((s(cx - r), s(cy - r), s(cx + r), s(cy + r)), fill=ACCENT)
    nw = text_w(d, num, F_PILL)
    text(d, (cx - nw / 2, cy - 12), num, F_PILL, BG_TOP)
    text(d, (x + pad + 28, y + 7), label, F_PILL, WHITE)
    return x + w


def main():
    with open(os.path.join(HERE, "guides.json"), encoding="utf-8") as fh:
        slugs = [p["slug"] for p in json.load(fh)["projects"]]

    img = gradient_bg().convert("RGBA")
    img = glow(img, (1120, 80), 260, ACCENT, 70)
    img = glow(img, (120, 640), 220, ACCENT_2, 38)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dot_grid(overlay)
    img = Image.alpha_composite(img, overlay)
    d = ImageDraw.Draw(img)

    # Left column
    x0 = 72
    text(d, (x0, 92), f"{len(slugs)} HANDS-ON PROJECTS  ·  STEP-BY-STEP PDF GUIDES", F_TAG, ACCENT)
    text(d, (x0, 128), "Claude", F_TITLE, WHITE)
    text(d, (x0, 206), "Automation", F_TITLE, WHITE)
    text(d, (x0, 284), "Challenges", F_TITLE, ACCENT)
    text(d, (x0, 392), "Automate everyday and office tasks", F_SUB, MUTED)
    text(d, (x0, 424), "with Claude Code, one prompt at a time.", F_SUB, MUTED)

    x = x0
    for i, label in enumerate(["Understand", "Plan", "Execute"], 1):
        x = pill(d, x, 496, label, str(i))
        if i < 3:
            text(d, (x + 8, 504), "→", F_MONO_B, MUTED)
            x += 34

    # Right column: terminal-style card
    cx, cy, cw, ch = 760, 96, 448, 448
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        (s(cx + 6), s(cy + 14), s(cx + cw + 6), s(cy + ch + 14)), radius=s(18), fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, shadow.filter(ImageFilter.GaussianBlur(s(16))))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((s(cx), s(cy), s(cx + cw), s(cy + ch)), radius=s(18), fill=CARD,
                        outline=CARD_LINE, width=s(1.5))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        r, ox = 6, cx + 24 + i * 20
        d.ellipse((s(ox - r), s(cy + 24 - r), s(ox + r), s(cy + 24 + r)), fill=c)
    text(d, (cx + 96, cy + 15), "~/claude-automation-challenges", F_CARD_HEAD, MUTED)
    d.line((s(cx), s(cy + 48), s(cx + cw), s(cy + 48)), fill=CARD_LINE, width=s(1))

    y = cy + 66
    for i, slug in enumerate(slugs, 1):
        text(d, (cx + 26, y), "✓", F_MONO_B, GREEN)
        text(d, (cx + 52, y), f"{i:02d}", F_MONO, ACCENT)
        text(d, (cx + 92, y), slug, F_MONO, WHITE)
        y += 37

    img = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, optimize=True)
    print(OUT)


if __name__ == "__main__":
    main()
