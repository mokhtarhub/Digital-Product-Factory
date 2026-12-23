---
name: digital-product-factory
description: Digital product maker for Creative Fabrica. Use when the user asks to make a digital product (clip art, digital papers / seamless patterns, wall art, printable or coloring pages, bundles) from AI art, with preview images and Creative Fabrica SEO.
---

# Digital Product Factory (Creative Fabrica)

Turns AI art into a finished Creative Fabrica product in 4 steps:
**art → spec.json → engine → upload**. The engine makes the product files, one ZIP,
5 preview images (2400 x 1600) and the full listing text (name, category, description, tags).

## Start here (ask first)

If the user has no idea yet, help them pick one that people already search for. Two pages on the
Creative Fabrica designer dashboard, under Analytics, show it for free:
- **Search Analytics**: what buyers search most (last day, 7 days, month).
- **Suggested Designs**: searches that returned NO results, so there is demand and no supply.
Ask them to paste words from both. Drop brands, characters, teams, artists and font names, and
words that are not a drawing theme. Then cross two words (an animal or style + an occasion, like
"highland cow" + "valentine"): narrower means less competition. For holidays, start 6-10 weeks early.

Ask in one short round, with options where possible: what theme, which product type (see the
table), which style and colours, and whether they already have the art. If they have no art yet,
write the ready-to-paste prompt for them (Step 1), tell them any image tool works (Google
Flow is a good one; ChatGPT, Gemini and others work too), and wait for the image. If they attached the art, go on.

Work in the user's own folder: make `<slug>/art/` and `<slug>/spec.json` there and run the engine
from this skill's folder on that spec. The engine writes `<slug>/out/` next to the spec. Never
write products inside the skill folder.

When it is READY, show the main preview image, then give the product name, category, tags and
price, and where the ZIP and the 5 images are.

Talk to the user in their language. Product text is in English (most buyers are US/UK).

The engine is in `engine/` next to this file:
`engine/make_product.py`, the building blocks in `engine/dpf/`, one template per product type
in `engine/templates/`, and two finished examples in `engine/products/`.

## Product types

| type | what the buyer gets | art you need |
|---|---|---|
| `clipart` | transparent PNGs, 300 DPI | sheets of separate drawings on plain white (3x3, 4x4…) |
| `pattern` | seamless 12x12 in digital papers (JPG) | the same clip art sheets: the engine scatters the motifs into seamless papers |
| `wallart` | 5 print ratios (2x3, 3x4, 4x5, 11x14, A-sizes) | one big image per print (4000+ px) |
| `printable` | Letter + A4 PDFs (coloring pages, worksheets, planners) | one image per page (`page_01.png`…) |
| `bundle` | clipart + printable together | both |

One sheet can make two products: the clip art pack **and** the digital papers from the same motifs.

## Step 1 — Make the art

Prompt template for clip art sheets (any image tool):

```
A clip art sheet of 9 separate [THEME] illustrations arranged in a 3x3 grid,
[STYLE, e.g. soft watercolor], [PALETTE], each drawing large, filling most of its
own cell, with a clear white gap between drawings, plain pure white background,
no text, no shadows, no frames, items not touching. Square image, highest resolution.
```

Coloring pages: `black and white coloring page of [SUBJECT], thick clean outlines, no shading, no grey, white background, portrait`.
Wall art: `[SUBJECT], [STYLE] art print, no text, no frame, no border`.

Check every image: no extra fingers, no gibberish text, nothing touching, nothing that looks
like a known character or brand. Upscale small images (under ~3000 px).
Free image tools often give about 1000 to 1500 px: that is fine for papers and small clip art, but
upscale the sheet 2x to 4x first (Upscayl is free) or ask for 2x2 sheets when the engine says the
drawings are too small. Put the art in `<slug>/art/`.

For a bigger pack, make more sheets with the same style words and list them all under `sheets`.

**Count:** look at what the top Creative Fabrica products in the niche give, and give more
for the same price — that is the easiest way to stand out.

## Step 2 — spec.json

Copy the matching template from `engine/templates/` to `<slug>/spec.json` and fill it:
- `title`, `sub`, `brand` colours — used on the preview images.
- the product block (`clipart` / `pattern` / `wallart` / `printable`).
- `included`, `steps`, `notes` — the lines shown on the preview images.
- `cf` — the listing (see Step 4).

Clip art tips: `tolerance` 10–14 for white backgrounds; `holes: true` also removes closed
white gaps (between cherry stems, inside a wreath); for an item that really has white inside
(white petals, eyes) set `"hole_min": {"<sheet name>_<number>": 1}`; `skip` drops a bad item;
`names` gives the files clear names (same order as the sheet, left to right, top to bottom).
Every PNG gets the same size, computed from the art. Write `{px}` in the texts and the engine puts
the real size there: never type a pixel size by hand.

Papers tips: one entry in `papers` = one paper. `layout`: `toss` (scattered), `grid`, `halfdrop`;
`bg_style`: `dots`, `gingham`, `stripes`, `plaid`, `checker`…; `motifs`: which drawings (0 = first).
`hole_min` works for papers too.

## Step 3 — Run

```
cd engine
pip install -r requirements.txt          (first time only)
python make_product.py <path to>/<slug>/spec.json
```

Output in `<slug>/out/`:
- `<name>.zip` — the file you upload.
- `images/cf-1-main.jpg … cf-5-notes.jpg` — preview images (main with the count, close-up,
  what's included, how it works, good to know).
- `listing-cf.md` — everything to paste in the upload form.
- `report.json` — must say **READY**. Otherwise fix the problems it lists (it checks the name
  length, tags, the AI category, trademark words, and that every number on the images and in
  the text matches the real count and pixel size).

Look at the preview images and a few product files before uploading (clip art on a dark background).

## Step 4 — Creative Fabrica SEO (the `cf` block)

- **Product name: max 40 characters.** Count + main keyword + type:
  `40 Valentine Watercolor Clipart PNG`, `40 Valentine Digital Papers`.
- **Category:** AI-made products must go in the AI category:
  dashboard → Products → **Add AI Generated Graphic**, then `AI Transparent PNGs` (clip art),
  `AI Patterns` (papers), `AI Illustrations` (wall art), `AI Coloring Pages`, `AI Graphics`
  (mixed bundles) or `AI Sketches`. Never use the normal "Add Graphic" page for AI art.
- **Tags: 20–40**, short words and phrases buyers search: theme, holiday, objects in the pack,
  style, colours, uses (sublimation, scrapbook, junk journal, card making, stickers…).
- **Description:** written by the engine from `intro`, `included`, `uses` and `style`, in the
  layout top sellers use (emoji headers + ✅ lines, how to use, note that nothing is shipped,
  AI note). Make `intro` one clear sentence naming what is in the pack.
- **Price:** match the niche, usually $2–5; give more items, not a lower price.
- **Never** use brand or character names anywhere (Disney, Hello Kitty, Barbie, Taylor Swift…).

Upload on Creative Fabrica: the ZIP as the product file, the 5 images in order (main first),
then paste the name, category, description, tags and price from `listing-cf.md`.

## Be honest with the user

Creative Fabrica pays 50% of the net price on single sales, plus a share of the subscribers' pool
by points when subscribers use the product. No income is guaranteed; good niches and many good
products matter more than one upload. The art must be the user's own prompts and picks. They sign
in and press publish themselves.
