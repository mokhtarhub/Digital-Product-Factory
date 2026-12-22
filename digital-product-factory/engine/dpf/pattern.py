"""Seamless patterns / digital papers: checks the seam, exports 12x12 in at 300 DPI JPG
plus a tiled preview."""
from pathlib import Path
from PIL import Image, ImageChops, ImageStat

from .common import open_rgb, DPI


def seam_score(tile):
    """Average colour jump across the wrap-around edges (0 = perfect, >18 = visible seam)."""
    w, h = tile.size
    l, r = tile.crop((0, 0, 1, h)), tile.crop((w - 1, 0, w, h))
    t, b = tile.crop((0, 0, w, 1)), tile.crop((0, h - 1, w, h))
    d1 = ImageStat.Stat(ImageChops.difference(l, r)).mean
    d2 = ImageStat.Stat(ImageChops.difference(t, b)).mean
    return (sum(d1) + sum(d2)) / 6


def offset_preview(tile):
    """The tile shifted half way: any seam shows as a cross in the middle."""
    w, h = tile.size
    return ImageChops.offset(tile, w // 2, h // 2)


def compose_tiles(cfg, art_dir, work_dir):
    """cfg['compose'] = {"main": [sheet specs], "fillers": [sheet specs], "size": 3600,
    "papers": [{"layout": "toss", "bg": "#F7E1E3", ...}, ...]} -> tile files (always seamless)."""
    from .clipart import slice_sheet, remove_background, defringe
    from .composer import compose

    c = cfg["compose"]

    def motifs(sheets):
        out = []
        for s in sheets:
            for f in slice_sheet(art_dir / s["file"], s["rows"], s["cols"], work_dir / "motifs", prefix=Path(s["file"]).stem):
                hm = c.get("hole_min", {}).get(f.stem, 0.004)
                im = defringe(remove_background(Image.open(f), c.get("tolerance", 28), holes=c.get("holes", False), hole_min=hm))
                box = im.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox()
                if box:
                    out.append(im.crop(box))
        return out

    main, fillers = motifs(c.get("main", [])), motifs(c.get("fillers", []))
    size = c.get("size", 2400)
    names = []
    for k, paper in enumerate(c["papers"], 1):
        spec = dict(paper)
        pick = spec.pop("motifs", None)
        pool = [main[i] for i in pick] if pick else main
        if spec.get("use_fillers", True) and fillers:
            spec["fillers"] = fillers
        tile = compose(pool, size, spec, seed=k * 7)
        f = work_dir / f"tile_{k:02d}.png"
        tile.save(f)
        names.append(f)
    return names


def build(cfg, art_dir, out_dir):
    art_dir, out_dir = Path(art_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if cfg.get("compose"):
        work = out_dir.parent / ".compose"
        work.mkdir(parents=True, exist_ok=True)
        cfg = dict(cfg, tiles=[str(p.resolve()) for p in compose_tiles(cfg, art_dir, work)])
    files, previews, problems = [], [], []
    inches = cfg.get("inches", 12)
    px = int(inches * DPI)
    repeats = cfg.get("repeats", 2)  # tile repeats across the 12 in paper
    for k, t in enumerate(cfg["tiles"], 1):
        tile = open_rgb(Path(t) if Path(t).is_absolute() else art_dir / t)
        s = seam_score(tile)
        if s > 18 and not cfg.get("compose"):
            problems.append(f"{t}: seam score {s:.0f} (visible seam). Regenerate as 'seamless tileable' "
                            f"or fix the offset preview")
            offset_preview(tile).save(out_dir / f".seam-check-{k:02d}.jpg", quality=85)
        cell = px // repeats
        t2 = tile.resize((cell, cell), Image.LANCZOS)
        paper = Image.new("RGB", (cell * repeats, cell * repeats))
        for i in range(repeats):
            for j in range(repeats):
                paper.paste(t2, (i * cell, j * cell))
        f = out_dir / f"{cfg.get('prefix', 'pattern')}-{k:02d}.jpg"
        paper.save(f, quality=92, dpi=(DPI, DPI))
        files.append(f)
        previews.append(tile.resize((1400, 1400), Image.LANCZOS))
    return files, previews, problems
