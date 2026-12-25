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
