"""Clip art: slice generated sheets, remove the plain background, trim, square, save 300 DPI PNG."""
import shutil
from collections import deque
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

from .common import list_images, DPI


def slice_sheet(sheet, rows, cols, out_dir, prefix="item", start=1, inset=0.02):
    """Cut a sheet of rows x cols separate drawings into single images."""
    im = Image.open(sheet).convert("RGBA")
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    cw, ch = im.width / cols, im.height / rows
    files, k = [], start
    for r in range(rows):
        for c in range(cols):
            dx, dy = cw * inset, ch * inset
            tile = im.crop((int(c * cw + dx), int(r * ch + dy), int((c + 1) * cw - dx), int((r + 1) * ch - dy)))
            f = out_dir / f"{prefix}_{k:02d}.png"
            tile.save(f)
            files.append(f)
            k += 1
    return files


def remove_background(im, tol=28, holes=False, hole_min=0.004):
    """Makes the background transparent by flood-filling from the borders.

    Only colour connected to the edge and close to the edge colour is removed, so white
    areas inside the drawing (eyes, highlights) stay. Works for plain white or plain
    coloured backgrounds. Already-transparent images are returned as they are.
    """
    im = im.convert("RGBA")
    a = im.split()[3]
    if a.getextrema()[0] < 250:  # already has transparency
        return im
    small = im if max(im.size) <= 1600 else im.resize(
        (int(im.width * 1600 / max(im.size)), int(im.height * 1600 / max(im.size))), Image.BILINEAR)
    w, h = small.size
    px = small.load()
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    bg = tuple(sorted(c[i] for c in corners)[1] for i in range(3))

    def near(c):
        return abs(c[0] - bg[0]) + abs(c[1] - bg[1]) + abs(c[2] - bg[2]) <= tol * 3

    try:  # fast path
        import numpy as np
        from scipy import ndimage
        arr = np.asarray(small.convert("RGB")).astype(np.int16)
        near_bg = np.abs(arr - np.array(bg, dtype=np.int16)).sum(axis=2) <= tol * 3
        lab, _ = ndimage.label(near_bg)
        edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
        edge = edge[edge > 0]
        bgmask = np.isin(lab, edge)
        if holes:  # big enclosed background-coloured areas (inside a wreath, between handles)
            sizes = np.bincount(lab.ravel())
            big = np.where(sizes > hole_min * lab.size)[0]
            big = big[big > 0]
            bgmask |= np.isin(lab, big)
        mask = Image.fromarray(np.where(bgmask, 0, 255).astype(np.uint8), "L")
        mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.3))
        mask = mask.point(lambda v: 0 if v < 40 else (255 if v > 215 else int((v - 40) * 255 / 175)))
        im.putalpha(mask.resize(im.size, Image.LANCZOS))
        return im
    except ImportError:
        pass
    mask = Image.new("L", (w, h), 255)
    mp = mask.load()
    q = deque()
    for x in range(w):
        q.append((x, 0)); q.append((x, h - 1))
    for y in range(h):
        q.append((0, y)); q.append((w - 1, y))
    seen = bytearray(w * h)
    while q:
        x, y = q.popleft()
        i = y * w + x
        if seen[i]:
            continue
        seen[i] = 1
        if not near(px[x, y]):
            continue
        mp[x, y] = 0
        if x > 0: q.append((x - 1, y))
        if x < w - 1: q.append((x + 1, y))
        if y > 0: q.append((x, y - 1))
        if y < h - 1: q.append((x, y + 1))
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    mask = mask.resize(im.size, Image.LANCZOS)
    im.putalpha(mask)
    return im


def drop_islands(im, keep_ratio=0.03):
    """Removes small separate bits (pieces of a neighbouring drawing caught by the slice)."""
    try:
        import numpy as np
        from scipy import ndimage
    except ImportError:
        return im
    a = np.asarray(im.split()[3])
    lab, n = ndimage.label(a > 20)
    if n <= 1:
        return im
    sizes = np.bincount(lab.ravel())[1:]
    keep = np.where(sizes >= keep_ratio * sizes.max())[0] + 1
    mask = np.isin(lab, keep)
    arr = np.asarray(im).copy()
    arr[..., 3] = np.where(mask, arr[..., 3], 0)
    return Image.fromarray(arr, "RGBA")


def defringe(im, bg=(255, 255, 255), erode=1):
    """Removes the light halo around a cut-out: shrinks the edge by `erode` px, then
    un-mixes the white background out of semi-transparent edge pixels."""
    try:
        import numpy as np
    except ImportError:
        return im
    if erode:
        a = im.split()[3].filter(ImageFilter.MinFilter(2 * erode + 1))
        im.putalpha(a)
    arr = np.asarray(im).astype(np.float32)
    a = arr[..., 3:4] / 255.0
    edge = (a > 0.02) & (a < 0.98)
    rgb = arr[..., :3]
    bgv = np.array(bg, dtype=np.float32)
    fixed = (rgb - (1 - a) * bgv) / np.maximum(a, 0.02)
    rgb = np.where(edge, np.clip(fixed, 0, 255), rgb)
    out = np.concatenate([rgb, arr[..., 3:4]], axis=2).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def trim(im):
    """Trim to the drawing itself."""
    im = drop_islands(im)
    box = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
    return im.crop(box) if box else im


def on_square(im, size, max_enlarge, pad_ratio=0.04):
    """Centre the drawing on a transparent square, never enlarging it more than `max_enlarge` times."""
    r = min(size * (1 - 2 * pad_ratio) / max(im.size), max_enlarge)
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(im, ((size - im.width) // 2, (size - im.height) // 2), im)
    return out


def build(cfg, art_dir, out_dir):
    """Returns (list of final PNG paths, problems, real size in px).

    Every PNG gets the same square size: `size` when the art is big enough, otherwise the
    largest size this art can fill without being enlarged more than `max_enlarge` times."""
    art_dir, out_dir = Path(art_dir), Path(out_dir)
    raw = out_dir / ".raw"
    files = []
    for s in cfg.get("sheets", []):
        files += slice_sheet(art_dir / s["file"], s["rows"], s["cols"], raw,
                             prefix=Path(s["file"]).stem, start=1)
    files += list_images(art_dir, cfg.get("glob", "item*"))
    skip = set(cfg.get("skip", []))
    files = [f for f in files if f.stem not in skip]
    want, lim = int(cfg.get("size", 3000)), float(cfg.get("max_enlarge", 3.0))
    final = out_dir / "PNG"
    final.mkdir(parents=True, exist_ok=True)
    names = cfg.get("names", [])
    cuts, done, problems = [], [], []
    for f in files:
        im = Image.open(f)
        if cfg.get("remove_bg", True):
            hm = cfg.get("hole_min", {}).get(f.stem, 0.004)
            tl = cfg.get("tolerance_items", {}).get(f.stem, cfg.get("tolerance", 28))
            im = remove_background(im, tl, holes=cfg.get("holes", False), hole_min=hm)
        im = im.convert("RGBA")
        if cfg.get("defringe", True):
            im = defringe(im, erode=cfg.get("erode", 1))
        cuts.append(trim(im))
    size = want
    if cuts:
        middle = sorted(max(c.size) for c in cuts)[len(cuts) // 2]
        size = min(want, int(middle * lim / 0.92) // 100 * 100)
        if size < 1000:
            problems.append(f"the drawings are too small ({middle} px): the PNG files would be only {size} px. "
                            "Upscale the sheet 2x-4x, or generate fewer drawings per sheet (2x2)")
            size = max(size, 300)
    for k, im in enumerate(cuts):
        name = names[k] if k < len(names) else f"{cfg.get('prefix', 'clipart')}-{k + 1:02d}"
        p = final / f"{name}.png"
        on_square(im, size, lim).save(p, dpi=(DPI, DPI))
        done.append(p)
    if not done:
        problems.append("no clip art found: put sheets in art/ and list them, or name single files item_*.png")
    shutil.rmtree(raw, ignore_errors=True)
    return done, problems, size
