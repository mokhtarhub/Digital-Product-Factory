"""Wall art: one master image -> every common print ratio at 300 DPI (the 5 files buyers expect)."""
from pathlib import Path
from PIL import Image

from .common import cover_crop, open_rgb, DPI

# ratio name -> (largest print in inches, file label)
RATIOS = {
    "2x3": ((24, 36), "2x3 ratio - prints 4x6, 8x12, 12x18, 16x24, 20x30, 24x36 in"),
    "3x4": ((18, 24), "3x4 ratio - prints 6x8, 9x12, 12x16, 15x20, 18x24 in"),
    "4x5": ((16, 20), "4x5 ratio - prints 4x5, 8x10, 16x20 in"),
    "11x14": ((11, 14), "11x14 in"),
    "ISO": ((23.4, 33.1), "ISO A-sizes - prints A5, A4, A3, A2, A1"),
}


def build(cfg, art_dir, out_dir):
    art_dir, out_dir = Path(art_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    masters = cfg.get("masters") or [cfg["master"]]
    files, problems = [], []
    max_px = int(cfg.get("max_px", 7200))  # keeps each print file a sensible size
    for k, m in enumerate(masters, 1):
        im = open_rgb(art_dir / m)
        portrait = im.height >= im.width
        for name in cfg.get("ratios", list(RATIOS)):
            (a, b), label = RATIOS[name]
            w_in, h_in = (a, b) if portrait else (b, a)
            w, h = int(w_in * DPI), int(h_in * DPI)
            s = min(1.0, max_px / max(w, h))
            w, h = int(w * s), int(h * s)
            out = cover_crop(im, w, h)
            up = max(w / im.width, h / im.height)
            if up > 4:
                problems.append(f"{m}: {name} enlarged {up:.1f}x; upscale the master (aim 4000+ px)")
            tag = f"-{k:02d}" if len(masters) > 1 else ""
            f = out_dir / f"{cfg.get('prefix', 'wall-art')}{tag}-{name}.jpg"
            out.save(f, quality=92, dpi=(DPI, DPI), optimize=False)
            files.append(f)
    return files, problems
