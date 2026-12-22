"""Shared helpers: fonts, colours, text drawing, file names."""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "fonts"
DPI = 300


def slug(s, n=60):
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")[:n] or "product"


def hexrgb(h, default=(30, 30, 30)):
    if not h:
        return default
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def font(name, px):
    files = {"regular": "Poppins-Regular.ttf", "medium": "Poppins-Medium.ttf",
             "bold": "Poppins-Bold.ttf", "display": "ArchivoBlack-Regular.ttf"}
    return ImageFont.truetype(str(FONT_DIR / files.get(name, name)), int(px))


def fit_text(draw, text, name, max_w, start_px, min_px=18):
    """Largest font size (down from start_px) at which text fits max_w on one line."""
    px = start_px
    while px > min_px:
        f = font(name, px)
        if draw.textlength(text, font=f) <= max_w:
            return f
        px -= 2
    return font(name, min_px)


def wrap(draw, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def center_text(draw, cx, y, text, f, fill):
    w = draw.textlength(text, font=f)
    draw.text((cx - w / 2, y), text, font=f, fill=fill)


def list_images(folder, pattern="*"):
    folder = Path(folder)
    if not folder.exists():
        return []
    exts = {".png", ".jpg", ".jpeg", ".webp"}
    return sorted(p for p in folder.glob(pattern) if p.suffix.lower() in exts)


def open_rgb(p, bg=(255, 255, 255)):
    im = Image.open(p)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        base = Image.new("RGB", im.size, bg)
        base.paste(im, mask=im.split()[3])
        return base
    return im.convert("RGB")


def contain(im, w, h):
    """Scale im to fit inside w x h, keeping its shape."""
    r = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width * r)), max(1, int(im.height * r))), Image.LANCZOS)


def cover_crop(im, w, h):
    """Scale and centre-crop im to exactly w x h."""
    r = max(w / im.width, h / im.height)
    im = im.resize((max(w, int(im.width * r + 0.5)), max(h, int(im.height * r + 0.5))), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))
