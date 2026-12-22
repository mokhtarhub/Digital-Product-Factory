"""Listing images made only from the real product (what the buyer actually gets).

Creative Fabrica: 2400 x 1600 (3:2), up to 5 images: main with count, close-up,
what's included, how it works, notes (sizes / licence).
"""
from PIL import Image, ImageDraw, ImageFilter

from .common import font, fit_text, wrap, center_text, hexrgb, contain, cover_crop

CF = (2400, 1600)


class Style:
    def __init__(self, brand):
        self.bg = hexrgb(brand.get("bg", "#F6F1EA"))
        self.accent = hexrgb(brand.get("accent", "#C8553D"))
        self.ink = hexrgb(brand.get("text", "#2B2B2B"))
        self.soft = tuple(int(c * 0.9 + 255 * 0.1) for c in self.bg)
        self.shop = brand.get("shop", "")


def _shadow_paste(canvas, im, x, y, blur=None, off=None, alpha=90, angle=0):
    im = im.convert("RGBA")
    if angle:
        im = im.rotate(angle, expand=True, resample=Image.BICUBIC)
    blur = blur or max(6, im.width // 45)
    off = off if off is not None else blur // 2
    sh = Image.new("RGBA", (im.width + 4 * blur, im.height + 4 * blur), (0, 0, 0, 0))
    m = im.split()[3].point(lambda a: alpha if a > 10 else 0)
    sh.paste((0, 0, 0, 255), (2 * blur, 2 * blur), m)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.paste(sh, (int(x - 2 * blur + off), int(y - 2 * blur + off)), sh)
    canvas.paste(im, (int(x), int(y)), im)


def _badge(d, cx, cy, r, big, small, st):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=st.accent, outline=(255, 255, 255), width=max(4, r // 18))
    fb = fit_text(d, big, "display", r * 1.5, int(r * 0.78))
    bb = d.textbbox((0, 0), big, font=fb)
    center_text(d, cx, cy - (bb[3] - bb[1]) * 0.85, big, fb, (255, 255, 255))
    fs = fit_text(d, small, "bold", r * 1.45, int(r * 0.26))
    center_text(d, cx, cy + r * 0.22, small, fs, (255, 255, 255))


def _title_band(img, d, title, sub, st, h):
    W = img.width
    d.rectangle([0, 0, W, h], fill=st.accent)
    f = fit_text(d, title, "display", W * 0.9, int(h * 0.42))
    center_text(d, W / 2, h * 0.14, title, f, (255, 255, 255))
    if sub:
        fs = fit_text(d, sub, "medium", W * 0.85, int(h * 0.2))
        center_text(d, W / 2, h * 0.64, sub, fs, (255, 255, 255))


def _alpha(im):
    return im.mode in ("RGBA", "LA") and im.split()[-1].getextrema()[0] < 250


def _split(items):
    """(pages, clip art) from a mixed list."""
    return [i for i in items if not _alpha(i)], [i for i in items if _alpha(i)]


def _tile(item, kind, w, h):
    """Item image prepared for a cell: clip art on transparent, pages as paper sheets."""
    if kind == "clipart" or _alpha(item):
        return contain(item.convert("RGBA"), w, h)
    page = contain(item.convert("RGB"), w, h)
    framed = Image.new("RGBA", (page.width + 12, page.height + 12), (255, 255, 255, 255))
    framed.paste(page, (6, 6))
    return framed


def _grid(canvas, items, kind, box, cols=None, gap=40):
    x0, y0, x1, y1 = box
    n = len(items)
    if not n:
        return
    cols = cols or (1 if n == 1 else 2 if n <= 4 else 3 if n <= 9 else 4)
    rows = (n + cols - 1) // cols
    cw, ch = (x1 - x0 - gap * (cols - 1)) / cols, (y1 - y0 - gap * (rows - 1)) / rows
    for k, it in enumerate(items):
        r, c = divmod(k, cols)
        t = _tile(it, kind, int(cw), int(ch))
        x = x0 + c * (cw + gap) + (cw - t.width) / 2
        y = y0 + r * (ch + gap) + (ch - t.height) / 2
        _shadow_paste(canvas, t, x, y, alpha=70 if kind == "clipart" else 110)


def _fan(canvas, pages, box):
    """Printable pages fanned out like a stack of real sheets."""
    x0, y0, x1, y1 = box
    pages = pages[:5]
    n = len(pages)
    ph = (y1 - y0) * 0.92
    angles = [-9, -4.5, 0, 4.5, 9][:n] if n > 1 else [0]
    span = (x1 - x0) * 0.55
    for k, (p, a) in enumerate(zip(pages, angles)):
        t = _tile(p, "page", int(ph * 0.77), int(ph))
        cx = x0 + (x1 - x0) / 2 + (k - (n - 1) / 2) * span / max(1, n - 1) if n > 1 else (x0 + x1) / 2
        _shadow_paste(canvas, t, cx - t.width / 2, y0 + (y1 - y0 - t.height) / 2, angle=a, alpha=120)


def _frame_mock(art, W, H, st):
    """Art in a simple black frame with white mat on a soft wall."""
    img = Image.new("RGB", (W, H), st.soft)
    d = ImageDraw.Draw(img)
    d.rectangle([0, int(H * 0.86), W, H], fill=tuple(int(c * 0.82) for c in st.soft))
    fh = int(H * 0.62)
    a = contain(art.convert("RGB"), int(fh * 0.8), int(fh * 0.8))
    mat = int(a.width * 0.09)
    fw = int(a.width * 0.035) + 4
    inner = Image.new("RGB", (a.width + 2 * mat, a.height + 2 * mat), (250, 250, 248))
    inner.paste(a, (mat, mat))
    frame = Image.new("RGB", (inner.width + 2 * fw, inner.height + 2 * fw), (28, 28, 28))
    frame.paste(inner, (fw, fw))
    _shadow_paste(img, frame, (W - frame.width) / 2, H * 0.17, alpha=120)
    return img


def image_set(product, st, out_dir, size=None, prefix="cf"):
    size = size or CF
    """product: dict(kind, items(list of PIL), title, sub, big, small, included(list),
    steps(list), notes(list), hero_items, frame_art)."""
    W, H = size
    files = []
    kind = product["kind"]
    items = product["items"]

    # 1 hero
    img = Image.new("RGB", (W, H), st.bg)
    d = ImageDraw.Draw(img)
    band = int(H * 0.2)
    _title_band(img, d, product["title"], product.get("sub", ""), st, band)
    area = (int(W * 0.05), band + int(H * 0.05), int(W * 0.95), int(H * 0.95))
    if kind == "pattern":
        # dense mosaic of every paper (shows the count), title band across the middle
        n = len(items)
        cols = 8 if n >= 32 else 6 if n >= 18 else 4
        rows = -(-n // cols)
        cw, ch = W / cols, H / rows
        order = items[::2] + items[1::2]
        for k in range(cols * rows):
            it = order[k % n]
            r, c = divmod(k, cols)
            img.paste(cover_crop(it.convert("RGB"), int(cw) + 1, int(ch) + 1), (int(c * cw), int(r * ch)))
        bh = int(H * 0.26)
        y0 = (H - bh) // 2
        d.rectangle([0, y0, W, y0 + bh], fill=st.accent)
        d.rectangle([0, y0 + 10, W, y0 + bh - 10], outline=(255, 255, 255), width=4)
        f = fit_text(d, product["title"], "display", W * 0.9, int(bh * 0.42))
        center_text(d, W / 2, y0 + bh * 0.12, product["title"], f, (255, 255, 255))
        sub = f"{product['big']} {product['small'].lower()}  |  " + product.get("sub_short", "12x12 in  |  300 DPI  |  JPG")
        fs = fit_text(d, sub, "medium", W * 0.85, int(bh * 0.17))
        center_text(d, W / 2, y0 + bh * 0.66, sub, fs, (255, 255, 255))
        files.append(_save(img, out_dir, f"{prefix}-1-main.jpg"))
        img = None
    elif kind == "wallart":
        img = _frame_mock(items[0], W, H, st)
        d = ImageDraw.Draw(img)
        _title_band(img, d, product["title"], product.get("sub", ""), st, int(H * 0.12))
    elif product.get("layout") == "grid":
        _grid(img, product.get("hero_items", items)[:6], "page", (area[0], area[1], int(W * 0.8), area[3]), cols=2)
    elif kind == "printable":
        _fan(img, items, area)
    elif kind == "bundle":
        pages, arts = _split(items)
        if pages and arts:
            _fan(img, pages, (area[0], area[1], int(W * 0.58), area[3]))
            _grid(img, arts[:4], "clipart", (int(W * 0.58), area[1], area[2] - int(W * 0.08), area[3] - int(H * 0.12)),
                  cols=2, gap=20)
        else:
            _fan(img, pages or arts, area)
    else:
        if kind == "clipart":
            hi = product.get("hero_items", items)[:35]
            import math as _m
            cols = max(3, _m.ceil(_m.sqrt(len(hi) * (area[2] - area[0]) / (area[3] - area[1]))))
            _grid(img, hi, "clipart", (area[0], area[1], int(W * 0.8) if len(hi) > 12 else area[2], area[3]),
                  cols=cols, gap=int(W * 0.012))
        else:
            _grid(img, product.get("hero_items", items)[:9], "page", area)
    if img is not None:
        r = int(H * 0.13)
        _badge(d, W - r - int(W * 0.03), H - r - int(H * 0.04), r, product["big"], product["small"], st)
        files.append(_save(img, out_dir, f"{prefix}-1-main.jpg"))

    # 2 close-up
    img = Image.new("RGB", (W, H), (255, 255, 255) if kind == "clipart" else st.soft)
    d = ImageDraw.Draw(img)
    sel = items[:4] if len(items) >= 4 else items
    _grid(img, sel, "clipart" if kind in ("clipart", "pattern") else "page",
          (int(W * 0.05), int(H * 0.06), int(W * 0.95), int(H * 0.88)), cols=2 if len(sel) > 1 else 1)
    f = font("bold", H * 0.04)
    center_text(d, W / 2, H * 0.9, product.get("closeup_note", "High resolution, sharp for print"), f, st.ink)
    files.append(_save(img, out_dir, f"{prefix}-2-closeup.jpg"))

    # 3 what's included
    img = Image.new("RGB", (W, H), st.bg)
    d = ImageDraw.Draw(img)
    _title_band(img, d, "What's included", "", st, int(H * 0.14))
    y = H * 0.21
    fl = font("medium", H * 0.042)
    for line in product["included"][:8]:
        d.ellipse([W * 0.08, y + H * 0.008, W * 0.08 + H * 0.04, y + H * 0.048], fill=st.accent)
        x0, y0, s = W * 0.08, y + H * 0.008, H * 0.04
        d.line([(x0 + s * 0.25, y0 + s * 0.52), (x0 + s * 0.43, y0 + s * 0.7), (x0 + s * 0.76, y0 + s * 0.32)],
               fill=(255, 255, 255), width=max(3, int(s * 0.12)))
        for j, ln in enumerate(wrap(d, line, fl, W * 0.6 - (W * 0.08 + H * 0.065))):
            d.text((W * 0.08 + H * 0.065, y), ln, font=fl, fill=st.ink)
            y += H * 0.055 if j == 0 else H * 0.05
        y += H * 0.03
    if items:
        side = items[:3]
        _grid(img, side, "clipart" if kind in ("clipart", "pattern") else "page",
              (int(W * 0.62), int(H * 0.2), int(W * 0.95), int(H * 0.92)), cols=1, gap=20)
    files.append(_save(img, out_dir, f"{prefix}-3-included.jpg"))

    # 4 how it works
    img = Image.new("RGB", (W, H), st.soft)
    d = ImageDraw.Draw(img)
    _title_band(img, d, "How it works", "Instant digital download", st, int(H * 0.18))
    steps = product.get("steps") or ["Buy", "Download the ZIP", "Print or use right away"]
    n = len(steps)
    for k, s in enumerate(steps):
        cx = W * (k + 0.5) / n
        rr = H * 0.1
        d.ellipse([cx - rr, H * 0.42 - rr, cx + rr, H * 0.42 + rr], fill=st.accent)
        center_text(d, cx, H * 0.42 - H * 0.065, str(k + 1), font("display", H * 0.1), (255, 255, 255))
        fs = font("bold", H * 0.042)
        for j, ln in enumerate(wrap(d, s, fs, W / n * 0.8)):
            center_text(d, cx, H * 0.58 + j * H * 0.055, ln, fs, st.ink)
    note = "This is a digital product. Nothing physical will be shipped."
    center_text(d, W / 2, H * 0.86, note, fit_text(d, note, "medium", W * 0.9, int(H * 0.04)), st.ink)
    files.append(_save(img, out_dir, f"{prefix}-4-how.jpg"))

    # 5 sizes / licence notes
    if product.get("notes"):
        img = Image.new("RGB", (W, H), st.bg)
        d = ImageDraw.Draw(img)
        _title_band(img, d, product.get("notes_title", "Good to know"), "", st, int(H * 0.14))
        y = H * 0.22
        fl = font("medium", H * 0.04)
        for line in product["notes"][:9]:
            for ln in wrap(d, "•  " + line, fl, W * 0.86):
                d.text((W * 0.07, y), ln, font=fl, fill=st.ink)
                y += H * 0.06
            y += H * 0.015
        files.append(_save(img, out_dir, f"{prefix}-5-notes.jpg"))
    return files


def cf_set(product, st, out_dir):
    """Creative Fabrica preview images (3:2): main, close-up, included, how it works, notes."""
    return image_set(product, st, out_dir)


def _save(img, out_dir, name):
    out_dir.mkdir(parents=True, exist_ok=True)
    p = out_dir / name
    img.convert("RGB").save(p, quality=90)
    return p
