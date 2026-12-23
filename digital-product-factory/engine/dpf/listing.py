"""Creative Fabrica listing text and the checks that get listings rejected or buried when missed."""
import re

TRADEMARKS = [
    "disney", "marvel", "pixar", "star wars", "pokemon", "pokémon", "nintendo", "mario", "zelda",
    "hello kitty", "sanrio", "kuromi", "barbie", "harry potter", "hogwarts", "taylor swift", "swiftie",
    "eras tour", "bluey", "paw patrol", "peppa", "cocomelon", "frozen", "elsa", "stitch", "mickey",
    "minnie", "grinch", "snoopy", "peanuts", "elf on the shelf", "lego", "minecraft", "roblox",
    "fortnite", "nfl", "nba", "super bowl", "olympic", "stanley cup", "stanley tumbler", "starbucks",
    "coca cola", "nike", "adidas", "crocs", "labubu", "squishmallow", "wednesday addams", "barbie",
    "sesame street", "dr seuss", "care bears", "my little pony", "hot wheels", "nascar", "chanel",
    "louis vuitton", "gucci", "cricut", "canva pro", "lisa frank", "studio ghibli", "totoro",
]
# the options in "Add AI Generated Graphic" on the designer dashboard (checked December 2026)
AI_CATEGORIES = ["AI Coloring Pages", "AI Graphics", "AI Illustrations", "AI Sketches",
                 "AI Transparent PNGs", "AI Patterns"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐✅]")


def check_cf(c, counts):
    p = []
    if not c.get("title"):
        p.append("Creative Fabrica title missing")
    if len(c.get("title", "")) > 40:
        p.append(f"Creative Fabrica product name is {len(c.get('title', ''))} characters (max 40)")
    if len(c.get("tags", [])) < 15:
        p.append("Creative Fabrica: add more tags (aim 20-40)")
    if len(c.get("tags", [])) > 50:
        p.append(f"Creative Fabrica: {len(c['tags'])} tags (max 50)")
    if len(c.get("description", "")) <= 250:
        p.append("Creative Fabrica: the description must be over 250 characters")
    if c.get("ai_used", True) and c.get("category", "").split(">")[-1].strip() not in AI_CATEGORIES:
        p.append("Creative Fabrica: AI-made products need one of these categories: " + ", ".join(AI_CATEGORIES))
    p += _common(c.get("title", "") + " " + " ".join(c.get("tags", [])) + " " + c.get("description", ""),
                 counts, "CF")
    return p


def _common(text, counts, where):
    p = []
    low = text.lower()
    for tm in TRADEMARKS:
        if re.search(r"\b" + re.escape(tm) + r"\b", low):
            p.append(f"{where}: trademark word '{tm}' — remove it")
    total = counts.get("_total")
    if total:
        for m in re.finditer(r"\b(\d{1,4})\s*(png|clip ?art|clipart|images|pages|designs|files|elements|"
                             r"illustrations|papers|digital papers|patterns|seamless patterns|seamless papers|sheets|cards)\b", low):
            n = int(m.group(1))
            if n not in counts.get("_allowed", {total}):
                p.append(f"{where}: says '{m.group(0)}' but the product has {total}")
    return p


def cf_md(c, files, ai_note):
    return (f"# Creative Fabrica listing\n\n**Product name** ({len(c['title'])}/40)\n\n{c['title']}\n\n"
            f"**Page:** Designer dashboard > Products > Add AI Generated Graphic\n\n**Category:** {c.get('category', '')}\n\n**Description**\n\n{c['description'].strip()}\n\n"
            + (f"{ai_note}\n\n" if ai_note else "") + f"**Tags ({len(c.get('tags', []))})**\n\n{', '.join(c.get('tags', []))}\n\n"
            f"**Price:** ${c.get('price', '')}\n\n**Upload:**\n" + "\n".join(f"- {f}" for f in files) + "\n")
