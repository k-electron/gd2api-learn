"""Loads and validates the hand-written source records: people, their temperament, and the
catalogue. Hidden side of the wall."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable

from ..schema import DATA_DIR

SOURCE_DIR = DATA_DIR / "shop" / "source"

TAGS = set(
    "cooking baking coffee tea barbecue snacks gardening diy home_decor furniture bedding cleaning "
    "kitchen_appliances audio gaming computing phone smart_home photography tv running cycling yoga "
    "strength hiking swimming team_sports fishing golf skincare makeup haircare shaving fragrance vitamins "
    "mobility womenswear menswear formalwear outerwear workwear jewellery fiction nonfiction business_books "
    "crafts painting music_making board_games puzzles stationery home_office travel car dog cat fish_tank "
    "bird party religious_festive".split()
)
CLOTHING = {"womenswear", "menswear"}
PETS = {"dog", "cat", "fish_tank", "bird"}
EVENTS = set(
    "new_baby pregnancy_loss moved_home first_home new_job job_loss retirement marriage divorce bereavement "
    "new_pet pet_died new_hobby dropped_hobby injury_or_illness started_studies child_left_home became_carer "
    "income_up income_down".split()
)
RELATIONS = {"partner", "child", "parent", "housemate", "grandchild_visiting"}
REGIONS = {"Northeast", "Southeast", "Midwest", "Southwest", "West"}
LETTERS = ["XS", "S", "M", "L", "XL", "XXL"]

PERSON = set(
    "id backstory gender born household region setting income sizes clothing interests pets timeline "
    "orders_per_year account_opened return_habit impulsive gift_giver breaks_type".split()
)
SCALES = set("return_habit impulsive gift_giver thrift status brand_loyal novelty indecisive bulk burst".split())
STANDINGS = {"working", "middle", "upper_middle", "upper"}
TRAITS = SCALES | {"id", "orders_per_year", "income", "wealth", "standing", "why"}
STORE_PRODUCT = set("sku title brand category subcategory price listed_on attributes".split())
VERSIONING = {"predecessor_sku", "discontinued_on"}  # may be left out of a source record, never of the store's
HIDDEN_PRODUCT = set("tags child_age defect_rate fit_bias consumable_days giftable".split())

MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])")
DAY = re.compile(r"20\d\d-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])")
SKU = re.compile(r"[A-Z]{4}-[A-Z]{4}-[A-Z]{4}-\d{4}")

Record = dict[str, Any]

ALL_HAVE_TRAITS = True


def _weights(d: Any, allowed: set[str]) -> bool:
    return isinstance(d, dict) and set(d) <= allowed and all(0 <= w <= 1 for w in d.values())


def person_problems(p: Record) -> list[str]:
    if set(p) != PERSON:
        return [f"fields differ from the spec: {sorted(set(p) ^ PERSON)}"]
    checks = {
        "gender": p["gender"] in {"woman", "man", "nonbinary"},
        "region": p["region"] in REGIONS,
        "setting": p["setting"] in {"urban", "suburban", "rural"},
        "income": p["income"] in range(1, 6),
        "sizes": set(p["sizes"]) == {"top", "bottom", "shoe"}
        and {p["sizes"]["top"], p["sizes"]["bottom"]} <= set(LETTERS)
        and 34 <= p["sizes"]["shoe"] <= 50,
        "clothing": _weights(p["clothing"], CLOTHING),
        "interests": _weights(p["interests"], TAGS),
        "pets": set(p["pets"]) <= PETS,
        "household": all(h["relation"] in RELATIONS and MONTH.fullmatch(h["born"]) for h in p["household"]),
        "timeline": all(
            t["event"] in EVENTS and MONTH.fullmatch(t["when"]) and _weights(t.get("interests") or {}, TAGS)
            for t in p["timeline"]
        ),
        "timeline order": [t["when"] for t in p["timeline"]] == sorted(t["when"] for t in p["timeline"]),
        "born": bool(MONTH.fullmatch(p["born"])),
        "account_opened": "2021-01" <= p["account_opened"] <= "2026-11",
        "orders_per_year": 0 < p["orders_per_year"] <= 100,
        "habits": all(0 <= p[k] <= 1 for k in ("return_habit", "impulsive", "gift_giver")),
    }
    return [name for name, ok in checks.items() if not ok]


def trait_problems(t: Record) -> list[str]:
    if set(t) != TRAITS:
        return [f"fields differ from the spec: {sorted(set(t) ^ TRAITS)}"]
    checks = {
        "orders_per_year": 0 < t["orders_per_year"] <= 100,
        "income": t["income"] in range(1, 6),
        "wealth": t["wealth"] in range(1, 6),
        "standing": t["standing"] in STANDINGS,
    } | {k: 0 <= t[k] <= 1 for k in SCALES}
    return [name for name, ok in checks.items() if not ok]


def product_problems(r: Record) -> list[str]:
    if set(r) == {"update", "discontinued_on"}:
        return [] if SKU.fullmatch(r["update"]) and DAY.fullmatch(r["discontinued_on"]) else ["malformed update"]
    if set(r) != {"store", "hidden"}:
        return ["needs exactly store and hidden"]
    s, h = r["store"], r["hidden"]
    if set(s) - VERSIONING != STORE_PRODUCT or set(h) != HIDDEN_PRODUCT:
        return [f"fields differ from the spec: {sorted(((set(s) - VERSIONING) ^ STORE_PRODUCT) | (set(h) ^ HIDDEN_PRODUCT))}"]
    age = h["child_age"]
    checks = {
        "sku": bool(SKU.fullmatch(s["sku"])),
        "price": s["price"] > 0,
        "listed_on": bool(DAY.fullmatch(s["listed_on"])) and "2015" <= s["listed_on"] <= "2026-12-31",
        "attributes": isinstance(s["attributes"], dict),
        "tags": _weights(h["tags"], TAGS) and bool(h["tags"] or age is not None),
        "child_age": age is None or isinstance(age, (int, float)) or (len(age) == 2 and age[0] <= age[1]),
        "defect_rate": 0 <= h["defect_rate"] <= 1,
        "fit_bias": h["fit_bias"] in (-1, 0, 1, None),
        "consumable_days": h["consumable_days"] is None or h["consumable_days"] > 0,
        "giftable": 0 <= h["giftable"] <= 1,
    }
    return [name for name, ok in checks.items() if not ok]


def _fail(errors: list[str]) -> None:
    if errors:
        raise ValueError("invalid source records:\n" + "\n".join(errors))


def _load(paths: list[Path], problems: Callable[[Record], list[str]], key: Callable[[Record], str]) -> list[Record]:
    """Every invalid record is reported at once, so its author can fix them in one go."""
    records, errors, seen = [], [], set()
    for path in paths:
        for number, text in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not text.strip():
                continue
            r = json.loads(text)
            try:
                found = problems(r)
                if not found and key(r) in seen:
                    found = ["duplicate id"]
                seen.add(key(r))
            except (KeyError, TypeError) as e:
                found = [f"malformed: {e!r}"]
            errors += [f"{path.name}:{number}: {x}" for x in found]
            records.append(r)
    _fail(errors)
    return records


def load_people(source: Path = SOURCE_DIR) -> list[Record]:
    """Every persona, with the values of traits*.jsonl in place of the persona's own."""
    people = _load(sorted(Path(source).glob("personas_*.jsonl")), person_problems, lambda p: p["id"])
    traits = _load(sorted(Path(source).glob("traits*.jsonl")), trait_problems, lambda t: t["id"])
    by_id = {t["id"]: t for t in traits}
    if not ALL_HAVE_TRAITS:
        people = [p for p in people if p["id"] in by_id]
    _fail([f"{who}: a persona without traits, or the reverse" for who in sorted({p["id"] for p in people} ^ set(by_id))])
    return [p | by_id[p["id"]] for p in people]


def load_catalogue(source: Path = SOURCE_DIR) -> list[Record]:
    """Every product of every catalogue*.jsonl file, after the lines that only update one."""
    rows = _load(sorted(Path(source).glob("catalogue*.jsonl")), product_problems,
                 lambda r: r["store"]["sku"] if "store" in r else "update " + r["update"])  # fmt: skip
    products = {r["store"]["sku"]: r for r in rows if "store" in r}
    for r in products.values():
        r["store"] = r["store"] | {k: r["store"].get(k) for k in ("predecessor_sku", "discontinued_on")}
    errors = []
    for r in rows:
        if "update" in r and r["update"] in products:
            products[r["update"]]["store"]["discontinued_on"] = r["discontinued_on"]
        elif "update" in r:
            errors.append(f"update of an unknown product {r['update']}")
    replaced = set()
    for sku, r in products.items():
        s, before = r["store"], r["store"]["predecessor_sku"]
        if s["discontinued_on"] and s["discontinued_on"] <= s["listed_on"]:
            errors.append(f"{sku}: discontinued before it was listed")
        if before and (before not in products or before in replaced
                       or products[before]["store"]["listed_on"] >= s["listed_on"]
                       or products[before]["store"]["subcategory"] != s["subcategory"]):  # fmt: skip
            errors.append(f"{sku}: {before} cannot be its predecessor")
        replaced.add(before)
    _fail(errors)
    return list(products.values())


# --- what a product is, beyond its tags ----------------------------------------------------------

# Things that raise no eyebrow whoever buys them, whatever they cost: such a purchase is never called out of
# character. Whole subcategories, less the specialist things in them, plus single things from elsewhere.
BROAD_KINDS = {
    "Phones & Accessories", "TV & Streaming", "Computers & Accessories", "Smart Home", "Audio", "Wearables",
    "Personal & Oral Care", "Haircare", "Skincare", "Vitamins & Supplements", "Shaving & Grooming",
    "Bedding & Bath", "Kitchen Appliances", "Cookware", "Bakeware", "Coffee & Tea Equipment", "Storage & Laundry",
    "Vacuums & Cleaning Tools", "Decor & Lighting", "Furniture", "Party & Seasonal", "Office & Stationery",
    "Bags & Luggage", "Car Care & Accessories", "Tools & Hardware", "Grills & Outdoor Cooking",
    "Lawn & Outdoor Living", "Fragrance", "Business & Careers", "Games & Puzzles", "Fiction", "Nonfiction",
}  # fmt: skip
SPECIALIST = re.compile(
    # for old age, frail hands or eyes
    r"Big Button|Large Button|Amplified Cordless|Power Lift|Large Print|50\+|After Sixty|"
    # for a craft, a sport or a hobby taken seriously
    r"Open-Back|Bookshelf Speakers|Turntable|Banneton|Piping Bag|Dual Boiler|Burr Grinder|Gooseneck|Pellet Smoker|"
    r"Trolley Jack|OBD2|Leather Conditioner|Miter Saw|Chisel|Whey|Creatine|Fountain Pen|Wax Seal|Campaign Box|"
    r"Mechanical Clock|Corporate Finance|Strategy Board|Astronomy|Bird Feeder|"
    # for one faith, one state of life or one way of dressing
    r"Devotional|Nativity|Menorah|Diya|Crescent|Prayer Rug|Prenatal|Stretch Mark|Beard|Badger|Bonnet|Tote|Crossbody"
)
BROAD_THINGS = re.compile(
    r"Ice Packs|Massage Cushion|Blood Pressure|Pill Organizer|Reading Glasses|Knee Brace|Pedal Exerciser|"
    r"Hot Glue|Paint by Numbers|Curved Monitor|Reacher|Potting Mix|Garden Hand Tool|USB Condenser|Instant Film|"
    r"Compact Digital Camera|Planters|Houseplant|Herb Garden|Garden Gloves|Pathway Lights|Expandable Hose|"
    r"Insulated Bottle|Camp Chair|Sleeping Bag, 40|Athletic Sneakers|Resistance Bands|Exercise Mat|Basic Yoga Mat|"
    r"Sports Bra|Swim Goggles|Swim Trunks|Swimsuit|Reed Diffuser|Digital Sports Watch|Study Desk|Student Desk|"
    r"Scientific Calculator|LED Strip|Walking Pad|Road Running Shoes|Running Tights|"
    r"Quick-Dry Shorts|Hiking Boots|Commuter Bike|Helmet|Neoprene Dumbbells"
)
UNISEX_KINDS = {"Tops & T-Shirts", "Knitwear & Sweatshirts", "Pants & Jeans", "Underwear & Sleepwear", "Shoes",
                "Coats & Jackets"}  # fmt: skip


def broad(store: Record) -> bool:
    kind, title = store["subcategory"], store["title"]
    if store["category"] == "Grocery & Household" or BROAD_THINGS.search(title):
        return True
    plain = kind in UNISEX_KINDS and store["attributes"].get("department") not in ("mens", "womens")
    return (plain or kind in BROAD_KINDS) and not SPECIALIST.search(title)


def dressed(store: Record) -> str | None:
    """Things without a department that are still broad for people who dress one way, and only for them."""
    if store["subcategory"] == "Makeup" or re.search(r"Bonnet|Tote|Crossbody", store["title"]):
        return "womenswear"
    return "menswear" if re.search(r"Beard|Badger", store["title"]) else None


# One tag covers all team sports, but a tennis player has no use for soccer cleats.
SPORTS = {
    "soccer": re.compile(r"\bsoccer|\bshin (pads|guards)", re.I),
    "basketball": re.compile(r"\bbasketball|\bhoops\b", re.I),
    "baseball": re.compile(r"\b(base|soft)ball|\bLittle League", re.I),
    "rackets": re.compile(r"\btennis|\bpickleball|\bbadminton|\bplays doubles", re.I),
    "football": re.compile(r"\bfootball", re.I),
    "hockey": re.compile(r"\bhockey|\bbeer league", re.I),
}


def sports_in(text: str) -> set[str]:
    return {name for name, words in SPORTS.items() if words.search(text)}


# What children do of their own accord. A child's product with such a topic is for some children only; one
# without (nappies, clothes, school things, toys for the small) is for every child of the age.
TOPIC_WORDS = [
    ("building", re.compile(r"Marble Run|Building Bricks|Off-Road Truck")),
    ("science", re.compile(r"Science Kit|Coding Robot|Microscope")),
    ("dolls", re.compile(r"Doll House")),
    ("art", re.compile(r"Art Kit|Brush Markers|Sketchbook|Crochet")),
    ("music", re.compile(r"Karaoke")),
    ("beauty", re.compile(r"Flat Iron|Lip Balm")),
]
TOPIC_KINDS = {
    "Musical Instruments": "music", "Gaming": "gaming", "Cameras": "photography", "Swimming": "swimming",
    "Cycling": "cycling", "Fishing": "outdoors", "Camping & Hiking": "outdoors", "Fish & Aquatics": "aquarium",
    "Bakeware": "baking", "Games & Puzzles": "board_games", "Audio": "audio", "Makeup": "beauty",
    "Fragrance": "beauty", "Jewelry & Watches": "beauty", "Strength Training": "fitness", "Yoga & Pilates": "fitness",
    "Business & Careers": "money", "Crafts & Art Supplies": "art", "Fiction": "reading",
}  # fmt: skip
TOPICS = sorted({t for t, _ in TOPIC_WORDS} | set(TOPIC_KINDS.values()) - {"money"}
                | {"soccer", "basketball", "baseball", "rackets"})  # fmt: skip
FOR_ANY_CHILD = re.compile(r"Insulated Bottle|Board Book|Picture Book|Sports Watch")


def topic(store: Record) -> str | None:
    kind, title = store["subcategory"], store["title"]
    if FOR_ANY_CHILD.search(title):
        return None
    named = [name for name, words in TOPIC_WORDS if words.search(title)]
    return min(sports_in(title), default=None) or (named[0] if named else TOPIC_KINDS.get(kind))


# Titles that name a size or an age. The home either matches or the thing is of little use there.
SUITS = [  # (subcategories, words, what about the home, the values that match)
    ({"Dogs", "Pet Health & Grooming"}, r"Small Breed|Pet Bed, 24 in", "dog size", {"small"}),
    ({"Dogs", "Pet Health & Grooming"}, r"\bMedium\b|21-55 lb", "dog size", {"medium"}),
    ({"Dogs"}, r"Dog Bed, 36 in", "dog size", {"medium", "large"}),
    ({"Dogs"}, r"Kennel, 36 in|44 in", "dog size", {"large"}),
    ({"Dogs"}, r"Puppy", "dog age", {"young"}),
    ({"Dogs", "Pet Health & Grooming"}, r"Senior Dog|Hip and Joint", "dog age", {"old"}),
    ({"Cats"}, r"Kitten", "cat age", {"young"}),
    ({"Cats"}, r"Senior Cat", "cat age", {"old"}),
    ({"Bedding & Bath", "Furniture"}, r"\bQueen\b", "bed", {"queen"}),
    ({"Bedding & Bath", "Furniture"}, r"\bKing\b", "bed", {"king"}),
    ({"Bedding & Bath", "Furniture"}, r"\bFull\b", "bed", {"full"}),
    ({"Bedding & Bath", "Furniture"}, r"Twin XL", "bed", {"twin"}),
]


def suits(store: Record) -> dict[str, set[str]]:
    return {what: fine for kinds, words, what, fine in SUITS
            if store["subcategory"] in kinds and re.search(words, store["title"]) and "Pillow" not in store["title"]}  # fmt: skip


DOG_SIZES = {
    "small": r"dachshund|chihuahua|terrier|corgi|poodle|shih tzu|\bpug\b|maltese",
    "medium": r"beagle|spaniel|heeler|cattle dog|(?<!old )\bcollie",
    "large": r"shepherd|retriever|labrador|greyhound|mastiff|boxer|\bhounds?\b|guardian dog|sheepdog|guide dog",
}


def dog_size_in(text: str) -> str | None:
    return next((size for size, words in DOG_SIZES.items() if re.search(words, text, re.I)), None)


# Durable things that a household has one of, by the word that names them, and the years they last.
THINGS = [(re.compile(words), years) for words, years in (
    (r"Smartphone|Flip Phone", 2.5), (r"Laptop(?! Backpack| Sleeve)|Gaming Desktop", 4), (r"Tablet, ", 4), (r"\bE-Reader", 5),
    (r"Smart TV|4K TV", 6), (r"Headphones|Earbuds|Headset", 2), (r"Smart Speaker|Portable .*Speaker|Bluetooth Speaker", 3),
    (r"Soundbar|Bookshelf Speakers", 6), (r"Turntable", 8), (r"Multisport Watch|Tracker Band|Pedometer", 3),
    (r"Inkjet Printer", 5), (r"Office Chair|Gaming Chair", 5), (r"(?<!Under-)\bDesk\b(?! Lamp)", 6), (r"Curved Monitor", 5),
    (r"Wi-Fi System", 5), (r"Doorbell", 5), (r"Thermostat", 8), (r"Deadbolt", 8), (r"Streaming Stick", 3), (r"Projector", 5),
    (r"Hybrid Mattress", 8), (r"Bed Frame|Loft Bed", 8), (r"Sofa, |Sofa Bed", 8), (r"Dining Table", 8), (r"Coffee Table", 8),
    (r"Recliner|Accent Chair", 8), (r"Dresser", 8), (r"Bookcase", 5), (r"TV Stand", 8), (r"Area Rug|Wool Rug", 4),
    (r"Comforter|Duvet", 4), (r"Espresso Machine|Pod Machine|Coffee Maker", 5), (r"Burr Grinder", 6), (r"Gooseneck Kettle", 5),
    (r"Stand Mixer|Hand Mixer", 7), (r"Blender", 4), (r"Air Fryer|Convection Oven", 5), (r"Microwave, ", 7),
    (r"Refrigerator", 8), (r"Pressure Cooker|Rice Cooker", 6), (r"Cookware Set|Pans Set", 6), (r"Knife Block", 8),
    (r"(?<!Shop )Vacuum\b", 5), (r"Air Purifier (?!Rep)", 5), (r"Charcoal Grill|Gas Grill|Smoker|Griddle", 6), (r"Mower", 8),
    (r"Leaf Blower", 8), (r"Drill", 6), (r"Miter Saw", 10), (r"Ladder", 10), (r"Tool Kit|Starter Kit, 39", 8),
    (r"Trolley Jack", 10), (r"Dash Cam", 5), (r"Jump Starter", 6), (r"Tire Inflator", 6), (r"Stroller", 3),
    (r"Car Seat", 3), (r"Crib(?! Mattress)|Bassinet", 4), (r"Baby Monitor", 4), (r"High Chair", 4), (r"Breast Pump", 3),
    (r"Bike,|Bike with|Commuter Bike", 5), (r"Indoor Trainer|Treadmill|Rowing Machine", 7), (r"Reformer", 7),
    (r"Tent\b", 6), (r"Sleeping Bag", 6), (r"Hiking Boots", 2.5), (r"Suitcase|Carry-On", 5), (r"(?<!Security )Camera, |Mirrorless Camera", 5),
    (r"Digital Piano|Portable Keyboard", 8), (r"Guitar(?!.*Strings)", 6), (r"Toothbrush|Water Flosser", 3),
    (r"Shaver|Beard Trimmer", 4), (r"Hair Dryer|Multi-Styler|Flat Iron", 4), (r"(?<!Dog )Coat\b|Parka|Padded Jacket", 1.5),
    (r"Two-Piece Suit|Suit Jacket|Mohair Suit|Tuxedo", 4), (r"Rollator|Walking Cane", 5), (r"Sewing Machine|Die-Cutting", 8), (r"Club Set", 8),
    (r"Rangefinder", 6), (r"Christmas Tree", 8), (r"Litter Box", 4), (r"Cat Tree", 4), (r"Dog Bed|Pet Bed", 2),
    (r"Tracking Collar", 3), (r"Aquarium|Nano Tank", 6), (r"School Backpack|Daypack", 1.5), (r"Wall Mirror", 6),
)]  # fmt: skip


def thing(title: str) -> tuple[int, float] | None:
    """(which of them, days it lasts)"""
    return next(((i, 365 * years) for i, (words, years) in enumerate(THINGS) if words.search(title)), None)
