# Digital Product Factory 🏭

**One AI picture in → a finished digital product out: the files, the ZIP, 5 preview images, and the full SEO listing for Creative Fabrica.**

🇪🇬 **الشرح بالعربي:** [README_AR.md](README_AR.md)

| 1. Your AI sheet | 2. Clip art product | 3. Digital papers from the same sheet |
|---|---|---|
| ![AI sheet](examples/ai-sheet.jpg) | ![Clip art](examples/clipart.jpg) | ![Papers](examples/papers.jpg) |

- ✅ Cuts every drawing out of the sheet and saves it as a transparent PNG
- ✅ Turns the same drawings into seamless digital papers, so one picture gives you two products
- ✅ Also makes wall art in 5 print ratios, and printable or coloring pages as PDF
- ✅ Writes the product name, category, description, tags and price
- ✅ Checks itself: item count, real pixel size, name length, the AI category, famous brand names

## 1) What you need
- **An image tool** for the drawings. [Google Flow](https://flow.google.com) works great for this; ChatGPT, Gemini, Higgsfield and others work too. Free limits change, so check yours.
- **An AI agent to run the skill**, pick one:
  - **Claude app**: easiest; needs a paid plan.
  - **OpenCode**: free with free models, but you need Python on your computer.
- **A Creative Fabrica store.** You apply for it, see [step 7](#7-open-your-creative-fabrica-store).

## 2) Download
1. Click the green **`<> Code`** button → **Download ZIP**.
2. Right-click the file → **Extract All**.
3. Inside you'll find:
   - `digital-product-factory.zip` → upload this to the Claude app (**don't unzip it**)
   - `digital-product-factory/` → the same skill unzipped (for OpenCode)

## 3) Install
**Claude app:** left sidebar → **Plugins** → **Add** → **Upload plugin** → choose `digital-product-factory.zip` → **Upload**.
> If Claude can't create files: Settings → Capabilities → turn on **Code execution and file creation**.

**OpenCode (free):**
1. Install [Python](https://www.python.org/downloads/) and tick **Add Python to PATH**.
2. Install [OpenCode](https://opencode.ai) and pick a free model.
3. Copy the `digital-product-factory` folder to `C:\Users\<you>\.config\opencode\skills\` (Mac/Linux: `~/.config/opencode/skills/`).

## 4) Find an idea people already search for
Once you have a store, open your designer dashboard → **Analytics**:
- **Search Analytics**: what buyers search for the most, over 1 day, 7 days and 1 month.
- **Suggested Designs**: searches that found **nothing**. People want it and nobody made it.

Skip brands and characters (these lists are full of them), then **mix two words**, like `highland cow` + `valentine`. No store yet? Use the search box on the site and see what it suggests.

## 5) Make the drawings
Paste this in your image tool and change the words in brackets:

```
A clip art sheet of 9 separate [spring garden] illustrations arranged in a 3x3 grid,
[soft watercolor], [pastel green, pink and yellow], each drawing large, filling most of its
own cell, with a clear white gap between drawings, plain pure white background,
no text, no shadows, no frames, items not touching. Square image, highest resolution.
```

Look at it before you go on: nothing touching, no strange text, nothing that looks like a famous character.

> Want more items in the pack? Make more sheets with the same style words, and give them all to the tool.

## 6) Make the product
1. Open a new chat inside an empty folder, attach your picture, and write:
   > /digital-product-factory make a clip art pack and digital papers from this sheet
2. Answer the questions (theme, product type, style).
3. You get an `out` folder for each product:

| File | What it is |
|---|---|
| `<name>.zip` | the file you upload |
| `images/` | 5 preview images, main one first |
| `listing-cf.md` | name, category, description, tags, price: copy and paste |
| `report.json` | must say **READY** |

**"The drawings are too small"?** Upscale the sheet first ([Upscayl](https://upscayl.org) is free), or ask for a 2x2 sheet.

Prefer the command line?
```
cd digital-product-factory/engine
pip install -r requirements.txt
python make_product.py products/valentine-clipart/spec.json
```

## 7) Open your Creative Fabrica store
Creative Fabrica reviews store requests, so **make a few good products first**:
1. Put them on a portfolio (Behance and Instagram are accepted) and write your Creative Fabrica account email on that page, so they know it's yours.
2. Go to [Creative Fabrica](https://www.creativefabrica.com/ref/4475529/) (affiliate link*), make an account, and on your account page click **Open a store** and fill in the form.
3. If they reject it for quality or too few designs, you can apply again after 2 months. If it's only because they couldn't tell the portfolio is yours, fix it and apply again right away.

Official guide: [How can I open a store?](https://help.creativefabrica.com/hc/en-us/articles/360015099500-How-can-I-open-a-store)

## 8) Upload
Upload the ZIP and the 5 images in order, then paste the name, category, description, tags and price from `listing-cf.md`.
> ⚠️ AI-made products **must** go in the AI section: dashboard → **Products** → **Add AI Generated Graphic**, then pick the category the tool wrote for you.

**How you get paid:** 50% of the net price when someone buys the product on its own, plus a share of the subscribers' pool, by points, when subscribers use your products. No income is guaranteed.

## Rules that keep your store open
- Never use famous brands, characters or people (Disney, Hello Kitty, Barbie...), not in the art and not in the tags.
- Don't upload the examples in this repo. Make your own.
- Don't upload dozens of near-identical packs.

\* Affiliate link: if you buy something after using it, we may earn a commission, at no extra cost to you. You can also go to creativefabrica.com directly.

---
**License:** personal use. The products you make are yours to sell, but you can't sell or redistribute the tool itself. Details in [LICENSE](LICENSE).
Not affiliated with Creative Fabrica, Anthropic, OpenAI or Google.
