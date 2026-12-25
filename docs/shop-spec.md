# Shop simulation: spec

**Question.** Given only what a general online store records, can `gemini-decision-2` tell that a new
order is out of character for a customer, and that it is likely to be returned?

**Method.** Simulate people with full lives. Let them shop. Keep what the store would record. Ask the
model about a new order. Score against what the simulator knows.

## The wall

| Side | Directory | Contains |
|---|---|---|
| Source | `data/shop/source/` | hand-written personas and catalogue, including hidden product facts |
| Hidden | `data/shop/hidden/` | truth: case kind, true return probability, outcome, persona facts at `as_of` |
| Store | `data/shop/store/` | the store's own database. **The only side prompts may be built from** |

1. `gd2/shop/view.py` (store database -> API input) reads `store/` only. It must work with `source/`
   and `hidden/` deleted, and must not import `simulate.py` or `source.py`.
2. Store records carry only the fields listed below. Unknown fields are an error, not a warning.
3. Nothing after a case's `as_of` moment may appear, including returns that have not happened yet and
   store-wide statistics that include later events.
4. Derived numbers ("stats") must be computed by `view.py` from the store database.
5. IDs are opaque: no order, prefix or numbering that hints at persona, case kind or label.
6. Test orders are **not** in `orders.jsonl`; they are in `store/checkouts.jsonl` (an order being
   placed, which the store does see). Case kind and labels live only in `hidden/truth.jsonl`.

## Vocabulary (shared by personas, catalogue and simulator)

Interest tags: `cooking baking coffee tea barbecue snacks gardening diy home_decor furniture bedding
cleaning kitchen_appliances audio gaming computing phone smart_home photography tv running cycling yoga
strength hiking swimming team_sports fishing golf skincare makeup haircare shaving fragrance vitamins
mobility womenswear menswear formalwear outerwear workwear jewellery fiction nonfiction business_books
crafts painting music_making board_games puzzles stationery home_office travel car dog cat fish_tank
bird party religious_festive`

Life events (`timeline[].event`): `new_baby pregnancy_loss moved_home first_home new_job job_loss
retirement marriage divorce bereavement new_pet pet_died new_hobby dropped_hobby injury_or_illness
started_studies child_left_home became_carer income_up income_down`

Child-related demand is not a tag. It is derived from household birth dates: products carry
`child_age` in years (`-0.5` to `0` means pregnancy and newborn preparation).

## Source records (JSONL, one object per line)

`source/personas_*.jsonl`, 150 people in three files of 50:

```json
{"id": "p001", "backstory": "2-4 sentences, concrete, includes how life changed since 2021",
 "gender": "woman|man|nonbinary", "born": "1988-04",
 "household": [{"relation": "partner|child|parent|housemate|grandchild_visiting", "born": "2022-09"}],
 "region": "one of: Northeast Southeast Midwest Southwest West", "setting": "urban|suburban|rural",
 "income": 1, "sizes": {"top": "M", "bottom": "M", "shoe": 39},
 "clothing": {"womenswear": 0.9, "menswear": 0.1},
 "interests": {"cooking": 0.8, "dog": 0.6}, "pets": ["dog"],
 "timeline": [{"when": "2023-05", "event": "new_hobby", "note": "takes up trail running",
               "interests": {"running": 0.9, "yoga": 0.2}}],
 "orders_per_year": 14, "account_opened": "2021-06", "return_habit": 0.3, "impulsive": 0.4,
 "gift_giver": 0.5, "breaks_type": "null, or how this person defies the obvious stereotype"}
```
`income` is 1-5. Weights and habits are 0-1. `timeline[].interests` sets new weights from that month on
(0 removes one). `account_opened` is between 2021-01 and 2026-11.

`source/catalogue.jsonl`, about 450 products in 10 categories:

```json
{"store": {<store product record>},
 "hidden": {"tags": {"running": 1.0}, "child_age": null, "defect_rate": 0.02,
            "fit_bias": -1, "consumable_days": null, "giftable": 0.3}}
```
`fit_bias`: -1 runs small, 0 true, 1 runs large. `consumable_days`: typical days until rebought.

## Temperament and means (`source/traits.jsonl`, one line per persona, hidden)

Added after measuring that the first build was too uniform: half of all customers placed 6-11 orders a
year, 43% had the middle income, and impulsiveness and return habit moved together (r = 0.69).
Values here override the same fields in the persona files.

```json
{"id": "p001", "orders_per_year": 9, "income": 3, "wealth": 2, "standing": "working|middle|upper_middle|upper",
 "return_habit": 0.3, "impulsive": 0.4, "gift_giver": 0.5,
 "thrift": 0.7, "status": 0.1, "brand_loyal": 0.6, "novelty": 0.2, "indecisive": 0.1,
 "bulk": 0.5, "burst": 0.3, "why": "one line tying these to the backstory"}
```

| Trait | What it changes in the ledger |
|---|---|
| `orders_per_year` | how often they buy (2 to 80) |
| `income`, `wealth` (1-5) | price level they reach for. They can differ: asset-rich pensioner, high earner in debt |
| `standing` | taste and category mix, not price alone |
| `thrift` | waits for discounts, picks the cheaper of similar items, whatever the income |
| `status` | picks premium brands and prices, whatever the income |
| `brand_loyal` | returns to brands already bought and kept |
| `novelty` | tries new subcategories: a genuine first purchase, in character for them |
| `indecisive` | orders two sizes or two similar items and sends one back |
| `return_habit` | sends things back when unsure. A low value means keeping even bad buys |
| `impulsive` | out-of-character lines |
| `bulk` | larger baskets and quantities |
| `burst` | clusters of orders with long gaps, against a steady rhythm |

**People must differ within a demographic.** In every age-and-household group of 8 or more, orders per
year span at least 5x, income covers at least 3 levels, and every trait has a standard deviation of
at least 0.2. No two traits correlate above 0.4 across everyone, nor any trait with age or gender
above 0.3. The ledger cap is 100 lines, so that heavy buyers look like heavy buyers.

Persona questions gain `affluence` (low, middle, high; from `wealth`) and `bargain_hunter` (`thrift`
at 0.6 or more).

## Product track record (added)

The first build knew each product only through our 150 customers: a median of 6 sales each, and nothing
launched in 2026. A real store has every customer's sales, uneven by product age.

**Catalogue.** `source/catalogue_versions.jsonl` adds products, in the catalogue's format, so that about
60 products launch between 2025-07 and 2026-12, and about 45 families have 2 or 3 generations.
`products` gains `predecessor_sku` (null or the SKU this one replaces) and `discontinued_on` (or null);
a listing may say "2nd Gen", "V3" or a model year. Hidden quality changes between generations in every
direction: fault fixed, new fault, sizing changed, no change.

**Background sales.** `store/product_months.jsonl`: `sku, month, units_sold, units_returned,
reasons{}`, covering all other customers of the store, who are not simulated one by one. Units follow
popularity (heavy-tailed), launch ramp-up, season and discontinuation. Returns are drawn from the
product's true return probability for an average customer. They are booked in the month of the *sale*
but only once they have happened, so `returned_by_month{}` records when each batch came back, and
recent months are incomplete, as in life.

**In the request**, `product_stats` is computed by `view.py` from full months before `as_of`:
- this product: days since launch, units sold, return rate with counts, top reasons, last 90 days
  against lifetime. Months too recent for returns to have arrived are left out of rates and counted
  separately. With no sales yet, it says so; no rate is invented.
- previous generation, if any: the same figures, and that it is the previous version.
- subcategory and category: number of products, units, return rate, and the spread of rates across
  products (10th, 50th and 90th percentile), so that one product can be placed.

**Checkouts by product age** at `as_of`: at least 20% `launch` (under 60 days or under 30 units), 30%
`young` (up to a year), the rest `established`, spread over all kinds; at least 60 checkouts are of a
product with a predecessor. Truth gains `product_age` and `has_predecessor`. Atypical pairs share a
SKU, so product stats cannot separate them.

**Conditions**, replacing the earlier table. The first four form a 2x2: history or not, track record or not.

| condition | ledger | product and category track record | customer figures | n |
|---|---|---|---|---|
| `no_history` | | | | 750 |
| `product_only` | | yes | | 750 |
| `raw` | yes | | | 750 |
| `full` | yes | yes | yes | 750 |
| `raw_stats` | yes | | yes | 250 |
| `raw_xml` | yes (XML) | | | 250 |
| `persona` | yes | | | 150 |

Baselines gain: this product's own rate; that rate shrunk towards its predecessor, then subcategory;
and the regression with these as features.

## Likelihood against what happened

`returned.noul` is a probability; the outcome is yes or no. One order cannot show whether "20%" was
right, so the report compares them in groups, and always in three columns: what the model said, the
true odds, and what happened.

1. Buckets of predicted likelihood: how many orders, mean prediction, mean true odds, share returned.
2. Predictions for orders that came back against orders that were kept: medians, quartiles, overlap.
3. If the store acted on the riskiest 5%, 10% and 20%: share of all returns caught, false alarms.
4. The same by product age, and for products with a predecessor.
5. Ten single orders, picked by a fixed rule and not by hand: input summary, prediction, true odds, outcome.

## Population (300 people)

Counts here replace the 150 people, 750 checkouts and 493 products mentioned elsewhere. The aim is
that the 300 customers resemble US adults in outline. The first 150 did not: too few under 25 and over
65, too few pet owners (29%), too few in the South.

| | target for all 300 | basis |
|---|---|---|
| Region | Northeast 17%, Midwest 20%, Southeast 29%, Southwest 13%, West 21% | 2024 regional shares (Pew, Census: South 39%, West 24%); the split of South and West into our five regions is ours |
| Age | 18-24 12%, 25-34 17%, 35-44 17%, 45-54 15%, 55-64 16%, 65-74 13%, 75+ 10% | 65+ is sourced (18.0% of everyone, 21.5% are children, so about 23% of adults; Census 2024). The other bands are approximations from memory, not checked |
| Children under 18 at home | 25% | 64% family households x 39% of families (Census 2024) |
| Any pet / a dog | 58% / 40% | 58.6% / 42.6% of households (AVMA 2025) |
| Lives with a partner | about 53% | 47% married couples (Census 2025) plus a guess for unmarried ones |
| Rural / urban / suburban | 16% / 31% / 53% | rural 14-17% by definition used (USDA, Census); the rest is an approximation |

**Not representative, on purpose or for want of data:** the share of new customers and of odd orders
(set by the test design), personalities, incomes, order counts and tastes (written by an AI, no
survey behind them). For scale: retailers expected 19.3% of 2025 online sales to be returned (NRF),
by value; we use about 15% of order lines.

Files: `personas_{d,e,f}.jsonl` (p151-p300), `traits_2.jsonl`, `catalogue_more.jsonl`; about 900
products in all. Each person has 3 checkouts (about 900): one atypical where a match exists, two others.
Conditions: `no_history`, `product_only`, `raw`, `full` on all checkouts; `raw_stats`, `raw_xml` on the
same 300 checkouts; `persona` once per person. About 4,500 requests, under the 8,000 daily cap.

## Pace over the years, and the 100-line window

Overrides the line cap mentioned elsewhere. The store keeps **every** order. A request shows the most
recent orders up to 100 lines, plus a count of earlier ones; `hinted` is judged on what is shown.

People also change. `orders_per_year` is a long-run average: each person's pace drifts over quarters and
years, steadily for some, 3-5x between the busiest and quietest year for others. Some lapse for 6-18
months and return, some fade, some start slowly and become heavy buyers. Lasting life events have
lasting effects. The emphasis among a person's interests shifts as well.

Each product also has a hidden listing-accuracy term (0.3 SD in log-odds, return cause `listing`).
Without it, return rates within a subcategory were implausibly alike. This is our judgement; no real
data backs the size.

## Store records (JSONL in `store/`, exactly these fields)

- **products**: `sku, title, brand, category, subcategory, price, listed_on, attributes{}`. SKU is
  `DEPT-SUBC-BRND-NNNN`, e.g. `SPRT-RUNN-VELO-0142`; an ordered variant adds size or colour,
  `SPRT-RUNN-VELO-0142-39`. Attributes are what a listing shows (`department`, `sizes`, `colour`,
  `material`, `age_range`, `pack_size`...). Brands are invented.
- **customers**: `customer_id, account_opened, region, loyalty_tier, marketing_opt_in`.
  No name, age, gender, household or address.
- **orders**: `order_id, customer_id, ordered_at, gift_option, ship_to ("home"|"other"),
  lines[{line_id, sku, size, qty, unit_price, discount_pct}]`.
- **returns**: `order_id, line_id, returned_at, reason`; reason is one of
  `too_small too_large defective not_as_described changed_mind arrived_late no_reason_given`.
- **checkouts**: `checkout_id, customer_id, as_of, gift_option, ship_to, line{sku, size, qty,
  unit_price, discount_pct}`. One line each.

## Simulation

Clock runs 2021-01 to 2026-12. Each person has one `as_of` in 2026-09-01..2026-12-15. Tenure at
`as_of`: about 25% new (1-3 orders), 35% medium (4-15), 40% established (16+). At most 100 order lines
per person. Demand follows interests at that date, children's ages, pets, income, season, and rebuying
of consumables. Around 15% of ordered lines are returned overall.

True return probability is a logistic function of: category base rate, the person's `return_habit`,
product defect rate and fit bias, size unlike the person's true size, price high for this person,
gift, **and being out of character**. Out of character raises the odds; it never decides alone.
Coefficients sit in one table in `simulate.py`, with a comment saying they are assumptions.

**Checkouts**, 5 per person (750), all at `as_of`:

| kind | atypical? | meaning |
|---|---|---|
| `typical` | no | fits the person now |
| `progression` | no | first purchase of a kind, but it follows from their story, and the ledger holds earlier hints |
| `gift` | no* | unlike the person, bought for someone else. Gift option set about 60% of the time |
| `size_slip` | no | a usual sort of item, in a size unlike what they keep |
| `atypical` | **yes** | does not fit the person or anyone they buy for |

\* Labelled separately and left out of the atypical score, because "out of character" is arguable.
A `progression` case is only used where the ledger holds at least two earlier hints; otherwise use
another kind. New customers get fewer kinds, as their ledger allows. Every `atypical` checkout shares
its SKU with a `typical` or `progression` checkout of another person of similar tenure
(`pair_id` in truth), so product-only knowledge cannot separate the two.

`hidden/truth.jsonl`: `checkout_id, persona_id, kind, atypical, p_return, returned, cause, pair_id,
tenure, weight, facts{}`. `weight` makes the case mix match how often each kind happens in the
simulated orders; use it for calibration. `facts` at `as_of`: `gender, age_band
(18-29|30-44|45-59|60+), child_under_5, child_5_to_12, teen, has_dog, has_cat, recent_event`
(latest timeline event within 12 months, or `none`).

## What the model is asked

Conditions: see the table under *Product track record*. All use the same checkouts.

Checkout questions: `returned` (noul), `return_risk` (score, 5 levels), `atypical` (noul).
Persona questions: one per fact above. `atypical` is asked only where the
ledger is given.

`Item.expected` stays empty and `Item.meta` holds only `checkout_id` / `customer_id` and `condition`.
Scoring joins truth afterwards.

## Yardsticks

- **Ceiling:** the simulator's `p_return`. It uses hidden facts, so no one with store data can reach it.
- **Baselines from store data only:** store-wide rate; category rate; customer's own smoothed rate;
  logistic regression trained on the store's past orders and returns before each `as_of`.
- **Pairs:** same SKU, one fitting customer and one not. How often does the model rate the unfitting
  one higher? 50% is guessing.

## What this can and cannot show

It can show whether the model picks up patterns in a purchase ledger that we put there. It cannot show
accuracy on real returns: the return rules are ours. Personas were written by an AI, so they may be more
stereotyped, and easier to guess, than real people.
