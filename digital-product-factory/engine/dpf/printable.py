"""Printables: page images -> print-ready PDFs (US Letter + A4), with optional cover,
contents and terms-of-use pages. Used for junk journals, coloring pages, flash cards,
worksheets, educational bundles, planners made as images, puppet stories, etc."""
from pathlib import Path
from PIL import Image
from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

from .common import FONT_DIR, list_images, hexrgb

_reg = False


def _fonts():
    global _reg
    if not _reg:
        pdfmetrics.registerFont(TTFont("P", str(FONT_DIR / "Poppins-Regular.ttf")))
        pdfmetrics.registerFont(TTFont("PB", str(FONT_DIR / "Poppins-Bold.ttf")))
        pdfmetrics.registerFont(TTFont("AB", str(FONT_DIR / "ArchivoBlack-Regular.ttf")))
        _reg = True


SIZES = {"letter": letter, "a4": A4}


def _wrap(c, text, fontname, size, max_w):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if c.stringWidth(t, fontname, size) <= max_w or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def _text_page(c, W, H, title, body, accent):
    m = 0.75 * 72
    c.setFillColorRGB(*[v / 255 for v in accent])
    c.rect(0, H - 1.1 * 72, W, 1.1 * 72, stroke=0, fill=1)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("AB", 24)
    c.drawCentredString(W / 2, H - 0.72 * 72, title)
    c.setFillColorRGB(0.12, 0.12, 0.12)
    y = H - 1.7 * 72
    for line in _wrap(c, body, "P", 12.5, W - 2 * m):
        if line.startswith("# "):
            y -= 6
            c.setFont("PB", 14)
            c.drawString(m, y, line[2:])
            y -= 22
            continue
        c.setFont("P", 12.5)
        c.drawString(m, y, line)
        y -= 19
    c.showPage()


def build_pdf(pages, out_pdf, size="letter", orient="portrait", fit="contain", margin_in=0.25,
              front=None, info_pages=(), accent=(40, 60, 90), info_at_end=False):
    """pages: list of image paths. fit: 'contain' keeps whole page inside margins,
    'cover' fills the sheet edge to edge (for art made exactly at the page ratio)."""
    _fonts()
    ps = SIZES[size]
    if orient == "landscape":
        ps = landscape(ps)
    W, H = ps
    c = canvas.Canvas(str(out_pdf), pagesize=ps)
    c.setTitle(Path(out_pdf).stem.replace("-", " "))
    if front:
        _place(c, front, W, H, "contain", 0)
        c.showPage()
    if not info_at_end:
        for t, body in info_pages:
            _text_page(c, W, H, t, body, accent)
    for p in pages:
        _place(c, p, W, H, fit, margin_in * 72)
        c.showPage()
    if info_at_end:
        for t, body in info_pages:
            _text_page(c, W, H, t, body, accent)
    c.save()
    return len(pages) + (1 if front else 0) + len(info_pages)


def _place(c, p, W, H, fit, m):
    im = Image.open(p)
    if im.mode not in ("RGB", "L"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[3])
        im = bg
    iw, ih = im.size
    if fit == "cover":
        r = max(W / iw, H / ih)
    else:
        r = min((W - 2 * m) / iw, (H - 2 * m) / ih)
    w, h = iw * r, ih * r
    c.drawImage(ImageReader(im), (W - w) / 2, (H - h) / 2, w, h)


def min_dpi(pages, size, orient, margin_in=0.25):
    """Lowest effective print DPI among pages (300 is the target, 150 the floor)."""
    W, H = SIZES[size]
    if orient == "landscape":
        W, H = H, W
    worst = 9999
    for p in pages:
        iw, ih = Image.open(p).size
        r = min((W / 72 - 2 * margin_in) / iw, (H / 72 - 2 * margin_in) / ih)
        worst = min(worst, 1 / r)
    return int(worst)


def build(cfg, art_dir, out_dir, shop, title, accent_hex):
    """cfg['sections'] = [{"name": "Coloring Pages", "glob": "color_*"} ...].
    Writes one Letter and one A4 PDF per section (or a single combined pair when
    cfg['combine'] is true). Returns (pdf paths, page counts per section, problems)."""
    art_dir, out_dir = Path(art_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    size_list = cfg.get("sizes", ["letter", "a4"])
    orient = cfg.get("orientation", "portrait")
    fit = cfg.get("fit", "contain")
    accent = hexrgb(accent_hex)
    terms = cfg.get("terms") or (
        f"# Thank you!\nThank you for choosing {shop}. Print as many copies as you like for "
        "your own home, family or classroom.\n"
        "# How to print\nOpen the PDF in a free PDF reader, choose 'Fit to page' or 'Actual size', "
        "and print on plain or cardstock paper. Use the Letter file in the US and Canada and "
        "the A4 file everywhere else.\n"
        "# Terms of use\nPersonal and classroom use only. Please do not resell, share or "
        "upload these files. This is a digital product: nothing physical will be shipped.")
    pdfs, counts, problems = [], {}, []
    sections = cfg.get("sections", [])
    groups = []
    for s in sections:
        pages = list_images(art_dir, s["glob"])
        counts[s["name"]] = len(pages)
        if not pages:
            problems.append(f"section '{s['name']}': no images match {s['glob']}")
        groups.append((s["name"], pages, s.get("fit", fit), s.get("orientation", orient), s))
    if cfg.get("combine"):
        allp = [p for _, ps, _, _, _ in groups for p in ps]
        groups = [(title, allp, fit, orient, cfg)]
    for name, pages, sfit, sorient, s in groups:
        if not pages:
            continue
        d = min_dpi(pages, "letter", sorient, s.get("margin_in", cfg.get("margin_in", 0.25)))
        if d < 150:
            problems.append(f"'{name}': images print at only {d} DPI; upscale to at least 2550 px wide")
        for sz in size_list:
            f = out_dir / f"{name.replace(' ', '-')}-{sz.upper() if sz == 'a4' else 'Letter'}.pdf"
            build_pdf(pages, f, sz, sorient, sfit, margin_in=s.get("margin_in", cfg.get("margin_in", 0.25)),
                      info_pages=[(cfg.get("readme_title", "Read me first"), s.get("terms", terms))], accent=accent,
                      info_at_end=s.get("readme_at_end", cfg.get("readme_at_end", False)))
            pdfs.append(f)
    return pdfs, counts, problems
