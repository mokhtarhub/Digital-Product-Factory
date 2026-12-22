"""Digital Product Factory (Creative Fabrica): builds one finished product from products/<slug>/spec.json.

    python make_product.py products/<slug>/spec.json

Product types: clipart, pattern (digital papers), wallart, printable (PDF pages), bundle.
Reads the art in products/<slug>/art/ and writes products/<slug>/out/:
    product/          the files the buyer gets (PNG / JPG / PDF)
    <name>.zip        the one ZIP you upload to Creative Fabrica
    images/           the preview images (2400 x 1600, 3:2)
    listing-cf.md     product name, category, price, description, tags
    report.json       counts + problems (status must be READY)
"""
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path
from PIL import Image

from dpf import clipart, printable, wallart, pattern, mockups, listing
from dpf.common import slug as mkslug, list_images

AI_NOTE = "The images were made with the help of an AI image tool, then selected, cleaned and finished by me."
SMALL = {"clipart": "PNG CLIPART", "printable": "PAGES", "bundle": "ITEMS",
         "wallart": "PRINT SIZES", "pattern": "PAPERS"}


def cf_description(spec, counts):
    """Creative Fabrica description in the layout top sellers use: intro, emoji headers, ✅ lines."""
    c = spec["cf"]
    if c.get("description"):
        return c["description"].strip()
    parts = [c.get("intro", spec["title"])]
    parts.append("🎁 WHAT'S INCLUDED\n" + "\n".join("✅ " + x for x in spec.get("included", [])))
    if c.get("uses"):
        parts.append("✨ PERFECT FOR\n" + "\n".join("✅ " + x for x in c["uses"]))
    if c.get("style"):
        parts.append("🎨 DESIGN STYLE\n" + c["style"])
    parts.append("📦 HOW TO USE\nSave the ZIP file to your computer, right click and choose \"Extract all\". "
                 "Works best on a computer or laptop.")
    parts.append("⚠️ IMPORTANT NOTE\nThis is a digital product. No physical item will be shipped. "
                 "No mockups or fonts are included.")
    parts.append("💡 PLEASE NOTE\nColors may vary slightly depending on your screen and printer settings.\n"
                 + spec.get("ai_note", AI_NOTE))
    parts.append("❤️ Thank you for visiting my shop!")
    return "\n\n".join(parts)


def fill_size(obj, px):
    """Writes the real PNG size wherever the spec says {px}."""
    if isinstance(obj, str):
        return obj.replace("{px}", f"{px} x {px} px")
    if isinstance(obj, list):
        return [fill_size(x, px) for x in obj]
    if isinstance(obj, dict):
        return {k: fill_size(v, px) for k, v in obj.items()}
    return obj


def size_claims(spec, px):
    """A size written by hand must match the real files, or buyers get less than promised."""
    if "pattern" in spec or "wallart" in spec:
        return []
    text = json.dumps(spec, ensure_ascii=False)
    return [f"the text says '{m.group(0)}' but the PNG files are {px} x {px} px (write {{px}} instead)"
            for m in re.finditer(r"\b(\d{3,5}) ?[x×] ?(\d{3,5}) ?px", text) if int(m.group(1)) != px]


def main(spec_path):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    pdir = spec_path.parent
    art = pdir / spec.get("art_dir", "art")
    out = pdir / "out"
    if out.exists():
        shutil.rmtree(out)
    prod = out / "product"
    kind = spec["type"]
    name = mkslug(spec.get("file_name", spec["title"]))
    brand = spec.get("brand", {})
    problems, deliver, showcase, counts, allowed = [], [], [], {}, set()

    # 1. build the product files
    if "clipart" in spec:
        pngs, pr, px = clipart.build(spec["clipart"], art, prod / "clipart")
        spec = fill_size(spec, px)
        allowed.update({px, 300})
        problems += size_claims(spec, px)
        problems += pr
        counts["clipart"] = len(pngs)
        deliver += pngs
        showcase += [Image.open(p) for p in pngs]
    if "printable" in spec:
        pdfs, c, pr = printable.build(spec["printable"], art, prod / "pdf", brand.get("shop", "our shop"),
                                      name, brand.get("accent", "#C8553D"))
        problems += pr
        counts.update(c)
        deliver += pdfs
        for s in spec["printable"]["sections"]:
            showcase += [Image.open(p) for p in list_images(art, s["glob"])[:6]]
    if "wallart" in spec:
        jpgs, pr = wallart.build(spec["wallart"], art, prod / "wall-art")
        problems += pr
        counts["prints"] = len(spec["wallart"].get("masters") or [1])
        deliver += jpgs
        showcase += [Image.open(art / m) for m in (spec["wallart"].get("masters") or [spec["wallart"]["master"]])]
    if "pattern" in spec:
        jpgs, previews, pr = pattern.build(spec["pattern"], art, prod / "papers")
        problems += pr
        counts["papers"] = len(jpgs)
        deliver += jpgs
        showcase += previews
    if spec.get("showcase"):
        showcase = [Image.open(p) for p in list_images(art, spec["showcase"])]
    total = sum(counts.values())
    allowed.update(counts.values())
    allowed.add(total)
    allowed.update(spec.get("counts_extra", []))
    counts["_total"], counts["_allowed"] = total, allowed

    # 2. one ZIP for Creative Fabrica
    out.mkdir(parents=True, exist_ok=True)
    zip_path = out / f"{name}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in deliver:
            zf.write(f, f.name)

    # 3. preview images
    hero = spec.get("hero", {})
    big = str(hero.get("big", total))
    if kind == "wallart" and "big" not in hero:
        big = str(len(spec["wallart"].get("ratios", wallart.RATIOS)))
    product = {
        "kind": kind, "items": showcase, "title": spec["title"], "sub": spec.get("sub", ""),
        "big": big, "small": hero.get("small", SMALL.get(kind, "ITEMS")),
        "included": spec.get("included") or [f"{v} {k}" for k, v in counts.items() if not k.startswith("_")],
        "steps": spec.get("steps"), "layout": spec.get("hero_layout"), "notes": spec.get("notes"),
        "closeup_note": spec.get("closeup_note", "High resolution, 300 DPI, sharp when printed"),
    }
    images = []
    if showcase:
        images = mockups.cf_set(product, mockups.Style(brand), out / "images")
    else:
        problems.append("nothing to show: no product files were built")

    # 4. SEO: listing text + checks
    cf = spec.get("cf", {})
    if cf.get("title"):
        cf = dict(cf, description=cf_description(spec, counts))
        problems += listing.check_cf(cf, counts)
        (out / "listing-cf.md").write_text(listing.cf_md(cf, [zip_path.name], ""), encoding="utf-8")
    else:
        problems.append("cf.title missing: add the Creative Fabrica listing to spec.json")
    img_text = " ".join([spec.get("title", ""), spec.get("sub", ""), spec.get("closeup_note", "")]
                        + list(spec.get("steps") or []) + list(spec.get("included") or [])
                        + list(spec.get("notes") or []))
    problems += [x.replace("CF:", "Images:") for x in listing._common(img_text, counts, "CF") if "says" in x]

    report = {"product": spec["title"], "type": kind,
              "counts": {k: v for k, v in counts.items() if not k.startswith("_") or k == "_total"},
              "zip": f"{zip_path.name} ({zip_path.stat().st_size / 1e6:.1f} MB)",
              "images": [p.name for p in images],
              "problems": problems, "status": "READY" if not problems else "FIX FIRST"}
    (out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if not problems else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
