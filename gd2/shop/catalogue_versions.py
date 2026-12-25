"""Later generations and recent launches, expanded into data/shop/source/catalogue_versions.jsonl.

Source side of the wall, like `catalogue.py`, whose `catalogue.jsonl` this reads but never changes.
Run: python -m gd2.shop.catalogue_versions

FAMILIES: `@ title of the first generation`, then one line per later generation, oldest first:
  > title | price | listing attributes that differ | listed | fate of the version it replaces | hidden change
Title `=` repeats the previous title, so only `predecessor_sku` shows that the product is new.
Fate: `+N` = withdrawn N days after this launch, `-` = still sold beside it.
Hidden change: `=` none (small jitter), `d<rate>` new defect rate, `f<-1|0|1>` new fit bias.

LAUNCHES: new products without a predecessor, in the syntax of `catalogue.TABLE` plus a last column with
the listing date. Extras must give the defect rate and `g`.
"""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

from .catalogue import BRANDS, OUT as CATALOGUE, _attributes, _tags

OUT = Path(CATALOGUE).with_name("catalogue_versions.jsonl")

FAMILIES = """
@ Women's Road Running Shoes, Neutral Cushioning
> Women's Road Running Shoes V2, Neutral Cushioning | 124.00 | colour=lavender | 2022-03-08 | +0 | f0
> Women's Road Running Shoes V3, Neutral Cushioning | 129.00 | colour=seafoam | 2026-08-12 | - | f-1
@ Men's Road Running Shoes, Neutral Cushioning
> Men's Road Running Shoes V2, Neutral Cushioning | 124.00 | colour=black/white | 2022-03-08 | +0 | =
> Men's Road Running Shoes V3, Neutral Cushioning | 129.00 | colour=cobalt | 2026-08-12 | - | f0
@ Trail Shoes, Aggressive Lug Outsole
> Trail Shoes 2, Aggressive Lug Outsole | 139.00 | colour=rust/gray | 2025-09-16 | +75 | f-1
@ Women's Waterproof Hiking Boots
> = | 129.00 | colour=charcoal/plum | 2026-09-03 | +60 | f0
@ Men's Waterproof Hiking Boots
> = | 124.00 | colour=dark olive | 2026-03-10 | +120 | d.095
@ Men's Spikeless Golf Shoes
> = | 99.00 | colour=white/navy | 2026-07-21 | - | =
@ Firm Ground Soccer Cleats
> = | 72.00 | colour=black/volt | 2023-02-14 | +10 | f0
> Firm Ground Soccer Cleats, 2026 Season | 78.00 | colour=solar orange | 2026-08-05 | - | f1
@ Steel Toe Work Boots, Slip Resistant
> = | 99.95 | colour=wheat | 2024-10-01 | +30 | f0
@ Women's Scrub Set, 4-Way Stretch
> Women's Scrub Set, 4-Way Stretch, 8 Pockets | 49.99 | colour=navy | 2026-10-06 | - | f1
@ Low-Top Canvas Sneakers
> = | 36.99 | colour=off-white | 2026-07-09 | +40 | f0
@ Kids' Light-Up Sneakers
> Kids' Light-Up Sneakers, USB Rechargeable | 36.99 | colour=galaxy blue | 2026-08-19 | - | d.016
@ Packable Rain Jacket, Taped Seams
> Packable Rain Jacket II, Taped Seams | 62.95 | colour=marigold | 2026-10-14 | - | f-1
@ Men's Straight Leg Jeans
> = | 41.99 | material=denim, 1% elastane | 2026-02-17 | +20 | f-1
@ Kids' Hook-and-Loop School Shoes
> = | 39.50 | material=coated leather | 2026-07-28 | +0 | f0
@ Hinged Knee Brace, Adjustable
> Hinged Knee Brace V2, Adjustable | 31.99 | colour=graphite | 2025-08-19 | +90 | d.014
@ Women's Wireless T-Shirt Bra
> = | 28.00 | colour=mocha | 2026-09-24 | +25 | f0
@ Women's Ballet Flats, Cushioned Insole
> = | 31.99 | colour=black | 2024-02-06 | +15 | d.021
> Women's Ballet Flats, Cushioned Insole, Square Toe | 34.99 | colour=burgundy | 2026-11-03 | - | =
@ True Wireless Earbuds, Charging Case, 30 h
> True Wireless Earbuds, 2nd Gen, Charging Case, 36 h | 44.99 | connectivity=Bluetooth 5.3 | 2023-05-16 | +60 | d.100
> True Wireless Earbuds, 3rd Gen, Charging Case, 40 h | 49.99 | connectivity=Bluetooth 5.4;colour=sand | 2026-09-15 | - | d.017
@ Over-Ear Noise Cancelling Headphones
> Over-Ear Noise Cancelling Headphones, Series 2 | 199.00 | connectivity=Bluetooth 5.4;colour=graphite | 2026-10-20 | - | d.095
@ Smart Speaker with Voice Assistant
> Smart Speaker with Voice Assistant, 2nd Gen | 49.99 | colour=chalk | 2023-09-19 | +0 | =
> Smart Speaker with Voice Assistant, 3rd Gen | 54.99 | colour=deep teal | 2026-10-08 | - | =
@ Streaming Stick, 4K, Voice Remote
> Streaming Stick, 4K, Voice Remote, 2nd Gen | 34.99 | | 2021-10-12 | +0 | =
> Streaming Stick 4K+, Voice Remote | 39.99 | connectivity=HDMI, Wi-Fi 6 | 2026-09-23 | - | d.090
@ Robot Vacuum with Room Mapping
> Robot Vacuum V2 with Room Mapping | 329.00 | battery=170 min | 2022-10-04 | +45 | d.020
> Robot Vacuum V3 with Room Mapping and Mop Pad | 379.00 | battery=180 min;colour=black | 2026-07-16 | - | d.110
@ GPS Multisport Watch, Heart Rate, 14 Day Battery
> GPS Multisport Watch 2, Heart Rate, 16 Day Battery | 239.00 | battery=16 days | 2023-04-18 | +90 | =
> GPS Multisport Watch 3, Heart Rate, 20 Day Battery | 259.00 | battery=20 days;colour=moss | 2026-08-27 | - | d.085
@ Smartphone, 6.5 in, 128 GB, Unlocked
> Smartphone, 6.5 in, 128 GB, Unlocked, 2023 Model | 249.00 | colour=graphite | 2023-03-07 | +30 | =
> Smartphone, 6.6 in, 256 GB, Unlocked, 2026 Model | 279.00 | screen=6.6 in;storage=256 GB;colour=mist green | 2026-02-24 | +150 | =
@ Video Doorbell, 1080p, Battery Powered
> Video Doorbell, 2K, Battery Powered | 109.00 | resolution=2K | 2022-05-10 | +30 | d.105
> = | 109.00 | resolution=2K | 2025-10-07 | +0 | d.019
@ Cordless Stick Vacuum, 45 min Runtime
> Cordless Stick Vacuum, 60 min Runtime | 229.00 | battery=60 min;weight=5.7 lb | 2023-06-13 | +60 | =
> Cordless Stick Vacuum V3, 70 min Runtime | 249.00 | battery=70 min;weight=5.5 lb | 2026-09-09 | - | d.090
@ Espresso Machine, 15 Bar, Milk Frother
> = | 199.00 | colour=brushed steel | 2026-11-10 | - | d.018
@ Air Fryer, 5.8 qt, Digital
> Air Fryer, 6.3 qt, Digital, Viewing Window | 99.99 | capacity=6.3 qt | 2025-12-02 | - | d.080
@ Lightweight Umbrella Stroller
> Lightweight Umbrella Stroller II | 84.99 | colour=navy | 2023-03-21 | +0 | d.020
> Lightweight Umbrella Stroller III | 89.99 | colour=sage | 2026-08-06 | - | =
@ Convertible Car Seat, Rear and Forward Facing
> = | 194.00 | colour=charcoal | 2026-01-13 | +60 | =
@ Video Baby Monitor, 5 in Display, Night Vision
> Video Baby Monitor V2, 5.5 in Display, Night Vision | 129.95 | | 2024-04-09 | +30 | d.015
@ Double Electric Breast Pump, Rechargeable
> Double Electric Breast Pump, Rechargeable, 2nd Gen | 119.00 | modes=6 | 2026-09-17 | - | d.014
@ Cordless Drill Driver Kit, 20 V, 2 Batteries
> Cordless Brushless Drill Driver Kit, 20 V, 2 Batteries | 119.00 | torque=450 in-lb | 2026-08-04 | - | d.075
@ Expandable Hose with Spray Nozzle, 50 ft
> = | 36.99 | | 2025-03-04 | +15 | d.022
@ Dash Cam, Front and Rear, 1440p
> Dash Cam, Front and Rear, 4K | 129.00 | resolution=4K | 2026-07-30 | - | =
@ Longwear Matte Foundation, 1 oz
> Longwear Matte Foundation, 1 oz, New Formula | 27.00 | | 2026-09-29 | +30 | d.012
@ Vitamin C Serum, 1 oz
> = | 29.50 | | 2026-02-03 | +20 | d.070
@ Gentle Hydrating Cleanser, 16 oz
> = | 14.99 | | 2026-07-14 | +45 | d.065
@ Harvest of Embers, Strategy Board Game
> Harvest of Embers, Strategy Board Game, Second Edition | 64.99 | players=1-5 | 2026-10-01 | - | =
@ GPS Tracking Collar, Subscription Required
> GPS Tracking Collar 2, Subscription Required | 139.00 | battery=14 days | 2025-05-13 | +60 | =
@ Self-Cleaning Litter Box with App
> Self-Cleaning Litter Box with App, V2 | 449.00 | capacity=65 L | 2026-10-21 | - | d.020
@ Wireless All-in-One Inkjet Printer
> = | 119.00 | | 2023-08-15 | +0 | =
> Wireless All-in-One Inkjet Printer, 2026 Model | 129.00 | colour=white | 2026-08-20 | - | d.022
@ Ergonomic Mesh Office Chair
> Ergonomic Mesh Office Chair with Headrest | 219.00 | | 2026-06-09 | - | d.015
@ Corporate Finance: Models and Cases, 4th Edition
> Corporate Finance: Models and Cases, 5th Edition | 95.00 | pages=948 | 2025-01-14 | - | =
@ Adult Dry Dog Food, Chicken and Rice, 30 lb
> = | 54.99 | | 2026-08-25 | +35 | d.075
@ Protein Bars, Peanut Butter, 12 Count
> Protein Bars, Peanut Butter, 12 Count, New Recipe | 28.99 | | 2026-11-05 | +20 | d.060
"""

LAUNCHES = """
## CLTH Clothing & Shoes
# KNIT Knitwear & Sweatshirts
Halvenne | Women's Half-Zip Fleece Pullover | 38.99 | dep=W;sz=A;colour=fern;material=recycled fleece | womenswear .9, outerwear .3 | d.018 f1 g.3 | 2026-09-21
# TOPS Tops & T-Shirts
Brackmoor | Men's Corduroy Overshirt | 64.00 | dep=M;sz=A;colour=tobacco;material=cotton corduroy | menswear .9, outerwear .4 | d.021 g.3 | 2026-10-16
## KIDS Baby & Kids
# NURS Nursery
Nuzzlewick | Newborn Essentials Set, 12 Pieces | 54.99 | pack_size=12;material=organic cotton;age_range=0-3 months | - | d.012 g.8 a-0.4:0.2 | 2026-07-08
Dozelby | Folding Toddler Tower, Adjustable Platform | 99.00 | age_range=18 months-5 years;material=birch | - | d.024 g.4 a1.2:5 | 2026-09-10
# KSHO Kids' Shoes
Puddlequay | Kids' Insulated Snow Boots | 44.99 | dep=K;sz=S24:39;colour=plum;material=nylon, rubber | - | d.019 f1 g.2 a3:13.9 | 2026-10-12
# GAME Games & Building Toys
Brightoddle | Mosaic Sticker Art Kit, 8 Pictures | 15.99 | age_range=5-10 years;pieces=1200 | - | d.014 g.7 a4.5:10.5 | 2026-11-12
## ELEC Electronics
# PHON Phones & Accessories
Voltanni | 3-in-1 Magnetic Wireless Charging Stand | 39.99 | power=15 W;colour=white | phone .9, home_office .3 | d.085 g.5 a13:17 | 2026-11-24
## HOME Home & Kitchen
# COOK Cookware
Copperwen | Ceramic Nonstick Cookware Set, 8 Pieces | 149.00 | colour=oat;pieces=8 | cooking 1 | d.023 g.4 | 2026-08-31
# DECO Decor & Lighting
Lindmarsh | Cordless Rechargeable Table Lamp, Dimmable | 36.99 | colour=matte sage;height=14 in | home_decor .9, gardening .1 | d.030 g.5 | 2026-07-27
# BEDD Bedding & Bath
Slumbrook | Cooling Viscose Sheet Set, Queen | 84.00 | colour=pale gray;bed_size=Queen;material=bamboo viscose | bedding 1 | d.017 g.2 | 2026-08-18
## GRDN Garden, DIY & Car
# PLNT Gardening
Mossgarth | Solar Pathway Lights, 12-Pack | 39.99 | pack_size=12;material=stainless steel | gardening .8, home_decor .3 | d.060 g.1 | 2026-07-02
# GRIL Grills & Outdoor Cooking
Cindervane | Tabletop Propane Griddle, 17 in | 119.00 | power=12000 BTU;width=17 in | barbecue .9, cooking .4, hiking .2 | d.020 g.3 | 2026-05-19
## SPRT Sports & Outdoors
# RUNN Running
Ondurra | Under-Desk Walking Pad Treadmill | 249.00 | load=265 lb;speeds=0.6-4 mph | running .5, home_office .5, strength .3 | d.090 g.05 | 2026-11-17
# HIKE Camping & Hiking
Peakwarren | Wide-Mouth Insulated Bottle, 32 oz | 29.99 | capacity=32 oz;colour=glacier | hiking .7, running .3, travel .3 | d.013 g.4 a8:17 | 2025-12-09
## BEAU Beauty & Health
# SKIN Skincare
Dermwillow | Overnight Lip Mask, Berry | 18.00 | pack_size=0.7 oz | skincare .8, makeup .4 | d.009 c90 g.6 | 2026-10-29
# VITA Vitamins & Supplements
Vitaharrow | Creatine Monohydrate, Unflavored, 100 Servings | 27.99 | pack_size=500 g | strength .8, vitamins .6 | d.007 c100 g.01 | 2026-07-14
## BOOK Books & Hobbies
# FICT Fiction
Ravenscar & Holt | What the Tide Kept: A Novel | 26.00 | author=Ines Carraway-Holm;format=hardcover;pages=432;genre=historical fiction | fiction 1 | d.008 g.7 | 2026-09-08
# NONF Nonfiction
Pentwhistle Books | Crumb by Crumb: A Year of Home Loaves | 34.00 | author=Odile Farrant;format=hardcover;pages=304;genre=cookbook | baking .8, nonfiction .6, cooking .4 | d.011 g.7 | 2026-10-27
# PUZZ Games & Puzzles
Tabletarn | 1000-Piece Jigsaw, Autumn Market | 18.99 | pieces=1000 | puzzles 1 | d.010 g.7 | 2026-10-09
# OFFC Office & Stationery
Quirelight | Scrapbook and Journal Set with Washi Tape | 27.99 | pieces=85 | stationery .8, crafts .7 | d.012 g.7 | 2026-08-24
## PETS Pets
# DOGS Dogs
Chewmoor | Lick Mat and Slow Feeder Set | 16.99 | pieces=3;material=silicone | dog .9, cat .3 | d.013 g.3 | 2026-10-05
## GROC Grocery & Household
# COFF Coffee & Tea
Roastwick | Cold Brew Concentrate, 32 oz, 2-Pack | 22.99 | pack_size=2 x 32 oz | coffee 1 | d.045 c21 g.1 | 2026-07-23
Leafmere | Masala Chai Loose Leaf Tin, 12 oz | 21.50 | pack_size=12 oz | tea 1 | d.010 c60 g.5 | 2026-09-30
# SNAC Snacks & Sweets
Oatlander | Freeze-Dried Fruit Crisps, 12 Bags | 23.99 | pack_size=12 bags | snacks .9 | d.009 c21 g.05 a2:12 | 2026-12-01
# HSHD Household Supplies
Scrubberly | Laundry Detergent Sheets, 120 Loads | 19.99 | pack_size=120 loads;scent=linen | cleaning .9 | d.011 c75 g.0 | 2026-08-10
"""


class _Skus:
    """Numbers are drawn per product and say nothing about age or generation."""

    def __init__(self, taken: set[int]) -> None:
        self.taken = taken

    def new(self, prefix: str, rng: random.Random) -> str:
        number = rng.randrange(100, 9999)
        while number in self.taken:
            number = rng.randrange(100, 9999)
        self.taken.add(number)
        return f"{prefix}-{number:04d}"


def _successor(old: dict, line: str, skus: _Skus) -> tuple[dict, str | None]:
    """The new generation, and the day the old one is withdrawn (None = stays on sale)."""
    title, price, attrs, listed, fate, change = (p.strip() for p in line.split("|"))
    store, hidden = old["store"], dict(old["hidden"])
    rng = random.Random(f"{store['sku']}/{listed}")
    if change[0] == "d":
        hidden["defect_rate"] = float(change[1:])
    else:
        hidden["defect_rate"] = round(max(0.005, hidden["defect_rate"] + rng.uniform(-0.003, 0.003)), 3)
    if change[0] == "f":
        hidden["fit_bias"] = int(change[1:])
    new = {
        **store,
        "sku": skus.new(store["sku"].rsplit("-", 1)[0], rng),
        "title": store["title"] if title == "=" else title,
        "price": float(price),
        "listed_on": listed,
        "attributes": {**store["attributes"], **_attributes(attrs)},
        "predecessor_sku": store["sku"],
        "discontinued_on": None,
    }
    end = None if fate == "-" else (date.fromisoformat(listed) + timedelta(days=int(fate))).isoformat()
    return {"store": new, "hidden": hidden}, end


def _launches(skus: _Skus) -> list[dict]:
    out = []
    for line in filter(None, LAUNCHES.splitlines()):
        if line.startswith("## "):
            dept, category = line[3:].split(" ", 1)
        elif line.startswith("# "):
            subc, subcategory = line[2:].split(" ", 1)
        else:
            brand, title, price, attrs, tags, extras, listed = (p.strip() for p in line.split("|"))
            extra = {e[0]: e[1:] for e in extras.split()}
            sku = skus.new(f"{dept}-{subc}-{BRANDS[brand]}", random.Random(f"{brand}/{title}"))
            out.append({
                "store": {
                    "sku": sku, "title": title, "brand": brand, "category": category, "subcategory": subcategory,
                    "price": float(price), "listed_on": listed, "attributes": _attributes(attrs),
                    "predecessor_sku": None, "discontinued_on": None,
                },
                "hidden": {
                    "tags": _tags(tags),
                    "child_age": [float(x) for x in extra["a"].split(":")] if "a" in extra else None,
                    "defect_rate": float(extra["d"]),
                    "fit_bias": int(extra.get("f", 0)),
                    "consumable_days": int(extra["c"]) if "c" in extra else None,
                    "giftable": float(extra["g"]),
                },
            })
    return out


def build() -> tuple[list[dict], list[dict]]:
    """New products, and updates to products already in the catalogue."""
    base = [json.loads(line) for line in CATALOGUE.read_text(encoding="utf-8").splitlines()]
    by_title = {r["store"]["title"]: r for r in base}
    skus = _Skus({int(r["store"]["sku"][-4:]) for r in base})
    products, updates, current = [], [], None
    for line in filter(None, FAMILIES.splitlines()):
        if line.startswith("@ "):
            current = by_title[line[2:]]
            continue
        new, end = _successor(current, line[2:], skus)
        if "discontinued_on" in current["store"]:
            current["store"]["discontinued_on"] = end
        elif end:
            updates.append({"update": current["store"]["sku"], "discontinued_on": end})
        products.append(new)
        current = new
    return products + _launches(skus), updates


def main() -> None:
    products, updates = build()
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in products + updates), encoding="utf-8")
    print(f"{len(products)} products, {len(updates)} updates -> {OUT}")


if __name__ == "__main__":
    main()
