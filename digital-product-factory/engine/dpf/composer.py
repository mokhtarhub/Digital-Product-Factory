"""Pattern composer: builds perfectly seamless tiles from transparent motifs (clip art),
so the seam can never show. Layouts: toss (random scatter, wraps around the edges),
grid, halfdrop, stripes. Many papers from one motif set = a whole pack."""
import math
import random
from PIL import Image, ImageDraw

from .common import hexrgb


def _paste_wrap(tile, im, x, y):
    S = tile.width
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            xx, yy = int(x + dx), int(y + dy)
            if xx + im.width < 0 or yy + im.height < 0 or xx > S or yy > S:
                continue
            tile.paste(im, (xx, yy), im)


def _bg(size, spec):
    kind = spec.get("bg_style", "plain")
    c1 = hexrgb(spec.get("bg", "#FFFFFF"))
    tile = Image.new("RGBA", (size, size), c1 + (255,))
    d = ImageDraw.Draw(tile)
    c2 = hexrgb(spec.get("bg2", "#FFFFFF"))
    if kind == "dots":
        n = spec.get("dots", 8)
        r = size / n * 0.09
        for i in range(n):
            for j in range(n):
                cx = (i + 0.5 * (j % 2)) * size / n
                cy = (j + 0.5) * size / n
                for dx in (-size, 0, size):
                    d.ellipse([cx + dx - r, cy - r, cx + dx + r, cy + r], fill=c2)
    elif kind == "gingham":
        n = spec.get("checks", 8)
        w = size / n
        over = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        od = ImageDraw.Draw(over)
        for i in range(n):
            if i % 2 == 0:
                od.rectangle([i * w, 0, (i + 1) * w, size], fill=c2 + (110,))
                od.rectangle([0, i * w, size, (i + 1) * w], fill=c2 + (110,))
        tile = Image.alpha_composite(tile, over)
    elif kind == "diagonal":
        n = spec.get("stripes", 8)
        w = size / n
        for i in range(-n, 2 * n):
            x0 = i * w
            d.polygon([(x0, 0), (x0 + w * 0.5, 0), (x0 + w * 0.5 - size, size), (x0 - size, size)], fill=c2)
    elif kind == "chevron":
        n, m = spec.get("cols", 6), spec.get("rows", 8)
        pw, ph = size / n, size / m
        t = ph * 0.35
        for j in range(-1, m + 1):
            y = j * ph
            pts = []
            for i in range(n + 1):
                pts.append((i * pw, y + (0 if i % 2 == 0 else ph * 0.5)))
            top = pts + [(x, yy + t) for x, yy in reversed(pts)]
            d.polygon(top, fill=c2)
    elif kind == "checker":
        n = spec.get("checks", 8)
        w = size / n
        for i in range(n):
            for j in range(n):
                if (i + j) % 2 == 0:
                    d.rectangle([i * w, j * w, (i + 1) * w, (j + 1) * w], fill=c2)
    elif kind == "diamonds":
        n = spec.get("checks", 6)
        w = size / n
        for i in range(n + 1):
            for j in range(n + 1):
                if (i + j) % 2 == 0:
                    cx, cy = i * w, j * w
                    d.polygon([(cx, cy - w / 2), (cx + w / 2, cy), (cx, cy + w / 2), (cx - w / 2, cy)], fill=c2)
        c3 = spec.get("bg3")
        if c3:
            c3 = hexrgb(c3)
            for i in range(n + 1):
                d.line([(i * w - size, -0), (i * w, size)], fill=c3, width=max(2, int(size / 600)))
                d.line([(i * w, 0), (i * w - size, size)], fill=c3, width=max(2, int(size / 600)))
                d.line([(i * w + size, 0), (i * w, size)], fill=c3, width=max(2, int(size / 600)))
                d.line([(i * w, 0), (i * w + size, size)], fill=c3, width=max(2, int(size / 600)))
    elif kind == "plaid":
        over = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        od = ImageDraw.Draw(over)
        n = spec.get("checks", 4)
        w = size / n
        c3 = hexrgb(spec.get("bg3", "#FFFFFF"))
        for i in range(n):
            for (off, wd, col, a) in ((0, 0.34, c2, 120), (0.5, 0.08, c3, 160), (0.72, 0.04, c2, 160)):
                od.rectangle([i * w + off * w, 0, i * w + off * w + wd * w, size], fill=col + (a,))
                od.rectangle([0, i * w + off * w, size, i * w + off * w + wd * w], fill=col + (a,))
        tile = Image.alpha_composite(tile, over)
    elif kind == "vhearts":
        n = spec.get("cells", 8)
        w = size / n
        outline = spec.get("outline", False)
        for i in range(n):
            for j in range(n):
                cx = (i + 0.5 + 0.5 * (j % 2)) * w
                cy = (j + 0.5) * w
                r = w * spec.get("heart", 0.22)
                for dx in (-size, 0, size):
                    x = cx + dx
                    pts = []
                    for k in range(60):
                        t = 2 * math.pi * k / 60
                        hx = 16 * math.sin(t) ** 3
                        hy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
                        pts.append((x + hx * r / 16, cy + hy * r / 16))
                    if outline:
                        d.line(pts + [pts[0]], fill=c2, width=max(3, int(w * 0.035)))
                    else:
                        d.polygon(pts, fill=c2)
    elif kind == "stripes":
        n = spec.get("stripes", 8)
        w = size / n
        for i in range(n):
            if i % 2 == 0:
                d.rectangle([i * w, 0, i * w + w * 0.5, size], fill=c2)
    return tile


def compose(motifs, size, spec, seed=1):
    """motifs: list of RGBA images. spec: layout, density, scale, rotate, bg..."""
    rnd = random.Random(seed)
    tile = _bg(size, spec)
    layout = spec.get("layout", "toss")
    if layout == "none" or not motifs:
        return tile.convert("RGB")
    scale = spec.get("scale", 0.16)  # motif size as share of tile
    pool = [m for m in motifs]

    def prep(m, s):
        r = s * size / max(m.size)
        im = m.resize((max(1, int(m.width * r)), max(1, int(m.height * r))), Image.LANCZOS)
        rot = spec.get("rotate", 25)
        if rot:
            im = im.rotate(rnd.uniform(-rot, rot), expand=True, resample=Image.BICUBIC)
        return im

    if layout in ("grid", "halfdrop"):
        n = spec.get("cells", 4)
        step = size / n
        k = 0
        for j in range(n):
            for i in range(n):
                m = pool[k % len(pool)]
                k += 1
                im = prep(m, scale)
                off = step / 2 if (layout == "halfdrop" and i % 2) else 0
                cx, cy = (i + 0.5) * step, (j + 0.5) * step + off
                _paste_wrap(tile, im, cx - im.width / 2, cy - im.height / 2)
    else:  # toss: Poisson-ish scatter with wrap-around distance
        count = spec.get("count", 22)
        placed = []
        tries = 0
        min_d = size * scale * spec.get("spacing", 0.85)
        while len(placed) < count and tries < count * 400:
            tries += 1
            x, y = rnd.uniform(0, size), rnd.uniform(0, size)
            ok = True
            for (px, py, pr) in placed:
                dx = min(abs(x - px), size - abs(x - px))
                dy = min(abs(y - py), size - abs(y - py))
                if math.hypot(dx, dy) < (min_d + pr) / 2:
                    ok = False
                    break
            if not ok:
                continue
            s = scale * rnd.uniform(0.75, 1.15)
            if spec.get("fillers") and rnd.random() < spec.get("filler_share", 0.45):
                m = rnd.choice(spec["fillers"])
                s *= 0.55
            else:
                m = pool[len(placed) % len(pool)]
            im = prep(m, s)
            _paste_wrap(tile, im, x - im.width / 2, y - im.height / 2)
            placed.append((x, y, s * size))
    return tile.convert("RGB")
