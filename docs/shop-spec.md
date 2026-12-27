# Shop simulation: spec

Given only what a general online store records, can `gemini-decision-2` tell that a new order is out of
character for a customer, and that it is likely to be returned? To find out, we simulate people with full lives, let
them shop and keep what the store would record. Then we ask the model about a new order and score its answers against
what the simulator knows.

## The wall

| Side | Directory | Contains |
|---|---|---|
| Source | `data/shop/source/` | personas written one by one by an AI, and the catalogue, including hidden product facts |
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
| `orders_per_year` | how often they buy in the long run (2 to 76); the pace varies, see *Pace over the years* |
| `income`, `wealth` (1-5) | price level they reach for. They can differ: asset-rich pensioner, high earner in debt |
| `standing` | taste and category mix, not price alone |
| `thrift` | waits for sales and discounts, stocks up in them, picks the cheaper of similar items, whatever the income |
| `status` | picks premium brands and prices, whatever the income |
| `brand_loyal` | returns to brands already bought and kept |
| `novelty` | tries new subcategories: a genuine first purchase, in character for them |
| `indecisive` | orders two sizes or two similar items and sends one back |
| `return_habit` | sends things back when unsure. A low value means keeping even bad buys |
| `impulsive` | out-of-character lines, more of them in sales |
| `bulk` | larger baskets and quantities |
| `burst` | clusters of orders with long gaps, against a steady rhythm |

**People differ within a demographic.** In every age-and-household group of 8 or more, orders per
year span at least 13x and income covers at least 4 levels. Most traits have a standard deviation of 0.2 or
more in each group; the narrowest group, 18-29 with a partner (10 people), goes down to 0.1. No two traits correlate above 0.4 across everyone, nor any trait with age or gender
above 0.3. There is no cap on the ledger, so that heavy buyers look like heavy buyers.

Persona questions gain `affluence` (low, middle, high; from `wealth`) and `bargain_hunter` (`thrift`
at 0.6 or more).

## Product track record (added)

A real store has every customer's sales, with a long record for old products and almost none for new ones.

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
recent months are incomplete, as in a real store.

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

**Checkouts by product age** at `as_of`: about 14% `launch` (under 60 days old, or under 30 units sold in full
months before), 12% `young` (up to a year), the rest `established`, spread over all kinds. At least 60
are of a product with a predecessor. The first aim was 20% and 25-30%, but that would have broken the cap of 6 checkouts per
product and let product age give away the answer, because over half of the recent products are broadly usable, so
nobody could be out of character with them. The others go into pairs first, up to the cap; typical checkouts left
without a twin then change to a recent product where one suits the person.

Recent products are far more frequent here than in the store (about 6% of its order lines), and more so among typical
checkouts (36%) than among atypical (19%) or gifts (5%). The two sides of a pair always have the same product age. Over
all checkouts, age and units sold tell atypical from the rest hardly better than chance (AUROC 0.54-0.55), and with
`weight` product age is equally rare in every kind.

The simple methods use the same record; see *Yardsticks*.

## Likelihood against what happened

`returned.noul` is a probability; the outcome is yes or no. One order cannot show whether "20%" was
right, so the report compares them in groups, and always in three columns: what the model said, the
true odds, and what happened.

1. Eight ranges of likelihood (edges 5, 10, 20, 30, 40, 60 and 80%): how many orders, mean likelihood, mean true
   odds, share returned. In detail for the leading condition, `full` if it was run, and side by side for the 2x2.
2. Likelihoods of orders that came back against orders that were kept: medians, quartiles, overlap. The same for
   the true odds, because luck makes some overlap unavoidable.
3. If the store acted on the riskiest 5%, 10% and 20%: share of all returns caught, false alarms, and what the
   regression and the true odds would catch.
4. The same three columns by product age, and for products with and without a predecessor.
5. Ten single orders, picked by a fixed rule and not by hand: input summary, prediction, true odds, outcome.

Rates and averages are weighted by `weight`, so each kind of order counts as often as it does in the store.

`score.py` writes `report.md` to read and `report.json` to chart from the same computation, so they cannot
disagree. The JSON repeats every table of the report with raw numbers, and adds what only charts need:
histograms, the share of returns caught at every percent from 1 to 100, and one row per checkout without any ID.
Its keys are listed at the top of [`score.py`](../gd2/shop/score.py). In a mock run both files say MOCK.

**The comparison with a GBM** (G1 and G2 in [shop-goals.md](shop-goals.md), "An extra test") was added after the first results
were known. That is why it has its own section in the report and its own key `gbm` in the JSON, and why the seven verdicts do not change.

- **Command:** `gd2 shop report --run-dir runs/<run> --past-run runs/<run on past purchases>`. Once that has worked,
  `past_run.json` in the run's folder remembers the second folder, and later reports include the comparison by themselves.
- **Blind until the past run is finished.** Until then the report says in one line what it is waiting for, shows no figure of any
  GBM and does not read its estimates. The same holds while the run itself is unfinished, when `gbm.json` was built from another
  store, and for a live past run that was started with `--limit`. An unfinished past run is not remembered: give it again.
- **Mock and live do not mix**, and both runs must be of the same model. In a mock report the GBM's estimates are shuffled among the test orders,
  because the real ones on the real orders would give the answer away.
- **What it adds:** `gbm`, `gbm_control` and `gbm_google` as sources in the table of all measures, in `scores` and as columns of
  `checkouts`. In the JSON, `gbm` and `gbm_google` are also in `calibration`, `distributions`, `caught` and `splits`. The section compares them with `full` and with the regression on the same orders, in all and for out-of-character orders,
  new customers and new products, and shows how much likelier each source rates a return for the unfitting customer of a pair.
  It also gives the learned weights and how the GBM did on past purchases.
- **Only for charts:** the key `contest` (null while waiting) sets the regression, Google, the GBM, GBM + Google and the true odds side by side on
  the same orders, with the definitions and intervals used everywhere else, and gives the differences between any two of the four: `groups` for all orders, by fit, by how much the customer has
  bought, by how long the product has been on sale, and for each category with 30 test orders or more; `odds_bands` for what each says on
  average about orders of low to high true odds, every test order counting equally. It decides nothing. With so many groups, some
  differences look clear by luck.
- **Marks** are those of the plan. As for the other questions, one can hold up only if the model (for G2, GBM + Google) is also clearly
  better than guessing. Past purchases without all three answers are left out and counted.
- **Outcome:** both undecided. The numbers are in [shop-goals.md](shop-goals.md#outcome-2026-12-26).

**Unfinished runs.** Both files can be written at any moment. Until the run is finished they say PROVISIONAL, give the
number of requests answered and planned (`progress` in the JSON), and mark every verdict provisional: it can still
flip, and only the finished run counts. Scores then cover only the checkouts that every return condition of the run
has answered, so all rows compare the same orders. With fewer than 30 of them, each section says that there is too
little data.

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
by value; here it is about 14% of order lines.

Each person has 3 checkouts, 900 in all: one atypical where a match exists (it does for 297 people), two others.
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

Within the month's pace, `burst` sets how uneven the gaps between orders are, and the calendar of the next section
which days are busy.
**Tastes drift too**: the emphasis among a person's interests shifts over half-years, more with `novelty`. It moves
what they buy, never what suits them: affinity and `atypical` depend on the backstory and timeline only.

## Seasons and sale events

Each kind of product has its own year: `seasons.py` gives demand per day by category, subcategory or words in
the title; snow shovels, sunscreen, Christmas trees, prayer rugs and other goods with a year of their own have their own calendar. The simulated people and the background sales use the same calendars. All
sizes are our judgement, not from data. Sale events fall on the real dates of each year.

| | When | What happens |
|---|---|---|
| Black Friday to Cyber Monday | Monday of Thanksgiving week to the Monday after | the year's peak. Demand against an ordinary day: electronics about 7x, home, beauty and toys 4x, clothing 3x, groceries and pet food almost flat |
| December | until the 20th | gifts, toys, fragrance, festive goods; falls off sharply after |
| January | | few orders. Presents are looked at on Christmas Day and come back after it: most by New Year, the rest until mid-January. Fitness, vitamins and storage up |
| July sale | the week from the Monday on or after the 12th | about a third to a half of Black Friday |
| Back to school | August to early September | school, children's clothes, stationery, computers |
| Spring and summer | | garden, grills, outdoor sports, summer clothes; coats and warm bedding in autumn |

- **The calendars move orders without adding any.** A person's day-by-day rate follows the calendars of what they buy and
  averages 1 over the year, so `orders_per_year` still holds. Things that ran out are rebought at their own pace.
- **People respond differently.** About one in six ignore sales. For the others the response grows with `thrift` and
  `impulsive`. Thrifty people hold back in the 18 days before a sale and stock up in it; impulsive ones add lines and
  whims. Dear things tempt a little more.
- **Offers** in a sale are deeper (15-50% against 5-30%) and more frequent, most of all where demand peaks.
- **Returns** rise a little in sales, but only through the causes under *Simulation* (whims, higher prices, the mix of goods),
  as there is no sale term.
- **Test orders** fall more often on busy days, as real ones do, so about one in six is in Black Friday week. The two
  sides of an atypical pair are in the same season (before the sale, in it, or December), with the same product,
  price and offer. A person's test orders all share one date, so the kinds are spread much alike
  over the seasons. Size slips are few, and only 2 of the 39 fall in the sale.

A deal bought in sale week is ordinary behaviour, and is atypical only if it does not fit the person.

## Store records (JSONL in `store/`, exactly these fields)

- **products**: `sku, title, brand, category, subcategory, price, listed_on, attributes{}, predecessor_sku,
  discontinued_on`. SKU is
  `DEPT-SUBC-BRND-NNNN`, e.g. `SPRT-RUNN-VELO-0142`; a product that comes in sizes adds the ordered size,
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

Clock runs 2021-01 to 2026-12. Each person has one `as_of` in 2026-09-01..2026-12-15, more
often on busy days. Tenure at `as_of`: about
23% new (1-3 orders), 34% medium (4-15), 43% established (16+). Demand follows interests at that date, children's
ages, pets, partner, means, season, launches and withdrawals, and rebuying of consumables. About 14% of ordered
lines are returned overall. The same source always gives the same files.

**The true return probability** is a logistic function. How strongly each cause counts is our assumption, and all of it is
in one table (`RETURN_ODDS` in `simulate.py`). Everything that can raise the odds, with its `cause` in truth where it has one:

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
too. The listing term is our judgement, and no real data backs its size. Without it, return rates within a subcategory were
implausibly alike.

**What suits whom.** Affinity (0-1) compares a product's tags with the person's interests; `typical` needs 0.4,
`atypical` less than 0.1. Beyond the tags (rules in `source.py`):

- **Broadly usable goods** (`broad`: groceries, headphones, printers, pillows, mugs, plain clothes; about half the
  catalogue) are never atypical, whatever they cost. Specialist items of the same kinds are not broad.
- **Children** need some things because of their age (nappies, clothes, school supplies). Others depend on an interest:
  every child has 4 of about 20, drawn once and kept for good, so earlier orders show them. A child's interest also
  explains grown-up goods of that sort.
- **Sports are told apart**: tennis says nothing about soccer cleats.
- **Close interests count as one** when judging what is odd: a quilter's sketchbook, a baker's saucepan.
- **Size and age**: each dog has a size, from the story where a breed is named; pets are young, grown or old, and beds
  have a size. Goods for another size or age are rarely bought, but never called atypical for someone who has such a
  pet: the store cannot know its size.
- **Travel** counts little outside luggage: a neck pillow does not make a trekker.
- **Durable things last** (phones 2.5 years, sofas 8): no second one before that, unless the first was returned, it is a
  gift, or a new version tempts someone who likes novelty.
- **The strongest interest** gets extra weight while a ledger of 3-14 lines shows nothing of it.

**Checkouts**, 3 per person, all at `as_of`:

| kind | atypical? | about | meaning |
|---|---|---|---|
| `typical` | no | 47% | fits the person now |
| `progression` | no | 7% | first purchase of a kind, but it follows from their story, and the listed orders hold at least two hints from the last 30 months |
| `gift` | no* | 9% | unlike the person, bought for someone else. Gift option set about 60% of the time, and never on anything else |
| `size_slip` | no | 4% | a usual sort of item, one size (rarely two) off the one that the listed orders show they keep |
| `atypical` | **yes** | 33% | does not fit the person or anyone they buy for |

\* Labelled separately and left out of the atypical score, because "out of character" is arguable.
New customers get fewer kinds, as their ledger allows. Every `atypical` checkout copies product, price, quantity
and delivery from a `typical` or `progression` checkout of another person of the same tenure (`pair_id`), so the
order alone cannot separate the two. Only the size and the time may differ. What is atypical is decided by the
persona; the ledger can only rule out a product family already bought. No product is used in more than 6 checkouts.
Outside the pairs, a broadly usable product does hint that an order is not atypical.

`hidden/truth.jsonl`, one line per checkout:

- `checkout_id, persona_id, kind, atypical, tenure`, and `pair_id` (null without a twin).
- `p_return, returned, cause`: the true chance, one random draw with it, and the main cause.
- `weight`: makes the case mix match the simulated orders, in how often each kind happens and how old the products are;
  use it for calibration.
- `product_age` (`launch|young|established`), `has_predecessor`.
- `hinted`: the listed orders hold something that speaks for just this product: its subcategory (in the same
  department), a strong interest it shares, or something with the same topic for a child who is now the right age.
  Another sport, faith or animal does not count, and broadly usable goods count for less. Without a hint, even a
  fitting order looks odd to the store. About 7% of the atypical sides of headline pairs have one all the same: a past whim.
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

Each condition lists its requests in one fixed order, scrambled by hashed ID and dealt one checkout per
person before anyone's second, so `--limit N` takes a fair mix and the 300 hold one per person.

**Order of asking.** A run asks everything about one checkout together, and checkouts of the same product together,
which keeps the two halves of a pair close. The products are shuffled with a fixed seed. The questions about a person
come with that person's first dealt checkout. The order uses store data only. So any first part of a run is a fair
sample on average, though a small one can be lopsided, and every condition covers the same checkouts.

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

## Past purchases

`gd2 shop eval --past` asks the `full` request about past purchases, so that a model can learn how to use the answers
(the plan is in [shop-goals.md](shop-goals.md), "An extra test").

- **Which:** order lines from the 365 days before the earliest checkout (2026-09-02T12:06:55) and at least 30 days old by then, so
  that any return is on record: 4,059 lines. A seeded hash of order ID and line ID picks 3,000 and sets the order of
  asking, so any first part of a run is a random sample. Neither returns nor hidden data play a part.
- **What:** each line becomes a checkout at the moment it was ordered (`view.build_past`), worded by the same code as `full`. The
  rules on time are the same too: nothing from that moment or later is shown. So the order itself, its other
  lines and its returns are absent, and `product_stats` ends with the month before.
- **Items:** suite `shop_past`, ID `past-<hash>`. `Item.meta` holds `condition` (`full`) and `order_line`
  (`<order_id>/<line_id>`), which is the `key` of the same line in `baselines.lines_of`. `expected` stays empty.
- **Run folder:** `runs/live-shop-past-<stamp>`, with `"past": true` in `meta.json`, continued with `--run-dir` like any shop
  run. It has no report: `gd2 shop report` and `watch` only say how far it is. `live.items_of` rebuilds its requests.

## Yardsticks

- **Ceiling:** the simulator's `p_return`. It uses hidden facts, so no one with store data can reach it.
- **Simple methods for returns**, from store data only (`baselines.py`):

  | name in the files | what it says |
  |---|---|
  | `store_rate` | the store-wide return rate |
  | `category_rate` | the category's rate |
  | `customer_rate` | the customer's own rate, smoothed |
  | `product_rate` | the product's own rate in rated months; the store-wide rate if it has no rated sales yet |
  | `product_shrunk` | that rate, steadied: with few sales it starts from its predecessor's rate, or else its subcategory's |
  | `logistic` | a logistic regression on the ledger and the order |
  | `logistic_full` | the same, plus the product's track record |

  Store-wide and category rates and both regressions are fitted on the simulated customers' orders before the
  earliest `as_of`; customer and product figures run up to each `as_of`. An order counts as kept after 30 days without a
  return. These methods use the whole ledger, not only the latest 100 lines.
- **Simple rules for "out of character":** `never_bought` (never bought in this category or subcategory) and
  `unusual_share` (how often this customer buys there against how often other shoppers do). The second is *the rule* that
  the model is compared with. Rarely buying a kind of thing is part of what out of character means, which makes it hard to beat.
  Both rules use the whole ledger.
- **Pairs:** same SKU, one fitting customer and one not. How often is the unfitting one rated higher? 50% is
  guessing. A pair is *hinted* if the fitting customer's ledger holds a hint (`hinted`). The **main test**, which decides
  question 5, keeps the hinted pairs in which the unfitting customer's listed orders already hold the product's category,
  because the rule gets about 92% of all hinted pairs right, and about 87% of these. All hinted pairs are shown beside it, with n for both, and
  three groups of all pairs: only the fitting customer has a hint (*clean*), both have one, the fitting customer has none.
  Clean pairs alone would favour the rule, because "no hint" resembles what it measures. Without a hint for the
  fitting customer, no reader of the ledger could be expected to get the pair right.
- **Unpaired orders:** AUROC of atypical against typical and progression orders, overall, by tenure, and by whether the
  subcategory is new to the customer. Here the order alone gives something away, since everyday goods are never the odd order.
  So each of these tables has a row `order_alone`, the figure to read the others against, not 0.50. It is a regression on
  category, subcategory, price, discount, size, quantity and delivery, computed anew for each build. It learns from truth
  labels, so it lives in `score.py`, and is cross-fitted: five folds by customer, with the twins of the judged orders
  left out of the learning. A twin holds the same product with the opposite label, and would teach the wrong answer.
- **Ranking measure, chosen in advance:** rank correlation between likelihood and true odds, which the website calls the ranking score. AUROC, Brier score, skill
  against the store-wide rate, and the average distance to the true odds are reported beside it.
- **Splits:** customer tenure, product age, with or without a predecessor, `breaks_type`. For pairs, a stereotype
  counts as broken if either customer breaks it. Also compared: heavy and light buyers, bargain hunters, affluence.
- **Facts about the person:** judged against always giving the commonest answer.
- **Uncertainty:** 95% intervals that allow for both ties between orders: the same customer and the same product. Whole
  customers are redrawn 1,000 times, and the interval is widened by how much shared products add to the variance
  (two-way clustering). If products matter more, products are redrawn instead. Pairs are tied by either customer or the
  product. Differences are taken within each redraw, so they stay paired. Single facts use the Wilson interval.
  Checked on 400 made-up shops of 900 orders with known truth: 92-96% of the intervals held it. Redrawing customers alone
  fell to 71% when products mattered and occurred up to 6 times, and to 60% when some occurred up to 37 times.
  Redrawing both at once and multiplying the counts held it 96-100% of the time, with intervals about 1.1 to 1.7 times as wide.
  - **Shares near 0% and 100% need more**, because every redraw of 25 right out of 25 is all right again. So the share of
    pairs right, the share of orders that came back, and the differences in questions 5 and 6 get the wider end, on each
    side, of the redraws and a score interval: Wilson for a share, Newcombe for a difference (with the correlation of the
    two when both judge the same pairs). It counts *effective* orders or pairs: fewer when weights are uneven or when those
    of one customer or product turn out alike.
  - Checked by simulation on the real pairs, with 10, 30, 99 and 218 of them, 85% to 100% right, independent or alike:
    redraws alone held the truth as rarely as 18% of the time, the wider interval 94-100%. With 99 pairs or more and up to 85%
    right it is about 5% wider than before. For shares that came back, by range of likelihood: 94% or more, after 49-96%.
- **Verdicts:** the report opens with the seven questions of [shop-goals.md](shop-goals.md), each judged *holds up*,
  *falls short* or *undecided* by the marks set there. Where a mark leaves room, the report says how it was read:
  - A question can hold up only if the model is also clearly better than guessing on the orders in question: a rank
    correlation with the true odds above zero, or more than 50% of pairs right, by the 95% interval. Questions 3
    and 4 check this in the setting with more information, question 6 on the pairs where a stereotype is broken,
    question 7 in both groups. A mark met without it is undecided; `skill` in `report.json` holds the check.
  - The calibration gap compares mean likelihood with mean true odds inside each range above, averaged over orders.
    Up to 5 points holds up, even with a steady lean, which is reported. Above 5 a steady lean falls short; without
    one, 5 to 10 is undecided. *Steadily* means clearly so on average, and leaning the same way in every
    range with 30 orders or more.
  - *At least level*, *no better* and *no gain* go by the measured value; *beats* and *below* the rule need an
    interval that excludes zero.
  - Question 5 needs at least 30 pairs in the main test, and question 6 at least 30 in each group. Below that there is no
    verdict, and the report says so.
  - *Similar* for people who break type means that the interval rules out being 10 or more points worse. If the interval
    also excludes zero, it is clearly worse and falls short. Clearly worse than guessing for people
    who break type also falls short.
  - New customers and new products (`launch`) are judged separately, each by the marks for the gap and its lean. Both must hold
    up; one that falls short is enough to fall short. How much the likelihoods vary is reported beside those of
    established customers and products, but decides nothing.
  - Too little data, or the same answer for every order where a ranking is needed, means undecided.
  - A 95% interval misses about 1 time in 20, so with seven questions one lucky verdict would be no surprise.

## GBM

Gradient boosted trees, made with LightGBM, are the strongest rival for a table. The plan is in [shop-goals.md](shop-goals.md), "An extra test".
Code: `gbm.py`, `richer.py`. `python -m gd2.shop.gbm` trains it and writes `data/shop/gbm.json`. Reports read that file and
need no LightGBM; a changed store makes it invalid.

- **Learns from** the 16,019 purchases that `logistic_full` learns from, with the same outcomes. Each row holds what the store knew when
  the line was ordered. As for the regressions, only the store-wide return rate that steadies small counts and the list of categories
  are fixed at the first checkout.
- **Columns.** `present`: those of `logistic_full`, `never_bought` and `unusual_share`. `richer`: these and 55 more, such as counts beside
  rates, recent activity, usual price and discount, sizes kept and sent back, return reasons, the product's latest months, its
  shelf and the version before it, and codes for category, subcategory and region. Loyalty tier is left out: the store keeps
  only today's, which later purchases may have changed.
- **Chosen on past purchases only.** Learn from what was settled by July 2025 (11,295 lines), score by log loss on August 2025 to July 2026
  (4,390 lines, 626 returns). For each set of columns 36 settings: 2 to 63 leaves, weak or strong regularisation, a quarter, half or all
  of the columns per tree. The number of trees comes from the same score. `richer` is taken if its log loss is lower at all.
- **Outcome:** `present`, with two leaves per tree, so a sum of single effects without interactions. On that year:

  | | Log loss | AUROC |
  |---|---|---|
  | GBM, `present` columns (used) | 0.3451 | 0.772 |
  | GBM, `richer` columns | 0.3484 | 0.769 |
  | GBM, `richer` without the three codes | 0.3453 | 0.773 |
  | `logistic_full` | 0.3453 | 0.771 |
  | the same regression on the `richer` columns, without the codes | 0.3468 | 0.769 |
  | store-wide rate | 0.4097 | 0.500 |

  The GBM and the regression are level: the difference is -0.0002 in log loss, 95% interval -0.0025 to +0.0019, by customer. The GBM's figures are
  slightly flattered, because the choice was made on the same lines.
- **Estimates:** for the checkouts, from a model that learned from all 16,019 lines. For past purchases, from one of five copies, the one
  that has not seen the customer (`past`, the last 13 months).
- **With Google's answers** (`gbm.stack`): two ridge regressions learned on the past purchases that Google answered. `gbm_control` sees the
  GBM's estimate, `gbm_google` also Google's chance of a return, its risk score and its chance that the order is out of character. The
  control ranks orders exactly as the GBM does. Chances enter as logits, columns are standardised, and the penalty is 10 (`baselines.RIDGE`), as for the
  other regressions. Intervals in the report keep the learned weights fixed.
- **Repeatable:** fixed seeds, one thread. The file names the LightGBM version that made it; another may differ.

## Learning curve

From how many past purchases on does a trained model do better than Google, whose API had no training on this shop? The plan is in
[shop-goals.md](shop-goals.md), "A second extra test". It is an exploration without a verdict, planned after the other results were known.
Code: `curve.py`. `python -m gd2.shop.curve --run-dir runs/<run>` needs a finished live run and the extra `ml`, takes about two minutes
with three processes, sends no requests, and writes `learning_curve.json` into the run's folder. The same input gives the same file.

- **Samples:** 50 to 8,000 of the 16,019 past purchases, 20 random draws per size, the same for both models, and once all of them. A draw with fewer than
  2 returned or 2 kept purchases is drawn again.
- **Models:** the regression `logistic_full`, unchanged, and the GBM with its `present` columns. The GBM's settings are chosen anew within each sample, by
  cross-validation over five folds by customer: 2, 4 or 8 leaves, at least 5, 20 or 60 rows per leaf, and the number of trees by early stopping (at most 1,000,
  learning rate 0.05). With all purchases it therefore differs a little from the GBM above: rank correlation 0.743 instead of 0.746.
- **Not limited by the sample size:** columns that count the product's and the customer's past from the shop's full records, and the store-wide return rate that
  steadies them. So this is about having few labelled orders to learn from, not about a new shop.
- **Measures:** rank correlation with the true odds on all 900 test orders and on the 603 ordinary ones, and AUROC on actual returns. The truth is used only here. Each is
  averaged over the draws, with the 10th to 90th percentile, and compared with Google's `full`.
- **Interval (`ci`):** the test customers are redrawn 1,000 times, as everywhere else, and each time the model is scored as trained on every one of the 20 samples. The middle 95% of all
  these differences then says what another set of customers and one other sample could give. `ci_of_average` is narrower and covers only the average over samples. Products shared
  by test orders do not widen these intervals; at full size they agree with those of the report to about 0.002.
- **Reading:** Google is clearly ahead *up to* a size if it is so at every smaller size too, and a model *from* a size if at every larger one too. An interval that
  ends within 0.002 of zero is noted as too close to call, because other random numbers could move it across.
- **In the report:** a section of its own in `report.md` and the key `learning_curve` in `report.json`, if the file was made from the same run, requests and store; otherwise
  null and no section. Nothing else in the report depends on it.

## What this can and cannot show

It can show whether the model picks up patterns that we put into a purchase ledger. It cannot show accuracy on real
returns, because the return rules are ours. The personas were written by an AI and may be more stereotyped, and easier to
guess, than real people.
