#!/usr/bin/env python3
"""Build the Digitals Souls affiliate site from the product folders.
Usage: python3 build.py <project_files_dir> <out_dir>
Edit SITE / PRODUCTS below, then re-run."""
import sys, os, re, json, html, shutil
from urllib.parse import quote_plus
from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]

SITE = {
    "name": "Digitals Souls",
    "tagline": "Amazon & SHEIN finds for home, style and gifting",
    "pinterest": "https://www.pinterest.com/digitalsoulsbyana/",
    # Amazon Associates tracking ID, e.g. "digitalsouls-20". Every Shop button uses it.
    "tag": "digitalsoulsb-20",
}

CATS = ["Fashion", "Home", "Kitchen & Dining", "Beauty", "Tech", "Gifts"]

# slug, folder, name, category, asin (None = Amazon search link), search words, gift?
PRODUCTS = [
    ("coolife-carry-on-suitcase", "coolife-carry-on-suitcase", "Coolife 20\" Carry-On Hardshell Suitcase, Caramel Ivory", "Fashion", "B0H3BH7XCY", "", True),
    ("black-quilted-weekender-bag", "black-quilted-weekender-bag", "Black Quilted Weekender Bag with Shoe Compartment", "Fashion", "B0CDB2RF4X", "", True),
    ("coolife-3-piece-luggage-set", "coolife-3-piece-luggage-set", "Coolife 3-Piece Hardshell Luggage Set, Onyx", "Fashion", "B0H33M7TBF", "", True),
    ("shein-black-top-skort-set", "shein-black-top-skort-set", "Avenne Black Square Neck Top & Denim Skort Set", "Fashion", None, "", False),
    ("shein-lace-shorts-pajama-set", "shein-lace-shorts-pajama-set", "Côtesoire Pink Lace Trim Shorts Pajama Set", "Fashion", None, "", True),
    ("shein-pink-pajama-set", "shein-pink-pajama-set", "DAZY Pink 2-in-1 Lace Top & Straight Leg Pajama Set", "Fashion", None, "", True),
    ("shein-lace-trim-tee", "shein-lace-trim-tee", "IslaSuriya Burgundy Lace Trim Short Sleeve Tee", "Fashion", None, "", True),
    ("shein-pink-halter-dress", "shein-pink-halter-dress", "Skyraze Dusty Pink Lace Halter Dress", "Fashion", None, "", True),
    ("dii-christmas-dish-towels", "dii-christmas-dish-towels", "DII Christmas Dish Towels, Set of 3", "Kitchen & Dining", "B07SR11TN6", "", True),
    ("cotton-craft-linen-napkins", "cotton-craft-linen-napkins", "COTTON CRAFT Pure Linen Napkins, Set of 12", "Kitchen & Dining", "B00HFSNB3S", "", True),
    ("antique-gold-clock", "antique-gold-clock", "Antique Gold Table Clock with Dome", "Home", "B0BDMC9X5G", "", True),
    ("portofino-cutting-board", "portofino-cutting-board", "PortoFino Acacia Wood Cutting Board", "Kitchen & Dining", "B07432BMY6", "", True),
    ("christmas-cookie-cutters", "christmas-cookie-cutters", "Christmas Cookie Cutter Set, 18 Pieces", "Kitchen & Dining", "B0CYHBXGJ5", "", True),
    ("stanley-quencher", "stanley-quencher-tumbler", "Stanley Quencher H2.0 40 oz Tumbler", "Kitchen & Dining", None, "Stanley Quencher H2.0 40 oz Chili Red", True),
    ("medicube-eye-patches", "medicube-eye-patches", "medicube PDRN Pink Collagen Eye Patches", "Beauty", None, "medicube PDRN Pink caffeine collagen eye patches", True),
    ("homehacks-laundry-hampers", "homehacks-laundry-hampers", "HomeHacks Large Laundry Hampers, 2-Pack", "Home", "B09KT67BL1", "", False),
    ("songmics-rattan-hamper", "songmics-rattan-laundry-hamper", "SONGMICS 3-Section Rattan Laundry Hamper", "Home", "B0BR5BBF8B", "", False),
    ("vintage-vase-set", "vintage-vase-set", "Vintage Ceramic Vase Set of 3", "Home", "B0FCFHBG26", "", True),
    ("olive-green-glass-jar", "olive-green-glass-jar", "Olive Green Diamond-Cut Glass Jar", "Home", "B0F53MWGBK", "", True),
    ("joeyan-candy-jar", "joeyan-candy-jars", "Joeyan Iridescent Glass Candy Jar", "Home", None, "Joeyan 6 oz iridescent embossed glass candy jar with lid", True),
    ("mccook-knife-set", "mccook-knife-set", "McCook 15-Piece Knife Set with Sharpener", "Kitchen & Dining", None, "McCook 15 piece knife block set built-in sharpener", True),
    ("libbey-vineyard-reserve", "libbey-vineyard-reserve-wine-glasses", "Libbey Vineyard Reserve Wine Glass Set", "Kitchen & Dining", None, "Libbey Vineyard Reserve 12-piece wine glass party set", True),
    ("libbey-classic-goblet", "libbey-classic-goblet", "Libbey Classic Goblet Glasses, Set of 12", "Kitchen & Dining", None, "Libbey Classic Goblet party stemmed glasses set of 12", False),
    ("tortoise-shell-glasses", "tortoise-shell-glasses", "Tortoise Shell Drinking Glasses, Set of 6", "Kitchen & Dining", None, "SIPBYSOP tortoise shell drinking glasses set of 6", True),
    ("turelar-immersion-blender", "turelar-immersion-blender", "Turelar 400W Immersion Blender", "Kitchen & Dining", None, "Turelar 400W immersion blender", False),
    ("prettygarden-wide-leg-pants", "prettygarden-wide-leg-pants", "PRETTYGARDEN Wide Leg Dress Pants", "Fashion", None, "PRETTYGARDEN wide leg dress pants women", False),
    ("michael-kors-fringe-jacket", "michael-kors-fringe-jacket", "Michael Kors Fringed Suede Jacket", "Fashion", None, "Michael Kors women's fringed suede jacket chocolate", False),
    ("aelfric-eden-sweater", "aelfric-eden-sweater", "Aelfric Eden Oversized Cable Knit Sweater", "Fashion", None, "Aelfric Eden oversized 90s cable knit sweater women", False),
    ("wiholl-vneck-sweater", "wiholl-vneck-sweater", "WIHOLL Lightweight V-Neck Sweater", "Fashion", None, "WIHOLL v neck lightweight knit sweater", False),
    ("dream-pairs-tall-boots", "dream-pairs-tall-boots", "DREAM PAIRS Stretchy Knee-High Boots", "Fashion", "B07TC52KFY", "", False),
    ("ugg-ultra-mini-platform", "ugg-ultra-mini-platform", "UGG Classic Ultra Mini Platform Boot", "Fashion", "B0BJFJJFVL", "", True),
    ("nike-court-vision", "nike-court-vision", "Nike Women's Court Vision Low Next Nature", "Fashion", "B0FN7SFYWB", "", True),
    ("nike-calm-slides", "nike-calm-slides", "Nike Men's Calm 2.0 Slides", "Fashion", "B0FMN85S4C", "", True),
    ("columbia-benton-springs", "columbia-benton-springs", "Columbia Women's Benton Springs Fleece", "Fashion", "B01948PAOE", "", False),
    ("christmas-plaid-dress", "pinterest-pins", "Yiulangde Plaid Christmas Babydoll Dress", "Fashion", "B0HQH3XZ6P", "", True),
    ("columbia-steens-mountain", "columbia-fleece", "Columbia Men's Steens Mountain Fleece", "Fashion", "B096SYWJ7S", "", True),
    ("kids-puffer-jacket", "kids-puffer-jacket", "Kids Hooded Puffer Jacket", "Fashion", "B07TNH788X", "", False),
    ("bedsure-faux-fur-throw", "bedsure-faux-fur-blanket", "Bedsure Faux Fur Sherpa Throw", "Home", None, "Bedsure faux fur sherpa throw blanket grey 50x60", True),
    ("cloud-sherpa-throw", "sherpa-throw-blanket", "Reversible Cloud Sherpa Throw Blanket", "Home", "B0HFPYPWRC", "", True),
    ("chloefu-rose-candle", "chloefu-rose-candle", "Chloefu Blackberry Rose & Oud Candle", "Home", None, "Chloefu LAN blackberry rose oud candle", True),
    ("jbl-quantum-headset", "jbl-quantum-headset", "JBL Quantum 100M2 Gaming Headset", "Tech", "B0DR3NH8JH", "", True),
    ("sony-noise-canceling-headphones", "sony-noise-canceling-headphones", "Sony Noise Canceling On-Ear Headphones", "Tech", "B00NG57H4S", "", True),
]

# Alexis's own affiliate short links (carry the digitalsoulsb-20 tag). Override the built URL.
LINKS = {
    "coolife-carry-on-suitcase": "https://link.amazon/B03gIVQa3",
    "black-quilted-weekender-bag": "https://link.amazon/A0aC8t0cx",
    "coolife-3-piece-luggage-set": "https://link.amazon/A0fAYyjef",
    "shein-black-top-skort-set": "https://onelink.shein.com/64/6b0mjja6fzm0?ismg_ol=6J3wvG32fr2_01_KOC-C",
    "shein-lace-shorts-pajama-set": "https://onelink.shein.com/64/6b0ll84uw1zi?ismg_ol=6m1IwCKF9Iw_01_KOC-C",
    "shein-pink-pajama-set": "https://onelink.shein.com/64/6b0lfixm7xnf?ismg_ol=H5GZaIQ4ape_01_KOC-C",
    "shein-lace-trim-tee": "https://onelink.shein.com/64/6b0kid7y15is?ismg_ol=4Nsmciv5y6S_01_KOC-C",
    "shein-pink-halter-dress": "https://onelink.shein.com/64/6b0ji8ykszsc?ismg_ol=7JeSAwZfozt_01_KOC-C",
    "dii-christmas-dish-towels": "https://link.amazon/B00jzCt2H",
    "cotton-craft-linen-napkins": "https://link.amazon/B04BVpnew",
    "antique-gold-clock": "https://link.amazon/B0eFkaLKS",
    "portofino-cutting-board": "https://link.amazon/B01jazBLk",
    "christmas-cookie-cutters": "https://link.amazon/B03htF05l",
    "stanley-quencher": "https://link.amazon/B0fPPGRHw",
    "libbey-vineyard-reserve": "https://link.amazon/B0axOKZwI",
    "mccook-knife-set": "https://link.amazon/B08aKFJZ3",
    "songmics-rattan-hamper": "https://link.amazon/B0eQZq91L",
    "homehacks-laundry-hampers": "https://link.amazon/B0ikP518q",
    "vintage-vase-set": "https://link.amazon/A04jR8muv",
    "joeyan-candy-jar": "https://link.amazon/B0dQMtoXy",
    "libbey-classic-goblet": "https://link.amazon/B0dj23XfO",
    "michael-kors-fringe-jacket": "https://link.amazon/B09HPYULT",
    "prettygarden-wide-leg-pants": "https://link.amazon/B07EiPLIK",
    "tortoise-shell-glasses": "https://link.amazon/B06LIzcNl",
    "medicube-eye-patches": "https://link.amazon/B05lyi2C2",
    "wiholl-vneck-sweater": "https://link.amazon/B0ggEWv1B",
    "bedsure-faux-fur-throw": "https://link.amazon/B0chjFCEN",
    "chloefu-rose-candle": "https://link.amazon/B08671Flk",
    "sony-noise-canceling-headphones": "https://link.amazon/B0hGBCLYo",
    "turelar-immersion-blender": "https://link.amazon/B0eGfnWxb",
    "dream-pairs-tall-boots": "https://link.amazon/B0eypI7ut",
    "aelfric-eden-sweater": "https://link.amazon/B0fjlDtI8",
    "kids-puffer-jacket": "https://link.amazon/B0gikRD9h",
    "ugg-ultra-mini-platform": "https://link.amazon/B0gzbXDO7",
    "columbia-benton-springs": "https://link.amazon/B09y2lB2i",
    "cloud-sherpa-throw": "https://link.amazon/B0ef3cakm",
    "nike-court-vision": "https://link.amazon/B06p3gDsE",
    "nike-calm-slides": "https://link.amazon/B0ddg2Sjs",
    "christmas-plaid-dress": "https://link.amazon/B05UVERHb",
}

# Products without a pin-copy file: hand-written copy.
MANUAL = {
    "shein-black-top-skort-set": dict(
        title="Black Top Denim Skirt Outfit",
        descs=["The easy black top + denim skirt outfit for fall, already matched for you. A slim fit long sleeve top with a French square neckline, paired with a high waist navy denim skort with a front slit and built-in shorts underneath.",
               "Wear it with sneakers for class or everyday, add knee high boots and a trench for fall, or tights and loafers for a casual work outfit."],
        tags="black top denim skirt outfit, denim skirt outfit fall, skort outfit autumn, square neck top outfit ideas, denim skirt outfit casual, fall outfit inspo, black top denim skirt and boots, casual outfit ideas"),
    "shein-lace-shorts-pajama-set": dict(
        title="Pink Lace Pajama Set Aesthetic",
        descs=["The soft pink pajama set that makes slow mornings feel a little romantic. A relaxed button front shirt with a classic notch collar and delicate lace on the sleeves, paired with easy shorts with a lace hem and a tiny bow at the waist.",
               "Light and comfy for lazy weekends, coffee in bed and warm nights. Coquette loungewear that looks put together, and a sweet gift for her."],
        tags="pajama set aesthetic, lace pajama set, pink pajama shorts, pajama set aesthetic shorts, cute lace pajama sets, pink pajama shorts aesthetic, lace pajama set shorts, pajama set aesthetic cute"),
    "shein-pink-pajama-set": dict(
        title="Pink Pajama Set Aesthetic",
        descs=["The soft pink pajama set that feels like a cozy night in. A slim fit long sleeve top with a lace-trimmed white layer peeking out at the neckline, a little bow and button placket, paired with relaxed straight leg pajama pants with a white drawstring waist.",
               "Stretchy, soft knit fabric made for lazy mornings, movie nights and slow Sundays. Add fluffy slippers for the full coquette loungewear look, or wrap it up as a sweet gift for her."],
        tags="pink pajama set aesthetic, pink pajama set outfit, cozy loungewear outfits, pink loungewear aesthetic, coquette pajamas aesthetic, pink pajamas cute, cozy loungewear winter, lace pajamas pink"),
    "shein-lace-trim-tee": dict(
        title="Burgundy Lace Top Outfit",
        descs=["The burgundy lace top that makes jeans and a coffee run look put together. A fitted ribbed tee with a deep V neckline edged in delicate lace, short sleeves and a cropped length that sits right at the waist of your jeans.",
               "Style it with light-wash denim, a brown shoulder bag and a heart pendant for an easy casual outfit, or tuck it into a black skirt for date night. Burgundy top outfit ideas that feel feminine but still effortless."],
        tags="burgundy top outfit, burgundy top with jeans, lace top outfit, lace top aesthetic, lace trim top outfit, burgundy top outfit casual, lace top styling, lace trimmed top outfit"),
    "shein-pink-halter-dress": dict(
        title="Dusty Pink Halter Dress Outfit",
        descs=["The dusty pink halter dress for garden parties, brunch dates and soft girl city days. Suede-look mini with a lace-trimmed V neckline, covered buttons down the front and a fitted waist that flares into an A-line skirt.",
               "Pair it with a black chain bag for the city or a straw tote for a picnic. Pink dress outfit ideas that feel romantic but still classy."],
        tags="pink halter dress outfit, garden party dress outfit, dusty pink dress outfit, pink dress outfit ideas, lace dress classy, pink mini dress aesthetic, pink halter dress mini, garden party dress aesthetic"),
    "christmas-plaid-dress": dict(
        title="The Christmas Dress Everyone Asks About",
        descs=["A plaid babydoll dress with puff sleeves and a sweet bow that makes holiday parties, family photos and Christmas dinner easy. Pair it with tights and loafers or ankle boots, then add a cozy coat for the walk over.",
               "One dress that works all season: dress it up for the office party or keep it simple with a cardigan for a December brunch."],
        tags="christmas dress, plaid christmas dress, holiday party outfit, babydoll dress, christmas outfit ideas, family photo outfit, winter dress"),
}

DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
AFF_NOTE = "Some links on this site are affiliate links (Amazon and SHEIN), so I may earn a small commission at no extra cost to you."

# Products sold on another store. slug -> store name. Everything else is "Amazon".
# A SHEIN product: add it to PRODUCTS (asin None), put its affiliate link in LINKS, and list it here.
STORE = {
    "shein-black-top-skort-set": "SHEIN",
    "shein-lace-shorts-pajama-set": "SHEIN",
    "shein-pink-pajama-set": "SHEIN",
    "shein-lace-trim-tee": "SHEIN",
    "shein-pink-halter-dress": "SHEIN",
}

# Products whose images/copy aren't in a pin folder: folder may be any folder of PNG/JPG images;
# give copy in MANUAL (title, descs, tags).
E = html.escape


def cs(c):
    return re.sub(r"[^a-z]+", "-", c.lower()).strip("-")


def amazon_url(asin, words):
    t = SITE["tag"]
    if asin:
        return f"https://www.amazon.com/dp/{asin}?tag={t}"
    return f"https://www.amazon.com/s?k={quote_plus(words)}&tag={t}"


def parse_copy(path):
    txt = open(path, encoding="utf-8").read()
    descs = re.findall(r"\*\*Description:\*\*\s*(.+?)(?=\n\s*\n|\n\*\*Tags)", txt, re.S)
    tags = re.findall(r"\*\*Tags:\*\*\s*(.+)", txt)
    titles = re.findall(r"\*\*Title:\*\*\s*(.+)", txt)

    def clean(d):
        d = d.replace(DISCLOSURE, "").strip()
        d = re.sub(r"\s*(Details (in|through)[^.]*\.|Tap (the link|through)[^.]*\.|Save[d]? (it|this|for)[^.]*\.|Saving[^.]*\.|It's linked[^.]*\.)", "", d)
        return re.sub(r"\s+", " ", d).strip()

    return [clean(d) for d in descs], titles, (tags[0] if tags else "")


def img(src, dst, w=900):
    im = Image.open(src).convert("RGB")
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=82, optimize=True, progressive=True)


def head(title, desc, depth, canon=""):
    r = "../" * depth
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="claude:search" content="An affiliate shop website of curated Amazon and SHEIN finds for fashion, home, kitchen, beauty and tech, linked from a Pinterest account. Visitors browse product cards by category, open a product page with its pins and click through to Amazon or SHEIN. Clean ivory and espresso editorial look with serif headings.">
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}style.css">
</head><body>
<p class="disc-top">{DISCLOSURE} Some links are affiliate links.</p>
<header class="top"><div class="wrap bar">
<a class="logo" href="{r}index.html">{E(SITE['name'])}</a>
<nav><a href="{r}index.html#all">Shop</a><a href="{r}index.html#gifts">Gift ideas</a><a href="{r}disclosure.html">Disclosure</a><a href="{SITE['pinterest']}" rel="noopener" target="_blank">Pinterest</a></nav>
</div></header>
"""


def foot(depth):
    r = "../" * depth
    return f"""<footer class="foot"><div class="wrap">
<p class="logo">{E(SITE['name'])}</p>
<p>{DISCLOSURE} {AFF_NOTE} Prices and availability are set by each store and can change. <a href="{r}disclosure.html">Read the full disclosure</a>.</p>
<p class="small">Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</p>
</div></footer>
<script src="{r}site.js"></script>
</body></html>"""


def card(p, depth):
    r = "../" * depth
    return f"""<a class="card" href="{r}p/{p['slug']}.html" data-cat="{cs(p['cat'])}" data-gift="{int(p['gift'])}">
<div class="ph"><img src="{r}img/{p['imgs'][0]}" alt="{E(p['name'])}" loading="lazy"></div>
<span class="cat">{E(p['cat'])}</span><span class="nm">{E(p['name'])}</span><span class="more">View the find</span></a>"""


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(f"{OUT}/img"); os.makedirs(f"{OUT}/p")
    here = os.path.dirname(os.path.abspath(__file__))
    for f in ("style.css", "site.js"):
        shutil.copy(f"{here}/{f}", OUT)

    items = []
    for slug, folder, name, cat, asin, words, gift in PRODUCTS:
        d = f"{SRC}/{folder}"
        if slug in MANUAL:
            m = MANUAL[slug]; descs, titles, tags = m["descs"], [m["title"]], m["tags"]
        else:
            descs, titles, tags = parse_copy(f"{d}/pin-titles-descriptions-tags.md")
        pngs = sorted(x for x in os.listdir(d) if x.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))
        order = {"salesy": 0, "editorial": 0, "informative": 1, "ugc": 2}
        pngs.sort(key=lambda x: next((v for k, v in order.items() if k in x), 0))
        if not pngs and os.path.exists(f"{here}/{slug}.png"):
            pngs = [None]
        imgs = []
        for i, pn in enumerate(pngs):
            out = f"{slug}-{i+1}.jpg"
            img(f"{d}/{pn}" if pn else f"{here}/{slug}.png", f"{OUT}/img/{out}")
            imgs.append(out)
        items.append(dict(slug=slug, name=name, cat=cat, gift=gift, imgs=imgs,
                          url=LINKS.get(slug) or amazon_url(asin, words), asin=asin, store=STORE.get(slug, "Amazon"), descs=descs,
                          title=titles[0] if titles else name,
                          tags=[t.strip() for t in tags.split(",") if t.strip()][:8]))

    # home
    chips = "".join(f'<button class="chip" data-f="{cs(c)}">{E(c)}</button>' for c in CATS)
    h = head(f"{SITE['name']} | {SITE['tagline']}", "Curated Amazon and SHEIN finds for home, style, kitchen and gifting, straight from our Pinterest boards.", 0)
    feat = items[:3]
    h += f"""<main>
<section class="hero"><div class="wrap hero-in">
<div class="hero-txt"><h1>Pretty finds,<br><em>picked with care.</em></h1>
<p>Every product you saw on our Pinterest lives here. Tap a find to see the details, then shop it on Amazon or SHEIN.</p>
<a class="btn" href="#all">Browse all finds</a></div>
<div class="hero-pics">{''.join(f'<a href="p/{p["slug"]}.html"><img src="img/{p["imgs"][0]}" alt="{E(p["name"])}"></a>' for p in feat)}</div>
</div></section>
<section class="wrap" id="all">
<div class="sec-head"><h2>Shop the finds</h2>
<div class="chips" role="group" aria-label="Filter by category"><button class="chip on" data-f="all">All</button>{chips}</div></div>
<div class="grid" id="grid">{''.join(card(p,0) for p in items)}</div>
</section></main>"""
    h += foot(0)
    open(f"{OUT}/index.html", "w").write(h)

    # product pages
    for p in items:
        rel = [q for q in items if q["cat"] == p["cat"] and q is not p][:4]
        if len(rel) < 4:
            rel += [q for q in items if q is not p and q not in rel][:4 - len(rel)]
        body = "".join(f"<p>{E(x)}</p>" for x in p["descs"][:2])
        gal = "".join(f'<figure><img src="../img/{i}" alt="{E(p["name"])} photo {n+1}"></figure>' for n, i in enumerate(p["imgs"]))
        dots = "" if len(p["imgs"]) < 2 else '<div class="gnav"><button class="prev" aria-label="Previous image">&#8249;</button><button class="next" aria-label="Next image">&#8250;</button></div>'
        tags = "".join(f"<li>{E(t)}</li>" for t in p["tags"])
        shop = f'<a class="btn shop" href="{E(p["url"])}" target="_blank" rel="sponsored nofollow noopener">Shop on {p["store"]}</a>'
        note = (f"{DISCLOSURE} Check the current price and sizes on Amazon." if p["store"] == "Amazon"
                else f"This is a {p['store']} affiliate link: I may earn a small commission at no extra cost to you. Check the current price and sizes on {p['store']}.")
        pg = head(f"{p['name']} | {SITE['name']}", p["descs"][0][:155] if p["descs"] else p["name"], 1)
        pg += f"""<main class="wrap prod">
<p class="crumb"><a href="../index.html">Home</a> / <a href="../index.html#{cs(p['cat'])}">{E(p['cat'])}</a></p>
<div class="prod-in">
<div class="gal-wrap"><div class="gal">{gal}</div>{dots}</div>
<div class="info"><span class="cat">{E(p['cat'])}</span><h1>{E(p['name'])}</h1>
<p class="lede">{E(p['title'])}</p>
{shop}
<p class="note">{note}</p>
<div class="body">{body}</div>
<ul class="tags">{tags}</ul>
{shop}
</div></div>
<section><h2>More finds you might like</h2><div class="grid">{''.join(card(q,1) for q in rel)}</div></section>
</main>"""
        pg += foot(1)
        open(f"{OUT}/p/{p['slug']}.html", "w").write(pg)

    # disclosure
    dp = head(f"Affiliate disclosure | {SITE['name']}", "Affiliate disclosure", 0)
    dp += f"""<main class="wrap legal"><h1>Affiliate disclosure</h1>
<p>{E(SITE['name'])} is a participant in the Amazon Services LLC Associates Program, an affiliate advertising program designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.com.</p>
<p>{DISCLOSURE} When you click a "Shop on Amazon" button and buy something, we may earn a small commission at no extra cost to you.</p>
<p>{E(SITE['name'])} is also a member of the SHEIN affiliate program. When you click a "Shop on SHEIN" button and buy something, we may earn a commission at no extra cost to you.</p>
<p>We only share products we would pick for ourselves, and a commission never changes the price you pay.</p>
<p>Prices, ratings and availability are set by Amazon and SHEIN and can change at any time. The price shown on Amazon at the time of purchase is the one that applies.</p>
<h2>Privacy</h2>
<p>This site has no accounts, forms or checkout. Amazon and SHEIN may use cookies when you follow a link to their sites; see each store's privacy notice for details.</p>
</main>"""
    dp += foot(0)
    open(f"{OUT}/disclosure.html", "w").write(dp)

    json.dump([{k: v for k, v in p.items() if k in ("slug", "name", "cat", "asin", "url")} for p in items],
              open(f"{OUT}/products.json", "w"), indent=1)
    print(len(items), "products")


main()
