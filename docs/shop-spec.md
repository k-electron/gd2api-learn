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
4. Derived numbers (`product_stats`, `customer_stats`) must be computed by `view.py` from the store database.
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

`source/personas_*.jsonl`, 300 people:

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

`source/catalogue.jsonl`, `catalogue_more.jsonl` and `catalogue_versions.jsonl`, 905 products in 10 categories:

```json
{"store": {<store product record>},
 "hidden": {"tags": {"running": 1.0}, "child_age": null, "defect_rate": 0.02,
            "fit_bias": -1, "consumable_days": null, "giftable": 0.3}}
```
`fit_bias`: -1 runs small, 0 true, 1 runs large. `consumable_days`: typical days until rebought.
`source.py` merges and checks all files. A bad record stops the build and is named; so does a person without traits.

## Temperament and means (`source/traits*.jsonl`, one line per persona, hidden)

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
| `orders_per_year` | how often they buy in the long run (2 to 80); the pace varies, see *Pace over the years* |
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
above 0.3. There is no cap on the ledger, so that heavy buyers look like heavy buyers.

Persona questions gain `affluence` (low, middle, high; from `wealth`) and `bargain_hunter` (`thrift`
at 0.6 or more).

## Product track record (added)

A real store has every customer's sales, uneven by product age: a long record for old products, almost none
for new ones.

**Catalogue.** `source/catalogue_versions.jsonl` adds products, in the catalogue's format, so that about
80 products launch between 2025-07 and 2026-12, and 60 products replace an earlier generation. A line
`{"update": sku, "discontinued_on": date}` withdraws a product that is listed in another file.
`products` gains `predecessor_sku` (null or the SKU this one replaces) and `discontinued_on` (or null);
a listing may say "2nd Gen", "V3" or a model year. Hidden quality changes between generations in every
direction: fault fixed, new fault, sizing changed, no change.

**Background sales.** `store/product_months.jsonl`: `sku, month, units_sold, units_returned,
reasons{}`, covering all other customers of the store, who are not simulated one by one. Units follow
popularity (heavy-tailed), launch ramp-up, season and discontinuation. Returns are drawn from the
product's true return probability for an average customer. They are booked in the month of the *sale*
but only once they have happened, so `returned_by_month{}` records when each batch came back, and
recent months are incomplete, as in life.

**In the request**, `product_stats` is computed by `view.py` from full calendar months before `as_of`,
adding up the background sales and our own customers' orders:
- `this_product`: days since launch, units sold, units rated and returned over its lifetime, the same for
  the latest 3 rated months, and the top 3 return reasons. A month is rated once the month after it is over;
  sales from newer months are counted apart, in `too_recent_to_rate`. Reasons carry no return date, so they
  come only from months that can see no more returns. With no sales yet it says 0 units; a rate appears
  from 30 rated units up, never an estimate.
- `earlier_version`, if there is one: the same figures for the previous generation.
- `subcategory` and `category`: number of products launched so far, units rated and returned, how many
  products have a rate, and from 5 such products up the 10th, 50th and 90th percentile of their rates.

Successors, withdrawals and launches after `as_of` are neither shown nor counted.

**Checkouts by product age** at `as_of`: at least 20% `launch` (under 60 days old, or under 30 units sold in full
months before), about 25-30% `young` (up to a year), the rest `established`, spread over all kinds. At least 60
are of a product with a predecessor.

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

The 300 customers should resemble US adults in outline.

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

Each person has 3 checkouts, 900 in all: one atypical where a match exists, two others.
About 4,500 requests in all, under the 8,000 daily cap.

## Pace over the years

The store keeps **every** order, up to several hundred per person. A request lists only the latest ones (see *What
the model is asked*). Tenure counts all orders; `hinted` is judged on the listed ones.

`orders_per_year` is a long-run average. The pace in a month is that average times:

- **Drift**: a multiplier that wanders from quarter to quarter and holds for a year or two. Its strength comes from
  `burst`, `novelty`, `impulsive` and a personal draw. Some people stay steady; others order 3-5x as much in
  their busiest year as in their quietest, a few more than that.
- **Events**: the first four months after a move, first home, baby, pet, hobby or course are busier. `job_loss` and
  `income_down` slow the pace until `new_job` or `income_up`, at most three years. `new_baby` and `first_home` raise
  it for about a year and a half. `marriage` can shift buying to or from the account for good.
- **Breaks**: some accounts over two years old stop for 6-18 months, and some of those never get back to
  their old pace. A few fade for good. Others begin with little more than a trial order and pick up later. In all, 10-15%
  of old accounts have a gap of half a year or more that cost at least four orders.

Within the month's pace, `burst` sets how uneven the gaps between orders are, and the season how busy the shop is.
**Tastes drift too**: the emphasis among a person's interests shifts over half-years, more with `novelty`. It moves
what they buy, never what suits them: affinity and `atypical` depend on the backstory and timeline only.

## Seasons and sale events

*Planned; being built.* Each category has its own year. Reference points, by our judgement and not from data:

| | When | What happens |
|---|---|---|
| Black Friday to Cyber Monday | Thanksgiving week to the Monday after | the year's peak: electronics about 5-8x a normal week, home, toys and beauty 3-4x, clothing 2-3x, groceries and pet food almost flat; deeper and more frequent discounts |
| December | until about the 20th | gifts, toys, festive goods; falls off sharply after |
| January | | few orders, many returns (gifts, regretted deals); fitness and storage up |
| Mid-July sale | one week | a smaller version of Black Friday |
| Back to school | August to early September | school, dorm, children's clothes, laptops |
| Spring and summer | | garden, outdoor, cooling; heating and coats in autumn |

People respond differently: thrifty buyers wait for the sales, impulsive ones pick up things they had not
planned, others ignore them. Background sales follow the same calendar. A deal bought in sale week is
ordinary behaviour: it is atypical only if it does not fit the person.

## Store records (JSONL in `store/`, exactly these fields)

- **products**: `sku, title, brand, category, subcategory, price, listed_on, attributes{}, predecessor_sku,
  discontinued_on`. SKU is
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
- **product_months**: `sku, month, units_sold, units_returned, reasons{}, returned_by_month{}`. Months are
  `YYYY-MM`. Reasons and returns by month both add up to `units_returned`, and returns arrive within two
  calendar months of the sale.

## Simulation

Clock runs 2021-01 to 2026-12. Each person has one `as_of` in 2026-09-01..2026-12-15. Tenure at `as_of`: about
25% new (1-3 orders), 35% medium (4-15), 40% established (16+). Demand follows interests at that date, children's
ages, pets, partner, means, season, launches and withdrawals, and rebuying of consumables. Around 15% of ordered
lines are returned overall. The same source always gives the same files.

**The true return probability** is a logistic function. The strengths are assumptions, in one table
(`RETURN_ODDS` in `simulate.py`). Everything that can raise the odds, with its `cause` in truth where it has one:

| What | `cause` |
|---|---|
| category base rate, the person's `return_habit`; consumables come back less | none |
| product's defect rate | `defect` |
| how far the listing oversells the product: one hidden draw per product, 0.3 SD in log-odds | `listing` |
| steps between the size that arrives (`fit_bias` included) and the size that fits | `misfit` |
| price above what this person spends without a second thought | `price` |
| a gift | `gift` |
| **out of character**: raises the odds, never decides alone | `out_of_character` |
| second size or runner-up, ordered to compare (ledger only, never a checkout) | `spare` |

`cause` names the strongest of these, or `other` if none adds 0.3 to the log-odds. It is given for kept items
too. The listing term is our judgement: without it, return rates within a subcategory were implausibly alike; no
real data backs its size.

**Checkouts**, 3 per person, all at `as_of`:

| kind | atypical? | about | meaning |
|---|---|---|---|
| `typical` | no | 43% | fits the person now |
| `progression` | no | 9% | first purchase of a kind, but it follows from their story, and the listed orders hold at least two hints from the last 30 months |
| `gift` | no* | 10% | unlike the person, bought for someone else. Gift option set about 60% of the time, and never on anything else |
| `size_slip` | no | 5% | a usual sort of item, in a size unlike the one that the listed orders show they keep |
| `atypical` | **yes** | 33% | does not fit the person or anyone they buy for |

\* Labelled separately and left out of the atypical score, because "out of character" is arguable.
New customers get fewer kinds, as their ledger allows. Every `atypical` checkout copies product, price, quantity
and delivery from a `typical` or `progression` checkout of another person of the same tenure (`pair_id`), so the
order alone cannot separate the two. Only the size may differ. What is atypical is decided by the
persona; the ledger can only rule out a product family already bought.

`hidden/truth.jsonl`, one line per checkout:

- `checkout_id, persona_id, kind, atypical, tenure`, and `pair_id` (null without a twin).
- `p_return, returned, cause`: the true chance, one random draw with it, and the main cause.
- `weight`: makes the case mix match how often each kind happens in the simulated orders; use it for calibration.
- `product_age` (`launch|young|established`), `has_predecessor`.
- `hinted`: the listed orders hold something that speaks for this product: its subcategory, a strong interest it
  shares, or things for a child who is now the right age. Without that, even a fitting order looks odd to the store.
- `breaks_type`: this person was written to defy the obvious stereotype.
- `facts{}` at `as_of`: `gender, age_band (18-29|30-44|45-59|60+), child_under_5, child_5_to_12, teen, has_dog,
  has_cat, recent_event` (latest timeline event within 12 months, or `none`), `affluence, bargain_hunter`.

## What the model is asked

Seven conditions. The first four form a 2x2: ledger or not, track record or not.

| condition | ledger | product and category track record | customer figures | asked about |
|---|---|---|---|---|
| `no_history` | | | | every checkout |
| `product_only` | | yes | | every checkout |
| `raw` | yes | | | every checkout |
| `full` | yes | yes | yes | every checkout |
| `raw_stats` | yes | | yes | the first 300 checkouts |
| `raw_xml` | yes (XML) | | | the same 300 |
| `persona` | yes | | | every person, once |

Requests come in one fixed order, scrambled by hashed ID and dealt one checkout per person before anyone's second,
so the first N are a fair mix and the 300 hold one per person.

**What a request holds.** Every request has `today`. All but `persona` have `new_order`: the listing, price,
discount, size, gift option, shipping, and the title of the version it replaces, if any. The rest depends on
the condition:

| key | content |
|---|---|
| `product_stats` | the track record described under *Product track record* |
| `customer` | the customer record without its ID |
| `order_history` | the ledger, oldest first. Lines holding an earlier version of the new product are marked. Usual values (quantity 1, no discount, no gift option, shipped home) are left out, and so are sizes on offer and attributes that repeat the title |
| `earlier_orders` | only when the ledger is too long to list: number of orders and lines before the window, and the date of the first. No return figures |
| `customer_stats` | the customer's lines, returns and return rate overall, in this category and in this subcategory, days since the last order, sizes kept and returned, the price against what they usually pay, and whether they bought an earlier version |

**The 100-line window.** `order_history` lists the most recent orders that fit in 100 lines
(`VISIBLE_LINES`), whole orders only, stopping at the first that does not fit. `customer_stats` covers the
whole ledger, as a shop's own figures would. So an earlier version bought before the window shows in
`full` and `raw_stats` only. No request may exceed 20,000 estimated tokens.

Checkout questions: `returned` (noul), `return_risk` (score, 5 levels), `atypical` (noul).
`atypical` is asked only where the ledger is given. Persona questions: one per fact above, plus
`affluence` and `bargain_hunter`. The instructions name only keys that the request holds.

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
