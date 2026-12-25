"""Hand-written product table, expanded into data/shop/source/catalogue.jsonl.

Source side of the wall (docs/shop-spec.md): `hidden` facts live here, so `view.py` must never import this.
Run: python -m gd2.shop.catalogue

Table syntax
  ## DEPT Category name | default defect range | default giftable
  # SUBC Subcategory name
  Brand | title | price | listing attributes | interest tags ("-" = none) | hidden extras
A product with no tags is wanted only because of a child (or pregnancy); with both, either reason will do.
Attributes: `dep=W|M|U|K`, `sz=<token>` (see `_sizes`), otherwise `key=value`.
Extras: a<min>:<max> child age, d<rate> defect, f<-1|1> fit bias, c<days> consumable, g<0-1> giftable,
        l<YYYY-MM> listing month. No `l` means some day between mid-2016 and 2020, except that one in
        nine products that are neither consumable nor for children appeared in 2021-2025.
"""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable

OUT = Path(__file__).resolve().parents[2] / "data/shop/source/catalogue.jsonl"

DEPARTMENTS = {"W": "womens", "M": "mens", "U": "unisex", "K": "kids"}
ADULT_SIZES = ["XS", "S", "M", "L", "XL", "XXL"]
BABY_SIZES = {"0-3M": 0, "3-6M": 3, "6-9M": 6, "9-12M": 9, "12-18M": 12, "18-24M": 18}  # from month
KID_SHOE_EU = [19, 21, 24, 26, 28, 29, 31, 32, 33, 35, 36, 37, 38, 39, 40, 41, 41, 42]  # index: age in years

BRANDS = {
    # clothing
    "Halvenne": "HALV", "Brackmoor": "BRKM", "Osterlinde": "OSTL", "Corvesse": "CORV", "Dunmarrow": "DUNM",
    "Pellwyck": "PELW", "Ilverra": "ILVR", "Stridefen": "STRF", "Marloake": "MARL", "Tarnbuckle": "TARN",
    # baby and kids
    "Pipkinry": "PIPK", "Nuzzlewick": "NUZL", "Tumblefern": "TUMB", "Dozelby": "DOZL", "Puddlequay": "PUDQ",
    "Brightoddle": "BRTD", "Snugmarsh": "SNGM", "Clamberlow": "CLMB",
    # electronics
    "Voltanni": "VOLT", "Quillbyte": "QUIL", "Hexlume": "HXLM", "Orbanyx": "ORBX",
    "Tonquist": "TONQ", "Kestrome": "KSTR", "Pixmarrow": "PXMR",
    # home and kitchen
    "Copperwen": "COPW", "Kettlebourne": "KTLB", "Lindmarsh": "LNDM", "Slumbrook": "SLMB", "Domarra": "DOMR",
    "Cindervane": "CNDV", "Tidewhisk": "TDWK", "Ovenreed": "OVNR", "Yulebeck": "YULB",
    # garden, DIY and car
    "Thornspade": "THRN", "Rakeholm": "RKHM", "Boltmere": "BLTM", "Mossgarth": "MOSG", "Wrenchley": "WRNC",
    "Carrowmend": "CRWM", "Gritlock & Dane": "GRIT",
    # sports
    "Strydalo": "STRY", "Peakwarren": "PKWR", "Ondurra": "ONDR", "Riverhask": "RVHK", "Fairlutt": "FRLT",
    "Padmorra": "PADM", "Lapwend": "LPWD", "Goalmarch": "GOLM", "Spokenfell": "SPKF",
    # beauty and health
    "Dermwillow": "DRMW", "Rosquine": "ROSQ", "Vitaharrow": "VITH", "Maneleigh": "MNLG", "Barbershaw": "BRBR",
    "Fennbalm": "FNBM", "Steadwyn": "STDW", "Ombrelis": "OMBR", "Noctarine": "NOCT",
    # books and hobbies
    "Pentwhistle Books": "PENT", "Ravenscar & Holt": "RVNH", "Inkmarrow": "INKM", "Tabletarn": "TBTN",
    "Knotwick": "KNOT", "Chordwain": "CHRD", "Foldersby": "FLDB", "Quirelight": "QRLT", "Daubney Lane": "DAUB",
    # pets
    "Barkenfell": "BRKF", "Mewsbury": "MEWS", "Finquarry": "FINQ", "Perchlin": "PRCH", "Chewmoor": "CHWM",
    # grocery and household
    "Roastwick": "RSTW", "Leafmere": "LFMR", "Crumbleigh": "CRMB", "Scrubberly": "SCRB", "Oatlander": "OATL",
    "Pantrelle": "PNTR", "Brinemarsh": "BRNM", "Kindlewax": "KNDW",
}

TABLE = """
## CLTH Clothing & Shoes | .010-.030 | .15
# TOPS Tops & T-Shirts
Halvenne | Women's Crewneck T-Shirt, 2-Pack | 16.99 | dep=W;sz=A;colour=white/black;material=cotton jersey | womenswear .9 | f-1
Corvesse | Women's Silk-Blend V-Neck Blouse | 69.00 | dep=W;sz=A;colour=ivory;material=silk blend | womenswear .9, workwear .6 | f-1 g.3
Halvenne | Women's Floral Wrap Top, Short Sleeve | 27.50 | dep=W;sz=A;colour=blue floral;material=viscose | womenswear 1 |
Marloake | Men's Heavyweight Pocket Tee | 14.99 | dep=M;sz=A;colour=heather gray;material=cotton | menswear .9, workwear .2 | f1
Brackmoor | Men's Slim Fit Oxford Shirt, Button-Down Collar | 39.90 | dep=M;sz=A;colour=light blue;material=cotton oxford | menswear .9, workwear .6 | f-1
Osterlinde | Men's Piqué Polo Shirt | 49.00 | dep=M;sz=A;colour=navy;material=cotton piqué | menswear .9, golf .4 | g.3
Tarnbuckle | Men's Flannel Shirt, Brushed Plaid | 32.99 | dep=M;sz=A;colour=red plaid;material=brushed cotton | menswear .9, outerwear .2 | g.3
Marloake | Graphic T-Shirt, Retro Cassette Print | 19.99 | dep=U;sz=A;colour=charcoal;material=cotton | womenswear .4, menswear .5, audio .2 | g.4 a13:17
Halvenne | Women's Linen Camp Shirt | 44.00 | dep=W;sz=A;colour=sage;material=linen | womenswear .9, travel .2 | f1 l2023-04
# KNIT Knitwear & Sweatshirts
Osterlinde | Women's Cashmere Crewneck Sweater | 129.00 | dep=W;sz=A;colour=camel;material=cashmere | womenswear 1 | g.6
Pellwyck | Women's Chunky Open-Front Cardigan | 46.50 | dep=W;sz=A;colour=oatmeal;material=acrylic-wool blend | womenswear 1 | f1 g.3
Osterlinde | Men's Merino Quarter-Zip Pullover | 89.00 | dep=M;sz=A;colour=forest green;material=merino wool | menswear .9, golf .3, workwear .3 | g.5
Marloake | Fleece Pullover Hoodie | 29.99 | dep=U;sz=A;colour=black;material=cotton-poly fleece | womenswear .5, menswear .6 | g.3 a13:17
Halvenne | Women's Cropped Zip Hoodie | 31.99 | dep=W;sz=A;colour=lilac;material=cotton-poly fleece | womenswear .9, yoga .2 | f-1 a14:17 l2022-09
# DRES Dresses & Skirts
Corvesse | Midi Wrap Dress, Long Sleeve | 78.00 | dep=W;sz=A;colour=burgundy;material=crepe | womenswear 1, formalwear .3, workwear .3 | f-1
Corvesse | Sequin Cocktail Dress, Knee Length | 118.00 | dep=W;sz=A;colour=midnight;material=sequined mesh | formalwear 1, womenswear .8, party .3 | f-1
Halvenne | Women's Tiered Cotton Sundress | 36.99 | dep=W;sz=A;colour=yellow gingham;material=cotton | womenswear 1, travel .2 | f1
Pellwyck | Women's Pleated Midi Skirt, Elastic Waist | 33.00 | dep=W;sz=A;colour=dusty rose;material=polyester satin | womenswear 1, workwear .3 |
Corvesse | Chiffon Floor-Length Gown, One Shoulder | 164.00 | dep=W;sz=A;colour=emerald;material=chiffon | formalwear 1, womenswear .7 | d.035
# PANT Pants & Jeans
Halvenne | Women's High-Rise Skinny Jeans | 42.99 | dep=W;sz=A;colour=dark indigo;material=stretch denim | womenswear 1 | f-1
Corvesse | Women's Wide-Leg Trousers, Pressed Crease | 72.00 | dep=W;sz=A;colour=black;material=wool blend | womenswear .9, workwear .7 |
Marloake | Men's Straight Leg Jeans | 38.99 | dep=M;sz=A;colour=mid wash;material=denim | menswear 1 |
Brackmoor | Men's Stretch Chinos, Tapered | 47.00 | dep=M;sz=A;colour=khaki;material=cotton twill | menswear .9, workwear .5, golf .2 | f-1
Marloake | Men's Cargo Shorts, 10 in Inseam | 26.99 | dep=M;sz=A;colour=olive;material=ripstop cotton | menswear .9, hiking .3, fishing .2 | f1
Osterlinde | Men's Selvedge Denim Jeans | 148.00 | dep=M;sz=A;colour=raw indigo;material=selvedge denim | menswear 1 | f-1
# FORM Suits & Formalwear
Brackmoor | Men's Two-Piece Suit, Notch Lapel | 219.00 | dep=M;sz=A;colour=charcoal;material=wool blend | formalwear 1, menswear .7, workwear .5 | f-1
Osterlinde | Men's Shawl Collar Tuxedo Jacket | 285.00 | dep=M;sz=A;colour=black;material=wool | formalwear 1, menswear .7 |
Brackmoor | Men's Wrinkle-Free Dress Shirt, French Cuff | 44.90 | dep=M;sz=A;colour=white;material=cotton sateen | formalwear .8, menswear .8, workwear .6 |
Brackmoor | Silk Tie and Pocket Square Set | 28.00 | dep=M;colour=navy paisley;material=silk | formalwear .9, menswear .6, workwear .4 | g.7
Corvesse | Women's Single-Breasted Blazer | 98.00 | dep=W;sz=A;colour=black;material=crepe | workwear .8, womenswear .9, formalwear .4 | f-1
# COAT Coats & Jackets
Tarnbuckle | Women's Hooded Puffer Coat, Mid-Length | 139.00 | dep=W;sz=A;colour=stone;material=recycled polyester | outerwear 1, womenswear .7 | f1
Corvesse | Women's Double-Breasted Wool Coat | 198.00 | dep=W;sz=A;colour=camel;material=wool blend | outerwear 1, womenswear .8, workwear .2 |
Tarnbuckle | Men's Waxed Cotton Field Jacket | 179.00 | dep=M;sz=A;colour=brown;material=waxed cotton | outerwear 1, menswear .7, fishing .2 | f1
Marloake | Men's Lightweight Quilted Vest | 45.99 | dep=M;sz=A;colour=black;material=nylon | outerwear .9, menswear .7 |
Tarnbuckle | Packable Rain Jacket, Taped Seams | 59.95 | dep=U;sz=A;colour=teal;material=nylon | outerwear .9, hiking .6, travel .4 |
Tarnbuckle | Knit Beanie and Touchscreen Gloves Set | 18.99 | dep=U;colour=gray marl;material=acrylic | outerwear .8, womenswear .2, menswear .2 | g.6
# WORK Work & Safety Clothing
Dunmarrow | Men's Reinforced Canvas Work Pants, Knee Pad Pockets | 58.00 | dep=M;sz=A;colour=duck brown;material=cotton canvas | workwear 1, menswear .5, diy .4 | f1
Dunmarrow | High-Visibility Safety Vest, Class 2 | 13.49 | dep=U;sz=A;colour=lime;material=polyester mesh | workwear .9, cycling .2 | f1
Dunmarrow | Women's Scrub Set, 4-Way Stretch | 46.99 | dep=W;sz=A;colour=ceil blue;material=poly-rayon-spandex | workwear 1, womenswear .4 | f-1
Dunmarrow | Steel Toe Work Boots, Slip Resistant | 94.95 | dep=U;sz=S35:48;colour=wheat;material=nubuck leather | workwear 1, diy .4 | f-1
Dunmarrow | Slip-On Kitchen Clogs, Non-Slip Sole | 36.00 | dep=U;sz=S35:48;colour=black;material=EVA | workwear .8, cooking .3 | f1
# SHOE Shoes
Stridefen | Women's Pointed Toe Pumps, 3 in Heel | 64.99 | dep=W;sz=S35:43;colour=nude;material=faux leather | formalwear .7, womenswear .8, workwear .3 | f-1
Stridefen | Women's Suede Ankle Boots, Side Zip | 88.00 | dep=W;sz=S35:43;colour=tan;material=suede | womenswear 1 | f-1
Pellwyck | Women's Ballet Flats, Cushioned Insole | 29.99 | dep=W;sz=S35:43;colour=black;material=faux leather | womenswear .9, workwear .5 | d.12
Stridefen | Women's Cork Footbed Sandals | 49.95 | dep=W;sz=S35:43;colour=white;material=leather, cork | womenswear .9, travel .3 | f1
Stridefen | Low-Top Canvas Sneakers | 34.99 | dep=U;sz=S35:48;colour=white;material=canvas | womenswear .6, menswear .6 | f1 a14:17
Brackmoor | Men's Cap Toe Leather Oxfords | 124.00 | dep=M;sz=S39:48;colour=black;material=full-grain leather | formalwear .8, menswear .7, workwear .5 | f1
Stridefen | Men's Chelsea Boots | 97.00 | dep=M;sz=S39:48;colour=dark brown;material=leather | menswear 1 | f-1
Pellwyck | Memory Foam House Slippers | 21.99 | dep=U;sz=S35:48;colour=gray;material=felt, rubber sole | womenswear .4, menswear .4, bedding .3 | g.6
# UNDR Underwear & Sleepwear
Halvenne | Women's Seamless Briefs, 6-Pack | 21.00 | dep=W;sz=A;colour=assorted;material=nylon-spandex | womenswear .9 | c300 g.02
Halvenne | Women's Wireless T-Shirt Bra | 28.00 | dep=W;sz=A;colour=beige;material=microfiber | womenswear .9 | f-1 g.02
Corvesse | Women's Satin Pajama Set, Notch Collar | 54.00 | dep=W;sz=A;colour=champagne;material=satin | womenswear .8, bedding .3 | g.7
Marloake | Men's Boxer Briefs, 5-Pack | 24.99 | dep=M;sz=A;colour=black/gray;material=cotton-modal | menswear .9 | c300 g.05
Pellwyck | Hooded Plush Robe | 39.99 | dep=U;sz=A;colour=light gray;material=polyester plush | womenswear .5, menswear .4, bedding .3 | g.7 f1
Marloake | Cushioned Crew Socks, 8 Pairs | 17.99 | dep=U;colour=black;material=cotton blend;pack_size=8 pairs | menswear .5, womenswear .4, workwear .3 | c270 g.1
# MATR Maternity
Pellwyck | Over-Bump Maternity Jeans | 48.00 | dep=W;sz=A;colour=dark wash;material=stretch denim | - | a-0.5:0.1 g.05
Pellwyck | Maternity and Nursing T-Shirt, 2-Pack | 32.99 | dep=W;sz=A;colour=black/rose;material=cotton-modal | - | a-0.5:0.8 g.1
# JEWL Jewelry & Watches
Ilverra | Sterling Silver Hoop Earrings, 25 mm | 28.00 | dep=W;material=925 sterling silver | jewellery 1, womenswear .4 | g.8
Ilverra | 14K Gold Pendant Necklace, 18 in Chain | 245.00 | dep=W;material=14K yellow gold | jewellery 1, womenswear .3, formalwear .3 | g.9
Ilverra | Freshwater Pearl Stud Earrings | 46.00 | dep=W;material=pearl, sterling silver | jewellery 1, formalwear .5, womenswear .3 | g.9
Ilverra | Layered Bead Bracelets, Set of 5 | 13.99 | dep=W;colour=turquoise;material=glass, alloy | jewellery .9, womenswear .5 | g.5 a11:17 d.05
Ilverra | Moissanite Halo Ring, Adjustable Band | 89.00 | dep=W;material=sterling silver | jewellery 1, womenswear .2 | g.7 l2022-02
Osterlinde | Men's Automatic Watch, Leather Strap, 40 mm | 189.00 | dep=M;colour=blue dial;material=stainless steel | jewellery .9, menswear .6, formalwear .4 | g.8
# BAGS Bags & Luggage
Osterlinde | Hardside Carry-On Spinner, 21 in | 119.00 | colour=graphite;material=polycarbonate | travel 1 | g.3
Tarnbuckle | Softside Checked Suitcase, 28 in Expandable | 94.99 | colour=navy;material=polyester | travel 1 | d.045
Tarnbuckle | Compression Packing Cubes, Set of 6 | 25.99 | colour=slate;material=nylon;pack_size=6 | travel 1 | g.4
Osterlinde | Leather Passport Wallet, RFID Blocking | 32.00 | colour=brown;material=leather | travel .8, menswear .2, womenswear .2 | g.7
Corvesse | Structured Leather Tote, Laptop Sleeve | 158.00 | dep=W;colour=black;material=leather | womenswear .8, workwear .7, travel .2 | g.6
Pellwyck | Quilted Crossbody Bag | 37.99 | dep=W;colour=taupe;material=faux leather | womenswear .9, travel .3 | g.6
Tarnbuckle | Memory Foam Neck Pillow with Eye Mask | 22.95 | colour=charcoal;material=memory foam | travel .9 | g.4
Tarnbuckle | Anti-Theft Daypack, USB Port, 25 L | 42.99 | colour=black;capacity=25 L | travel .8, computing .4, workwear .3 | a13:17 g.4

## KIDS Baby & Kids | .008-.030 | .30
# NURS Nursery
Dozelby | 3-in-1 Convertible Crib, Solid Pine | 229.00 | colour=white;material=solid pine | - | a-0.4:0.4 g.15
Dozelby | Breathable Crib Mattress, Dual Firmness | 98.00 | age_range=0-4 years;material=foam | - | a-0.4:0.5 g.1
Dozelby | Bedside Bassinet, Adjustable Height | 134.99 | age_range=0-5 months;colour=gray | - | a-0.4:0.1 g.25
Hexlume | Video Baby Monitor, 5 in Display, Night Vision | 119.95 | connectivity=2.4 GHz FHSS;colour=white | - | a-0.3:1.5 g.35 d.045
Nuzzlewick | White Noise Machine and Night Light | 34.99 | colour=white;sounds=20 | bedding .2 | a-0.3:3 g.4
Nuzzlewick | Swaddle Blankets, Organic Muslin, 4-Pack | 29.99 | material=organic cotton muslin;pack_size=4 | - | a-0.4:0.3 g.7
Dozelby | Glider Rocking Chair with Ottoman | 189.00 | colour=light gray;material=wood, polyester | furniture .5, home_decor .1 | a-0.4:0.5 g.1
# FEED Feeding
Pipkinry | Double Electric Breast Pump, Rechargeable | 109.00 | colour=white;modes=4 | - | a-0.2:0.8 g.1 d.04
Pipkinry | Anti-Colic Baby Bottles, 9 oz, 4-Pack | 24.99 | capacity=9 oz;pack_size=4 | - | a-0.2:0.9 g.2
Nuzzlewick | Nursing Support Pillow, Washable Cover | 39.99 | colour=sage;material=cotton | - | a-0.4:0.6 g.4
Pipkinry | Bottle Sterilizer and Dryer | 69.99 | capacity=8 bottles;colour=white | - | a-0.3:0.8 g.3
Oatlander | Infant Formula Powder, Stage 1, 28 oz | 36.49 | age_range=0-12 months;pack_size=28 oz | - | a0:1 c14 g.01
Oatlander | Organic Fruit Puree Pouches, 12-Pack | 17.49 | age_range=6 months+;pack_size=12 | - | a0.5:3 c12 g.02
Pipkinry | Folding High Chair, 5 Recline Positions | 112.00 | age_range=6-36 months;colour=mint | - | a0.3:2.5 g.2
Pipkinry | Silicone Suction Plate and Spoon Set | 18.99 | colour=terracotta;material=silicone | - | a0.5:3 g.4
Pipkinry | Spill-Proof Straw Cups, 2-Pack | 13.99 | capacity=8 oz;pack_size=2 | - | a0.8:4 g.2 c180
# DIAP Diapers & Bathing
Snugmarsh | Newborn Diapers, 120 Count | 32.99 | weight_range=up to 10 lb;pack_size=120 | - | a-0.1:0.2 c16 g.05
Snugmarsh | Diapers Size 3, 156 Count | 41.99 | weight_range=16-28 lb;pack_size=156 | - | a0.4:1.6 c24 g.01
Snugmarsh | Diapers Size 5, 128 Count | 43.99 | weight_range=27+ lb;pack_size=128 | - | a1.5:3 c24 g.01
Snugmarsh | Sensitive Baby Wipes, Fragrance Free, 9 x 64 | 19.99 | pack_size=576 wipes | - | a0:3.5 c30 g.02
Snugmarsh | Training Pants 3T-4T, 74 Count | 27.99 | weight_range=32-40 lb;pack_size=74 | - | a2:4 c21 g.01
Puddlequay | Infant Bathtub with Newborn Sling | 31.99 | age_range=0-12 months;colour=aqua | - | a-0.3:0.7 g.4
Fennbalm | Zinc Diaper Rash Cream, 4 oz | 11.49 | pack_size=4 oz | - | a0:3 c60 g.03
Puddlequay | Potty Training Seat with Step Stool | 33.99 | age_range=2-5 years;colour=blue/gray | - | a1.7:3.8 g.1
# TRAV Strollers & Car Seats
Clamberlow | Travel System Stroller with Infant Car Seat | 349.00 | age_range=0-36 months;colour=heather gray | - | a-0.4:0.4 g.15
Clamberlow | Lightweight Umbrella Stroller | 79.99 | weight_range=up to 50 lb;colour=black | - | a0.5:3.5 g.1 d.12
Clamberlow | Convertible Car Seat, Rear and Forward Facing | 184.00 | weight_range=5-65 lb;colour=slate | - | a0.6:3.5 g.1
Clamberlow | High-Back Booster Seat | 74.99 | weight_range=40-100 lb;colour=black | - | a4:9 g.05
Clamberlow | Ergonomic Baby Carrier, 4 Positions | 88.00 | weight_range=8-45 lb;colour=denim | - | a-0.3:1.8 g.35
Clamberlow | Diaper Backpack with Changing Mat | 44.99 | colour=gray;capacity=22 L | - | a-0.4:1.5 g.5
# BCLO Baby Clothing
Tumblefern | Organic Cotton Bodysuits, 5-Pack | 24.99 | dep=K;sz=B0:24;colour=neutral;material=organic cotton | - | a-0.4:2 g.6 f-1
Tumblefern | Footed Sleepers, Two-Way Zip, 3-Pack | 32.99 | dep=K;sz=B0:24;colour=stars/stripes;material=cotton | - | a-0.4:2 g.5
Tumblefern | Knit Hat, Mittens and Booties Set | 16.99 | dep=K;colour=cream;material=cotton knit;age_range=0-6 months | - | a-0.4:0.4 g.7
Tumblefern | Baby Quilted Snowsuit with Hood | 44.99 | dep=K;sz=B3:24;colour=dusty blue;material=polyester | - | a0.1:2 g.4 f1
# KCLO Kids' Clothing
Tumblefern | Kids' Dinosaur Pajama Set, Snug Fit | 18.99 | dep=K;sz=Y2:8;colour=green;material=cotton | - | a2:8 g.5 f-1
Tumblefern | Kids' Waterproof Rain Suit | 39.99 | dep=K;sz=Y2:7;colour=yellow;material=polyurethane-coated polyester | - | a2:7 g.3 f1
Tumblefern | Girls' Twirl Dress, Long Sleeve | 22.99 | dep=K;sz=Y3:10;colour=rainbow;material=cotton jersey | - | a3:10 g.5
Tumblefern | Kids' Pull-On Joggers, 3-Pack | 26.99 | dep=K;sz=Y3:12;colour=navy/gray/black;material=cotton fleece | - | a3:12 g.1
Marloake | Kids' School Polo Shirts, 3-Pack | 27.99 | dep=K;sz=Y4:14;colour=white;material=cotton-poly piqué | - | a4:14 g.03 f1
Tarnbuckle | Kids' Insulated Winter Jacket | 58.00 | dep=K;sz=Y4:14;colour=royal blue;material=nylon | - | a4:14 g.3 f1
Halvenne | Teen Oversized Sweatshirt | 28.99 | dep=K;sz=Y11:16;colour=washed green;material=cotton fleece | - | a11:16.9 g.4 l2022-08
Brackmoor | Boys' Dress Shirt and Clip-On Tie Set | 24.50 | dep=K;sz=Y4:16;colour=white/navy;material=cotton blend | - | a4:16 g.1 f-1
# KSHO Kids' Shoes
Stridefen | First Walker Shoes, Soft Sole | 34.00 | dep=K;sz=S19:24;colour=tan;material=leather | - | a0.7:2 g.4
Puddlequay | Kids' Rubber Rain Boots | 22.99 | dep=K;sz=S22:33;colour=red;material=natural rubber | - | a2:8 g.3 f1
Stridefen | Kids' Hook-and-Loop School Shoes | 38.00 | dep=K;sz=S26:39;colour=black;material=leather | - | a3.5:13 g.02 f-1
Strydalo | Kids' Light-Up Sneakers | 31.99 | dep=K;sz=S23:33;colour=purple;material=mesh | - | a2:8 g.4 d.06
Strydalo | Youth Court Sneakers | 52.00 | dep=K;sz=S33:42;colour=white/black;material=synthetic leather | - | a8.5:16 g.2
# TOYS Baby & Preschool Toys
Brightoddle | Wooden Baby Play Gym with 5 Hanging Toys | 49.99 | age_range=0-12 months;material=beech, cotton | - | a-0.2:0.8 g.7
Brightoddle | Soft Stacking Cups and Rattle Set | 15.99 | age_range=6 months+;material=silicone | - | a0.3:1.5 g.7
Brightoddle | Push Walker Activity Center | 46.99 | age_range=9-24 months;material=wood | - | a0.6:2 g.6
Brightoddle | Chunky Wooden Animal Puzzle, 9 Pieces | 12.99 | age_range=18 months+;material=wood | - | a1.3:3.5 g.6
Brightoddle | Play Kitchen with Accessories | 98.00 | age_range=3-7 years;material=MDF | - | a2.3:6.5 g.7 d.05
Brightoddle | Magnetic Building Tiles, 100 Pieces | 42.99 | age_range=3 years+;pieces=100 | - | a3:9 g.8
Brightoddle | Washable Finger Paint and Smock Kit | 19.99 | age_range=2-6 years | - | a2:6 g.5
Clamberlow | Wooden Balance Bike, 12 in | 64.99 | age_range=2-5 years;colour=natural/green | - | a1.8:4.5 g.7
# GAME Games & Building Toys
Brightoddle | Marble Run Construction Set, 150 Pieces | 36.99 | age_range=6-12 years;pieces=150 | - | a5:11 g.8
Brightoddle | Remote Control Off-Road Truck, Rechargeable | 45.99 | age_range=6 years+;scale=1:16 | - | a5.5:13 g.7 d.12
Brightoddle | Crystal Growing Science Kit | 27.99 | age_range=8-14 years | - | a7:13 g.7
Quillbyte | Beginner Coding Robot, App Controlled | 89.99 | age_range=8-14 years;connectivity=Bluetooth | - | a7.5:13.5 g.7 l2021-10
Brightoddle | Doll House with Furniture, 3 Stories | 109.00 | age_range=3-10 years;material=wood | - | a3:9 g.7
# SCHL School & Study
Clamberlow | Kids' School Backpack with Chest Strap | 34.99 | capacity=16 L;colour=galaxy print | - | a5:11 g.3
Pipkinry | Insulated Bento Lunch Box, 5 Compartments | 26.99 | colour=teal;material=Tritan, silicone | - | a3:12 g.3
Foldersby | Back-to-School Supply Bundle, 45 Pieces | 24.99 | pack_size=45 | - | a5:12 c330 g.1
Quillbyte | Scientific Calculator, 240 Functions | 17.99 | colour=black;power=solar and battery | stationery .2, home_office .1 | a11:17 g.05
Domarra | Student Desk with Hutch and Drawer | 139.00 | colour=white;material=engineered wood | furniture .4, home_office .3 | a8:17 g.1 d.05
Dozelby | Twin Loft Bed with Ladder | 279.00 | colour=espresso;material=pine;bed_size=Twin | - | a6:14 g.05
Hexlume | LED Strip Lights, 32 ft, Remote and App | 21.99 | length=32 ft;colour=RGB | home_decor .4, smart_home .3, gaming .2 | a11:17 g.4 d.06
Pentwhistle Books | Entrance Exam Practice Tests, 2 Volumes | 32.95 | format=paperback;pages=820 | - | a15:17.9 g.05 l2023-06

## ELEC Electronics | .015-.045 | .20
# AUDI Audio
Tonquist | True Wireless Earbuds, Charging Case, 30 h | 39.99 | colour=black;connectivity=Bluetooth 5.0 | audio .8, running .3, phone .4 | g.6 a12:17
Tonquist | Over-Ear Noise Cancelling Headphones | 179.00 | colour=midnight blue;connectivity=Bluetooth 5.0 | audio 1, travel .5, home_office .3 | g.6
Tonquist | Portable Waterproof Speaker, 20 W | 54.99 | colour=red;connectivity=Bluetooth;rating=IPX7 | audio .8, party .4, travel .2 | g.6 a13:17
Tonquist | Bookshelf Speakers, Pair, 2-Way | 219.00 | colour=walnut;power=80 W | audio 1, music_making .2 | g.2
Tonquist | Belt-Drive Turntable with Built-In Preamp | 149.00 | colour=matte black;speeds=33/45 rpm | audio 1, home_decor .2 | g.5
Tonquist | Soundbar with Wireless Subwoofer, 2.1 Channel | 129.99 | power=200 W;connectivity=HDMI ARC, optical | audio .7, tv .9 | d.05
Kestrome | Wired In-Ear Headphones with Mic | 11.99 | colour=white;connectivity=3.5 mm | audio .6, phone .5 | d.06 g.1
# TVST TV & Streaming
Kestrome | 43 in 4K Smart TV, HDR | 269.00 | screen=43 in;resolution=3840x2160 | tv 1 | g.1
Kestrome | 65 in QLED 4K Smart TV, 120 Hz | 749.00 | screen=65 in;resolution=3840x2160 | tv 1, gaming .4 | g.05 l2021-09
Kestrome | Streaming Stick, 4K, Voice Remote | 34.99 | resolution=4K;connectivity=HDMI, Wi-Fi | tv .9, smart_home .2 | g.4
Kestrome | Full-Motion TV Wall Mount, 32-65 in | 38.99 | load=99 lb;material=steel | tv .8, diy .4 | g.05
Kestrome | Mini Projector, 1080p, Portable | 118.00 | resolution=1920x1080;colour=white | tv .8, party .2 | d.12 g.4
Kestrome | HDMI Cable, 8K, 10 ft, 2-Pack | 14.99 | length=10 ft;pack_size=2 | tv .6, gaming .4, computing .2 | g.02 l2021-05
# GAMG Gaming
Orbanyx | Wireless Game Controller, PC and Console | 49.99 | colour=white;connectivity=2.4 GHz, Bluetooth | gaming 1 | g.5 a9:17 d.05
Orbanyx | Gaming Headset with Surround Sound | 69.99 | colour=black/green;connectivity=USB | gaming 1, audio .4 | g.5 a10:17
Orbanyx | Mechanical Keyboard, RGB, Tactile Switches | 84.99 | layout=TKL;colour=black | gaming .8, computing .6 | g.4 a13:17
Orbanyx | Handheld Retro Game Console, 400 Games | 44.99 | screen=3 in;colour=gray | gaming .8 | g.7 a7:14 d.11
Orbanyx | High-Back Gaming Chair with Lumbar Cushion | 169.00 | colour=black/red;material=faux leather | gaming .8, furniture .4, home_office .3 | g.2 a12:17 d.05
Orbanyx | 27 in Curved Monitor, 165 Hz, QHD | 259.00 | screen=27 in;resolution=2560x1440 | gaming .9, computing .7 | g.1
# COMP Computers & Accessories
Quillbyte | 15.6 in Laptop, 8 GB RAM, 256 GB SSD | 429.00 | screen=15.6 in;memory=8 GB;storage=256 GB | computing 1, home_office .6 | g.2 a13:17
Quillbyte | 14 in Ultralight Laptop, 16 GB RAM, 1 TB SSD | 1149.00 | screen=14 in;memory=16 GB;storage=1 TB | computing 1, travel .3, home_office .5 | g.1 l2022-03
Quillbyte | Portable SSD, 1 TB, USB-C | 89.99 | storage=1 TB;connectivity=USB-C | computing .9, photography .4 | g.1
Quillbyte | 10 in Tablet, 64 GB | 159.00 | screen=10.1 in;storage=64 GB;colour=silver | computing .6, tv .4, fiction .2 | g.5 a5:13
Quillbyte | Tri-Band Mesh Wi-Fi System, 3-Pack | 199.00 | coverage=5500 sq ft;pack_size=3 | computing .7, smart_home .7 | g.02
Quillbyte | E-Reader, 6.8 in Glare-Free, 16 GB | 139.00 | screen=6.8 in;storage=16 GB | fiction .9, nonfiction .6, travel .4 | g.7
# PHON Phones & Accessories
Voltanni | Smartphone, 6.5 in, 128 GB, Unlocked | 249.00 | screen=6.5 in;storage=128 GB;colour=blue | phone 1, photography .2 | g.2 a12:17
Voltanni | Smartphone Pro, 6.7 in, 256 GB, Triple Camera | 899.00 | screen=6.7 in;storage=256 GB;colour=titanium | phone 1, photography .5 | g.1 l2023-10
Voltanni | Big Button Flip Phone, SOS Key, Unlocked | 59.99 | colour=black;battery=1000 mAh | phone .6, mobility .7 | g.4
Voltanni | Shockproof Phone Case, Clear, 6.1 in | 16.99 | fits=6.1 in phones;material=TPU, polycarbonate | phone .9 | g.1 a12:17
Voltanni | Tempered Glass Screen Protector, 3-Pack | 9.99 | fits=6.1 in phones;pack_size=3 | phone .8 | g.01 c240 d.05
Voltanni | Power Bank, 20,000 mAh, Fast Charge | 36.99 | capacity=20000 mAh;colour=black | phone .8, travel .6, hiking .2 | g.3
# SMRT Smart Home
Hexlume | Smart Speaker with Voice Assistant | 49.99 | colour=charcoal;connectivity=Wi-Fi | smart_home 1, audio .4 | g.5
Hexlume | Video Doorbell, 1080p, Battery Powered | 99.00 | resolution=1080p;connectivity=Wi-Fi | smart_home 1 | g.2
Hexlume | Smart Plugs, Energy Monitoring, 4-Pack | 29.99 | pack_size=4;connectivity=Wi-Fi | smart_home 1 | g.1
Hexlume | Learning Thermostat, Color Display | 189.00 | connectivity=Wi-Fi;colour=stainless | smart_home 1, diy .3 | g.1
Hexlume | Color LED Smart Bulbs, E26, 4-Pack | 41.99 | pack_size=4;wattage=9 W | smart_home .9, home_decor .3 | g.2
Hexlume | Robot Vacuum with Room Mapping | 299.00 | battery=150 min;colour=white | cleaning .8, smart_home .7 | g.2 d.055
# PHOT Cameras
Pixmarrow | Mirrorless Camera with 18-55 mm Lens, 24 MP | 799.00 | sensor=APS-C, 24 MP;colour=black | photography 1, travel .3 | g.2
Pixmarrow | 50 mm f/1.8 Prime Lens | 189.00 | aperture=f/1.8;mount=mirrorless | photography 1 | g.2
Pixmarrow | Instant Film Camera | 74.99 | colour=mint;film=credit card size | photography .7, party .4 | g.8 a9:17
Pixmarrow | Instant Film, 40 Sheets | 29.99 | pack_size=40;film=credit card size | photography .7, party .3 | c75 g.3 a9:17
Pixmarrow | Carbon Fiber Travel Tripod | 129.00 | height=60 in;weight=2.7 lb | photography 1, travel .4, hiking .2 | g.3
Pixmarrow | Camera Sling Bag, Weather Resistant | 48.00 | colour=gray;capacity=6 L | photography .9, travel .4 | g.3
Pixmarrow | Action Camera, 4K60, Waterproof | 199.00 | resolution=4K;rating=waterproof to 33 ft | photography .6, cycling .4, swimming .3 | g.4 l2021-04
# WEAR Wearables
Voltanni | GPS Multisport Watch, Heart Rate, 14 Day Battery | 229.00 | colour=black;battery=14 days | running .8, cycling .5, swimming .4 | g.4
Voltanni | Fitness Tracker Band with Sleep Tracking | 44.99 | colour=rose;battery=7 days | running .5, strength .4, yoga .4 | g.5

## HOME Home & Kitchen | .010-.035 | .20
# COOK Cookware
Copperwen | Enameled Cast Iron Dutch Oven, 5.5 qt | 119.00 | colour=deep red;capacity=5.5 qt | cooking 1, baking .4 | g.6
Copperwen | Nonstick Frying Pan, 10 in | 27.99 | colour=gray;material=aluminum | cooking .9 | c720 g.1
Copperwen | Stainless Steel Cookware Set, 10 Pieces | 219.00 | material=tri-ply stainless;pieces=10 | cooking 1 | g.4
Ovenreed | Chef's Knife, 8 in, High-Carbon Steel | 64.00 | material=high-carbon steel | cooking 1, barbecue .2 | g.5
Copperwen | Carbon Steel Wok with Lid, 13 in | 46.99 | material=carbon steel | cooking 1 | g.3
# BAKE Bakeware
Ovenreed | Stand Mixer, 5.5 qt, Tilt Head | 249.00 | colour=pistachio;capacity=5.5 qt | baking 1, kitchen_appliances .7 | g.5
Ovenreed | Banneton Proofing Basket and Lame Set | 25.99 | material=rattan | baking 1 | g.5
Ovenreed | Springform and Layer Cake Pans, Set of 4 | 32.99 | material=carbon steel;pack_size=4 | baking 1 | g.3
Ovenreed | Piping Bag and Tip Kit, 48 Pieces | 18.49 | pieces=48 | baking .9, party .3 | g.4 a9:15
Ovenreed | Digital Kitchen Scale, 11 lb | 12.99 | capacity=11 lb;colour=silver | baking .7, coffee .3, cooking .4 | g.1
# COFT Coffee & Tea Equipment
Kettlebourne | Espresso Machine, 15 Bar, Milk Frother | 189.00 | pressure=15 bar;colour=stainless | coffee 1, kitchen_appliances .5 | g.4 d.05
Kettlebourne | Conical Burr Grinder, 31 Settings | 99.00 | settings=31;colour=black | coffee 1, kitchen_appliances .3 | g.4
Kettlebourne | Glass Pour-Over Dripper with Stand | 34.00 | capacity=20 oz;material=borosilicate glass | coffee 1 | g.6
Kettlebourne | Single-Serve Pod Machine | 79.99 | reservoir=40 oz;colour=white | coffee .8, kitchen_appliances .5 | g.4
Kettlebourne | Cast Iron Teapot with Infuser, 30 oz | 38.00 | capacity=30 oz;colour=jade | tea 1, home_decor .2 | g.7
Kettlebourne | Variable Temperature Gooseneck Kettle | 74.99 | capacity=0.9 L;colour=matte black | tea .7, coffee .8, kitchen_appliances .3 | g.5
Kettlebourne | Bone China Cup and Saucer, Set of 4 | 56.00 | material=bone china;pack_size=4 | tea .9, home_decor .3 | g.7
# APPL Kitchen Appliances
Copperwen | Air Fryer, 5.8 qt, Digital | 89.99 | capacity=5.8 qt;colour=black | kitchen_appliances 1, cooking .5 | g.3
Copperwen | Electric Pressure Cooker, 6 qt, 7-in-1 | 84.00 | capacity=6 qt;colour=stainless | kitchen_appliances 1, cooking .6 | g.3
Copperwen | High-Speed Blender, 64 oz | 129.00 | power=1400 W;capacity=64 oz | kitchen_appliances .9, strength .2, vitamins .2 | g.3
Copperwen | Immersion Hand Blender with Whisk | 34.99 | power=500 W | kitchen_appliances .8, cooking .5, baking .2 | g.2
# FURN Furniture
Domarra | Mid-Century Sofa, 3 Seater | 589.00 | colour=forest green;material=velvet, rubberwood | furniture 1, home_decor .3 | g.01 d.045
Domarra | Bookcase, 5 Shelf | 74.99 | colour=oak;material=engineered wood | furniture .9, fiction .2, home_office .3 | g.02 d.05
Domarra | Extending Dining Table, Seats 4-6 | 319.00 | colour=walnut;material=ash veneer | furniture 1 | g.01
Domarra | TV Stand for up to 65 in, Storage Cabinets | 159.00 | colour=rustic brown;material=engineered wood, metal | furniture .9, tv .5 | g.01 d.12
Domarra | Upholstered Platform Bed Frame, Queen | 239.00 | colour=beige;bed_size=Queen | furniture 1, bedding .4 | g.01
Domarra | Power Lift Recliner with Remote | 529.00 | colour=brown;load=330 lb | furniture .5, mobility 1 | g.05
# DECO Decor & Lighting
Lindmarsh | Botanical Framed Prints, Set of 4 | 48.00 | dimensions=11 x 14 in;pack_size=4 | home_decor 1 | g.4
Lindmarsh | Washable Area Rug, 5 x 7 ft | 109.00 | colour=faded blue;material=polyester | home_decor 1, furniture .3 | g.05
Lindmarsh | Velvet Throw Pillow Covers, 2-Pack | 16.99 | colour=mustard;material=velvet;pack_size=2 | home_decor .9 | g.3
Lindmarsh | Arc Floor Lamp with Marble Base | 134.00 | colour=brass;height=74 in | home_decor .9, furniture .4 | g.1
Kindlewax | Soy Candle, Fig and Cedar, 11 oz | 24.00 | pack_size=11 oz;material=soy wax | home_decor .7, fragrance .4 | g.8 c50
Lindmarsh | Digital Photo Frame, 10 in, Wi-Fi | 94.99 | screen=10.1 in;connectivity=Wi-Fi | home_decor .5, photography .3 | g.8
# BEDD Bedding & Bath
Slumbrook | Cotton Percale Sheet Set, Queen | 69.00 | colour=white;material=cotton;bed_size=Queen | bedding 1 | g.2
Slumbrook | Down Alternative Comforter, King | 79.99 | colour=white;bed_size=King | bedding 1 | g.1
Slumbrook | Contoured Memory Foam Pillow | 42.99 | material=memory foam | bedding .9, mobility .3 | g.1
Slumbrook | Hybrid Mattress, Queen, 12 in | 549.00 | bed_size=Queen;height=12 in | bedding 1, furniture .4 | g.01
Slumbrook | Weighted Blanket, 15 lb | 54.99 | colour=dark gray;weight=15 lb | bedding .9 | g.5
Slumbrook | Turkish Cotton Bath Towels, Set of 4 | 44.00 | colour=sage;material=cotton;pack_size=4 | bedding .6, home_decor .5 | g.4
# CLEN Vacuums & Cleaning Tools
Tidewhisk | Cordless Stick Vacuum, 45 min Runtime | 219.00 | battery=45 min;weight=5.9 lb | cleaning 1 | g.1
Tidewhisk | Portable Carpet and Upholstery Cleaner | 124.00 | capacity=48 oz | cleaning .9, dog .3, car .3 | g.05
Tidewhisk | Spray Mop with 4 Washable Pads | 27.99 | pack_size=4 pads | cleaning .9 | g.02
Tidewhisk | HEPA Replacement Filters, 3-Pack | 24.99 | pack_size=3;fits=cordless stick vacuum | cleaning .8 | c180 g.0
Tidewhisk | Air Purifier for Large Rooms, HEPA | 149.00 | coverage=1000 sq ft;colour=white | cleaning .5, smart_home .4, bedding .2 | g.1
Tidewhisk | Air Purifier Replacement Filter | 39.99 | filter=HEPA H13 | cleaning .5, smart_home .3 | c180 g.0
# PRTY Party & Seasonal
Yulebeck | Balloon Garland Kit, 110 Pieces | 15.99 | colour=pastel;pieces=110 | party 1, baking .1 | g.05 a0.8:12 d.05
Yulebeck | Disposable Dinnerware Set, Serves 25 | 21.99 | colour=gold dot;pack_size=175 pieces | party 1 | g.02
Yulebeck | Outdoor String Lights, 48 ft, Shatterproof | 42.99 | length=48 ft;bulbs=15 LED | party .7, gardening .4, home_decor .4 | g.2
Yulebeck | Karaoke Machine with 2 Wireless Microphones | 109.00 | connectivity=Bluetooth;power=60 W | party .9, audio .4, music_making .3 | g.6 a6:15
Yulebeck | Beverage Dispenser with Stand, 1.5 gal | 36.50 | capacity=1.5 gal;material=glass | party .8, barbecue .3 | g.3
Yulebeck | Pre-Lit Artificial Christmas Tree, 7 ft | 189.00 | height=7 ft;lights=500 LED | religious_festive .9, home_decor .4 | g.05
Yulebeck | Hand-Painted Nativity Set, 11 Figures | 58.00 | material=resin;pieces=11 | religious_festive 1, home_decor .2 | g.4
Yulebeck | Brass Menorah, 9 Branch | 45.00 | material=brass;height=9 in | religious_festive 1, home_decor .2 | g.6
Yulebeck | Clay Diya Lamps, Painted, Set of 12 | 17.99 | material=clay;pack_size=12 | religious_festive 1, party .2 | g.4
Yulebeck | Crescent Moon and Star Lantern String | 19.99 | length=10 ft;material=metal | religious_festive .9, home_decor .3 | g.3 l2021-02
Yulebeck | Padded Prayer Rug with Carry Bag | 34.00 | colour=deep green;material=velvet | religious_festive 1, travel .1 | g.6

## GRDN Garden, DIY & Car | .010-.035 | .15
# PLNT Gardening
Mossgarth | Raised Garden Bed, Cedar, 4 x 2 ft | 84.00 | material=cedar;dimensions=48 x 24 x 12 in | gardening 1 | g.2
Thornspade | Bypass Pruning Shears | 21.99 | material=SK5 steel | gardening 1 | g.4
Mossgarth | Organic Potting Mix, 2 cu ft | 23.49 | pack_size=2 cu ft | gardening 1 | c90 g.0
Mossgarth | Heirloom Vegetable Seeds, 30 Varieties | 19.99 | pack_size=30 packets | gardening 1, cooking .1 | g.5 c330
Thornspade | Expandable Hose with Spray Nozzle, 50 ft | 37.99 | length=50 ft | gardening .8, car .2, cleaning .2 | g.1 d.12
Mossgarth | Indoor Herb Garden Kit with Grow Light | 79.99 | capacity=9 pods;colour=white | gardening .7, cooking .4, kitchen_appliances .2 | g.7
Rakeholm | Ergonomic Garden Kneeler and Seat | 39.99 | load=330 lb;material=steel, EVA foam | gardening .9, mobility .4 | g.4
Mossgarth | Ceramic Planters with Saucers, Set of 3 | 33.50 | colour=speckled white;pack_size=3 | gardening .6, home_decor .7 | g.5
# LAWN Lawn & Outdoor Living
Rakeholm | Cordless Lawn Mower, 40 V, 16 in | 289.00 | battery=40 V;width=16 in | gardening .9, diy .3 | g.02
Rakeholm | Cordless Leaf Blower and String Trimmer Kit | 149.00 | battery=20 V | gardening .8, diy .4 | g.1
Rakeholm | Patio Conversation Set, 4 Pieces | 259.00 | colour=gray wicker;pieces=4 | gardening .4, furniture .7 | g.01 d.05
Mossgarth | Tube Bird Feeder, Squirrel Resistant | 28.99 | capacity=3 lb;material=metal | gardening .4, bird .7 | g.6
# GRIL Grills & Outdoor Cooking
Cindervane | Kettle Charcoal Grill, 22 in | 139.00 | cooking_area=363 sq in;colour=black | barbecue 1, cooking .2 | g.3
Cindervane | 4-Burner Propane Gas Grill | 379.00 | power=40000 BTU;material=stainless steel | barbecue 1 | g.05
Cindervane | Pellet Smoker with Digital Control | 469.00 | cooking_area=700 sq in | barbecue 1, cooking .3 | g.05 l2021-04
Cindervane | Wireless Meat Thermometer, 4 Probes | 45.99 | range=300 ft;pack_size=4 probes | barbecue .9, cooking .4 | g.6
Cindervane | Grill Tool Set with Case, 14 Pieces | 31.99 | material=stainless steel;pieces=14 | barbecue .9 | g.7
Cindervane | Hardwood Lump Charcoal, 20 lb | 22.99 | pack_size=20 lb | barbecue 1 | c60 g.01
Cindervane | Barbecue Rub Sampler, 6 Jars | 27.00 | pack_size=6 x 3 oz | barbecue .8, cooking .4 | c150 g.6
# TOOL Tools & Hardware
Boltmere | Cordless Drill Driver Kit, 20 V, 2 Batteries | 99.00 | battery=20 V;torque=350 in-lb | diy 1 | g.4
Boltmere | Home Tool Kit, 148 Pieces | 54.99 | pieces=148 | diy .9 | g.4
Boltmere | Sliding Compound Miter Saw, 10 in | 259.00 | power=15 A;blade=10 in | diy 1 | g.1
Boltmere | Multi-Position Ladder, 17 ft | 154.00 | load=300 lb;material=aluminum | diy .9, gardening .2 | g.02
Gritlock & Dane | Paint Roller and Brush Set, 12 Pieces | 19.99 | pieces=12 | diy .8, home_decor .3 | g.01 d.05
Gritlock & Dane | Interior Wall Paint, Eggshell, 1 gal | 41.00 | colour=warm white;pack_size=1 gal | diy .8, home_decor .5 | g.0
Gritlock & Dane | Assorted Screws and Anchors Kit, 1000 Pieces | 24.99 | pieces=1000 | diy .9 | g.05
Gritlock & Dane | Digital Combination Lock, Weatherproof | 29.99 | material=zinc alloy | diy .5, travel .2, smart_home .2 | g.02
# CARS Car Care & Accessories
Wrenchley | Portable Jump Starter, 1500 A | 79.99 | power=1500 A;battery=16000 mAh | car 1, travel .2 | g.4
Wrenchley | Digital Tire Inflator, 12 V | 36.99 | pressure=150 PSI | car 1, cycling .2 | g.3
Carrowmend | Car Wash and Wax Kit, 10 Pieces | 42.99 | pieces=10 | car 1, cleaning .3 | c150 g.5
Wrenchley | Dash Cam, Front and Rear, 1440p | 109.00 | resolution=1440p;storage=64 GB card | car .9, photography .1 | g.3 d.05
Carrowmend | All-Weather Floor Mats, 4 Pieces | 64.99 | colour=black;material=TPE | car .9 | g.05
Wrenchley | Hydraulic Trolley Jack, 3 Ton | 139.00 | load=3 ton;material=steel | car .9, diy .4 | g.05
Carrowmend | Full Synthetic Motor Oil 5W-30, 5 qt | 27.99 | pack_size=5 qt | car 1 | c180 g.0

## SPRT Sports & Outdoors | .010-.030 | .20
# RUNN Running
Strydalo | Women's Road Running Shoes, Neutral Cushioning | 118.00 | dep=W;sz=S35:43;colour=coral;material=engineered mesh | running 1, womenswear .2 | f-1 g.05
Strydalo | Men's Road Running Shoes, Neutral Cushioning | 118.00 | dep=M;sz=S39:48;colour=blue/orange;material=engineered mesh | running 1, menswear .2 | f-1 g.05
Strydalo | Trail Shoes, Aggressive Lug Outsole | 134.00 | dep=U;sz=S35:48;colour=black/lime;material=ripstop mesh | running .9, hiking .6 | g.05
Strydalo | Women's High-Waist Running Tights with Pocket | 45.00 | dep=W;sz=A;colour=black;material=nylon-elastane | running .8, yoga .6, womenswear .3 | f-1 g.2
Strydalo | Men's Quick-Dry Shorts, 7 in, Lined | 32.00 | dep=M;sz=A;colour=navy;material=polyester | running .8, team_sports .4, menswear .3 | g.2
Strydalo | Hydration Vest, 5 L, Two Soft Flasks | 79.00 | dep=U;sz=A;colour=gray/yellow;capacity=5 L | running .9, hiking .4, cycling .2 | g.3
# CYCL Cycling
Spokenfell | Hybrid Commuter Bike, 21 Speed | 379.00 | colour=matte gray;frame=aluminum, 18 in | cycling 1 | g.05 d.04
Spokenfell | Adjustable Road Helmet, 54-61 cm | 62.00 | colour=white;head_size=54-61 cm | cycling 1 | g.2
Spokenfell | Men's Padded Bib Shorts | 74.00 | dep=M;sz=A;colour=black;material=nylon-elastane | cycling 1, menswear .1 | f-1 g.1
Spokenfell | Women's Cycling Jersey, Full Zip | 49.00 | dep=W;sz=A;colour=aqua;material=polyester | cycling 1, womenswear .2 | f-1 g.2
Spokenfell | Smart Indoor Trainer, Direct Drive | 449.00 | power=1800 W;connectivity=Bluetooth, ANT+ | cycling 1, running .1 | g.02
Spokenfell | Kids' Bike with Training Wheels, 16 in | 119.00 | colour=green;age_range=4-7 years | - | a3.5:7 g.7
Spokenfell | Youth Mountain Bike, 24 in, 18 Speed | 239.00 | colour=red;age_range=8-13 years | - | a8:13 g.6
# YOGA Yoga & Pilates
Padmorra | Extra Thick Exercise Mat, 1/2 in | 24.99 | colour=purple;material=NBR | yoga .8, strength .4 | g.3
Padmorra | Natural Rubber Mat, Alignment Lines | 78.00 | colour=forest;material=natural rubber | yoga 1 | g.4
Padmorra | Cork Blocks and Strap Set | 21.50 | material=cork | yoga 1 | g.4
Padmorra | Zafu Meditation Cushion, Buckwheat | 42.00 | colour=indigo;material=cotton, buckwheat | yoga .9, religious_festive .1 | g.5
Padmorra | Folding Pilates Reformer | 329.00 | load=300 lb | yoga .9, strength .5 | g.02 l2022-01 d.05
# STRN Strength Training
Ondurra | Adjustable Dumbbells, 5-52 lb, Pair | 299.00 | weight=5-52 lb;pack_size=2 | strength 1 | g.1
Ondurra | Resistance Bands Set with Handles | 27.99 | pack_size=5 | strength .8, yoga .3, mobility .3 | g.2
Ondurra | Cast Iron Kettlebell, 35 lb | 48.00 | weight=35 lb | strength 1 | g.1
Ondurra | Doorway Pull-Up Bar | 32.99 | load=300 lb | strength .9 | g.1 a14:17
Ondurra | Lifting Belt, 4 in Suede | 36.00 | dep=U;sz=A;colour=black;material=suede leather | strength 1 | g.2 f-1
# HIKE Camping & Hiking
Peakwarren | 4-Person Dome Tent, 3 Season | 129.00 | capacity=4 person;weight=9.8 lb | hiking .8, fishing .3, travel .3 | g.1
Peakwarren | Women's Waterproof Hiking Boots | 124.00 | dep=W;sz=S35:43;colour=gray/teal;material=suede, mesh | hiking 1, womenswear .1 | f-1 g.05
Peakwarren | Men's Waterproof Hiking Boots | 124.00 | dep=M;sz=S39:48;colour=brown;material=nubuck, mesh | hiking 1, menswear .1 | f1 g.05
Peakwarren | Internal Frame Backpack, 55 L | 159.00 | capacity=55 L;colour=moss | hiking 1, travel .6 | g.1
Peakwarren | Down Sleeping Bag, 20 °F | 189.00 | weight=2.6 lb;colour=orange | hiking 1 | g.1
Peakwarren | Collapsible Trekking Poles, Pair | 34.99 | material=aluminum;pack_size=2 | hiking .9, mobility .3 | g.4
# SWIM Swimming
Lapwend | Anti-Fog Swim Goggles, 2-Pack | 18.99 | colour=black/blue;pack_size=2 | swimming 1 | g.1 a7:17
Lapwend | Women's One-Piece Athletic Swimsuit | 44.00 | dep=W;sz=A;colour=navy;material=chlorine-resistant polyester | swimming 1, womenswear .4 | f-1 g.02
Lapwend | Men's Swim Jammers | 29.00 | dep=M;sz=A;colour=black;material=chlorine-resistant polyester | swimming 1, menswear .2 | f-1 g.02
Lapwend | Quick-Dry Swim Trunks with Mesh Liner | 23.99 | dep=M;sz=A;colour=palm print;material=polyester | swimming .5, menswear .6, travel .4 | f1 g.2
Lapwend | Inflatable Paddle Board Package, 10 ft 6 in | 279.00 | load=330 lb;length=10 ft 6 in | swimming .7, yoga .2, fishing .2 | g.1 d.045
Lapwend | Kickboard, Pull Buoy and Fins Kit | 47.99 | pieces=3;fin_size=adjustable | swimming 1 | g.2
Lapwend | Kids' Swim Vest, 30-50 lb | 26.99 | weight_range=30-50 lb;colour=orange | - | a2:6 g.2
# TEAM Team Sports
Goalmarch | Match Soccer Ball, Size 5 | 29.99 | ball_size=5;material=thermobonded PU | team_sports 1 | g.5 a10:17
Goalmarch | Firm Ground Soccer Cleats | 72.00 | dep=U;sz=S35:48;colour=white/red;material=synthetic | team_sports 1 | f-1 g.05 a11:17
Goalmarch | Kids' Soccer Cleats and Shin Guards Set | 39.99 | dep=K;sz=S27:37;colour=blue;material=synthetic | - | a4.5:12 g.2 f-1
Goalmarch | Indoor/Outdoor Composite Basketball, 29.5 in | 34.99 | ball_size=7 | team_sports 1 | g.5 a11:17
Goalmarch | Portable Basketball Hoop, 7.5-10 ft | 189.00 | height=7.5-10 ft | team_sports .8 | a7:17 g.4
Goalmarch | Leather Baseball Glove, 12 in | 58.00 | dimensions=12 in;material=leather | team_sports 1 | g.4 a10:17
Goalmarch | Backyard Volleyball and Badminton Set | 64.99 | pieces=14 | team_sports .7, party .4 | g.3 a8:17
# FISH Fishing
Riverhask | Spinning Rod and Reel Combo, 7 ft | 64.99 | length=7 ft;material=graphite composite | fishing 1 | g.4
Riverhask | Tackle Box with 187 Piece Lure Kit | 32.99 | pieces=187 | fishing 1 | g.6
Riverhask | Breathable Chest Waders, Stocking Foot | 129.00 | dep=U;sz=A;colour=tan;material=3-layer nylon | fishing 1 | f1 g.05
Riverhask | Fly Fishing Outfit, 5 Weight, 9 ft | 198.00 | length=9 ft;pieces=4 | fishing 1 | g.3
Riverhask | Braided Line, 30 lb Test, 500 yd | 21.99 | length=500 yd;colour=moss green | fishing 1 | c180 g.1
Riverhask | Portable Sonar Fish Finder | 89.00 | depth=328 ft;battery=5 h | fishing .9 | g.4 d.06
# GOLF Golf
Fairlutt | Complete Club Set with Stand Bag, 12 Pieces | 349.00 | pieces=12;shaft=graphite/steel, regular flex | golf 1 | g.1
Fairlutt | Soft Feel Golf Balls, 24 Pack | 27.99 | pack_size=24 | golf 1 | c60 g.6
Fairlutt | Laser Rangefinder with Slope, 1000 yd | 139.00 | range=1000 yd | golf 1 | g.5
Fairlutt | Men's Spikeless Golf Shoes | 94.00 | dep=M;sz=S39:48;colour=white/gray;material=waterproof leather | golf 1, menswear .3 | f-1 g.05
Fairlutt | Women's Sleeveless Golf Polo | 42.00 | dep=W;sz=A;colour=mint;material=polyester piqué | golf .9, womenswear .4 | g.2
Fairlutt | Indoor Putting Mat with Ball Return | 45.99 | length=10 ft | golf .9, home_office .1 | g.6

## BEAU Beauty & Health | .005-.020 | .20
# SKIN Skincare
Dermwillow | Gentle Hydrating Cleanser, 16 oz | 14.99 | pack_size=16 oz;skin_type=normal to dry | skincare 1 | c75 g.05
Dermwillow | Vitamin C Serum, 1 oz | 28.00 | pack_size=1 oz | skincare 1 | c60 g.2
Dermwillow | Retinol Night Cream, 1.7 oz | 46.00 | pack_size=1.7 oz | skincare 1 | c75 g.15
Dermwillow | Mineral Sunscreen SPF 50, 3 oz | 17.99 | pack_size=3 oz | skincare .8, travel .3, swimming .2 | c60 g.02
Dermwillow | Salicylic Acid Acne Treatment Kit, 3 Steps | 29.99 | pack_size=3 pieces;skin_type=oily | skincare .7 | c60 a12:17.9 g.03
Noctarine | Peptide Eye Cream, 0.5 oz | 74.00 | pack_size=0.5 oz | skincare 1 | c90 g.4
Noctarine | LED Light Therapy Face Mask | 189.00 | modes=4;battery=USB rechargeable | skincare .9 | g.3 l2022-10 d.06
Fennbalm | Stretch Mark Cream, 8 oz | 24.99 | pack_size=8 oz | - | a-0.5:0.4 c45 g.15
# MAKE Makeup
Rosquine | Everyday Nudes Eyeshadow Palette, 12 Shades | 32.00 | shades=12 | makeup 1 | g.5
Rosquine | Longwear Matte Foundation, 1 oz | 26.00 | colour=medium beige;pack_size=1 oz | makeup 1 | c100 g.01 d.04
Rosquine | Tubing Mascara, Black | 16.00 | colour=black;pack_size=0.3 oz | makeup 1 | c90 g.1
Rosquine | Velvet Lipstick, Brick Red | 19.50 | colour=brick red | makeup 1 | c150 g.4
Rosquine | Brush Set with Case, 12 Pieces | 38.00 | pieces=12 | makeup 1 | g.6
Rosquine | Lip Gloss and Glitter Set, 8 Colors | 12.99 | pack_size=8 | makeup .7, party .2 | a9:15 g.7
Noctarine | Lighted Vanity Mirror, 10x Magnification | 57.99 | colour=white;battery=USB rechargeable | makeup .8, home_decor .3, skincare .3 | g.4
# HAIR Haircare
Maneleigh | Sulfate-Free Shampoo and Conditioner Set | 27.99 | pack_size=2 x 16 oz | haircare 1 | c60 g.1
Maneleigh | Curl Defining Cream, 12 oz | 15.99 | pack_size=12 oz | haircare 1 | c60 g.05
Maneleigh | Ionic Hair Dryer with Diffuser | 59.99 | power=1875 W;colour=rose gold | haircare 1 | g.3
Maneleigh | Multi-Styler with 5 Attachments | 229.00 | pieces=6;colour=copper | haircare 1 | g.6 l2022-11
Maneleigh | Permanent Hair Color, Dark Brown | 10.49 | colour=dark brown | haircare .9 | c42 g.0
Maneleigh | Volumizing Fiber and Scalp Serum Kit | 44.00 | pack_size=2 pieces | haircare .8, vitamins .2 | c60 g.02
# SHAV Shaving & Grooming
Barbershaw | Safety Razor with 10 Blades | 29.95 | material=chrome-plated brass | shaving 1 | g.5
Barbershaw | Rotary Electric Shaver, Wet and Dry | 109.00 | battery=60 min;colour=black | shaving 1 | g.5
Barbershaw | Beard Trimmer Kit, 20 Length Settings | 42.99 | battery=90 min;settings=20 | shaving 1, haircare .2 | g.5
Barbershaw | 5-Blade Razor Cartridges, 12 Count | 28.99 | pack_size=12 | shaving 1 | c90 g.02
Barbershaw | Sandalwood Beard Oil and Balm Set | 24.00 | pack_size=2 pieces | shaving .8, fragrance .3 | c75 g.7
Barbershaw | Women's Cordless Bikini and Leg Shaver | 34.99 | battery=60 min;colour=lavender | shaving .8, skincare .2 | g.05
# FRAG Fragrance
Ombrelis | Eau de Parfum, Jasmine and Amber, 1.7 oz | 84.00 | pack_size=1.7 oz;scent=floral amber | fragrance 1, womenswear .1 | c270 g.8
Ombrelis | Eau de Toilette, Vetiver and Citrus, 3.4 oz | 68.00 | pack_size=3.4 oz;scent=woody citrus | fragrance 1, menswear .1 | c300 g.7
Ombrelis | Discovery Sampler, 10 Vials | 35.00 | pack_size=10 x 0.05 oz | fragrance 1, travel .1 | g.7
Ombrelis | Vanilla Body Mist, 8 oz | 14.50 | pack_size=8 oz;scent=vanilla | fragrance .8 | c75 g.4 a12:17
Ombrelis | Extrait de Parfum, Oud and Rose, 1.7 oz | 165.00 | pack_size=1.7 oz;scent=oud, rose | fragrance 1 | c330 g.7
Ombrelis | Reed Diffuser, Linen and Bergamot | 32.00 | pack_size=6 oz | fragrance .5, home_decor .7 | c90 g.7
# VITA Vitamins & Supplements
Vitaharrow | Daily Multivitamin, 180 Tablets | 18.99 | pack_size=180 | vitamins 1 | c180 g.0
Vitaharrow | Prenatal Multivitamin with DHA, 90 Softgels | 26.99 | pack_size=90 | - | a-0.5:0.4 c45 g.01
Vitaharrow | Vitamin D3 + K2, 120 Softgels | 16.49 | pack_size=120 | vitamins 1 | c120 g.0
Vitaharrow | Omega-3 Fish Oil, 200 Softgels | 29.99 | pack_size=200 | vitamins 1, mobility .1 | c100 g.0
Vitaharrow | Whey Protein Powder, Vanilla, 5 lb | 64.99 | pack_size=5 lb;flavour=vanilla | strength .8, vitamins .5, running .2 | c45 g.02
Vitaharrow | Kids' Vitamin Gummies, 120 Count | 13.99 | pack_size=120;age_range=2 years+ | - | a2:12 c60 g.0
Vitaharrow | Electrolyte Drink Mix, 30 Sticks | 25.99 | pack_size=30;flavour=lemon lime | running .5, cycling .4, vitamins .5 | c30 g.02
# MOBI Health & Mobility Aids
Steadwyn | Folding Rollator Walker with Seat | 109.00 | load=300 lb;colour=burgundy | mobility 1 | g.05
Steadwyn | Adjustable Shower Chair with Back | 52.99 | load=350 lb;material=aluminum | mobility 1 | g.02
Steadwyn | Reacher Grabber Tool, 32 in | 14.99 | length=32 in | mobility .8, cleaning .1 | g.1
Steadwyn | Hinged Knee Brace, Adjustable | 28.99 | dep=U;sz=A;colour=black;material=neoprene | mobility .8, running .3, team_sports .2 | f-1 g.0 d.045
Steadwyn | Upper Arm Blood Pressure Monitor | 44.99 | cuff_size=8.7-16.5 in;memory=2 x 120 readings | mobility .7, vitamins .3 | g.05
Steadwyn | Weekly Pill Organizer, AM/PM | 10.99 | compartments=14 | mobility .6, vitamins .6 | g.02

## BOOK Books & Hobbies | .005-.015 | .45
# FICT Fiction
Ravenscar & Holt | The Saltmaker's Inheritance: A Novel | 16.99 | author=Ines Carraway-Holm;format=paperback;pages=412;genre=historical fiction | fiction 1 |
Ravenscar & Holt | Six Doors to Harrow Quay | 14.99 | author=D. M. Pellering;format=paperback;pages=368;genre=crime | fiction 1 |
Ravenscar & Holt | The Orchard Between Us | 12.99 | author=Tessa Quillfeather;format=paperback;pages=336;genre=romance | fiction 1 |
Ravenscar & Holt | Ember Station, Books 1-3 Box Set | 38.00 | author=Kofi Andrassy;format=paperback;pages=1240;genre=science fiction | fiction 1, gaming .2 | g.7
Ravenscar & Holt | A Winter Under Glass, Illustrated Hardcover | 32.00 | author=Maren Oldcastle;format=hardcover;pages=544;genre=literary fiction | fiction 1 | g.7 l2023-09
Pentwhistle Books | Thornblood Academy | 13.99 | author=Lucia Fenwarden;format=paperback;pages=398;genre=young adult fantasy;age_range=12-17 years | fiction .5 | a11.5:17.5 g.6
Pentwhistle Books | Otis and the Midnight Library Van | 8.99 | author=Bram Tolliver;format=paperback;pages=176;genre=middle grade;age_range=7-11 years | - | a6.5:11 g.6
Pentwhistle Books | Goodnight, Little Digger, Board Book | 7.99 | author=Hallie Moorcomb;format=board book;pages=24;age_range=0-3 years | - | a-0.2:3.2 g.7
Pentwhistle Books | Bear Forgets His Hat, Picture Book | 15.99 | author=Hallie Moorcomb;format=hardcover;pages=40;age_range=3-6 years | - | a2.5:6.5 g.7
# NONF Nonfiction
Pentwhistle Books | How Rivers Made the Republic | 19.99 | author=Everett Sandquist;format=hardcover;pages=480;genre=history | nonfiction 1 | g.6
Pentwhistle Books | The Quiet Hours: On Grief and Going On | 15.99 | author=Miriam Vantongeren;format=paperback;pages=208;genre=psychology | nonfiction .9 |
Pentwhistle Books | Weeknight Table: 120 One-Pan Dinners | 27.50 | author=Priya Halloway;format=hardcover;pages=288;genre=cookbook | cooking .8, nonfiction .5 | g.7
Pentwhistle Books | The Expectant Year: A Week-by-Week Guide | 17.99 | author=Dr. Nora Whitlatch;format=paperback;pages=352;genre=parenting | - | a-0.5:0 g.4
Pentwhistle Books | Stars Within Reach: A Backyard Astronomy Atlas | 45.00 | author=Teodor Wrenfield;format=hardcover;pages=320;genre=science | nonfiction 1, photography .1 | g.7
Pentwhistle Books | Move Well After Sixty | 14.95 | author=Carol Destrange;format=paperback;pages=192;genre=health | nonfiction .6, mobility .5, yoga .2 | g.4
# BUSN Business & Careers
Inkmarrow | The Unhurried Manager | 24.00 | author=Gwen Aldersmith;format=hardcover;pages=256;genre=management | business_books 1, nonfiction .4 | g.3
Inkmarrow | Pricing Without Fear | 21.99 | author=Tomas Okereke-Lind;format=paperback;pages=224;genre=entrepreneurship | business_books 1 | g.2
Inkmarrow | Plain Investing for Busy People | 18.00 | author=Jo Brantwood;format=paperback;pages=240;genre=personal finance | business_books .8, nonfiction .5 | g.4
Inkmarrow | First Ninety Meetings: Starting Strong in a New Role | 16.99 | author=Leila Costigan;format=paperback;pages=208;genre=careers | business_books .9, workwear .1 | g.3
Inkmarrow | Corporate Finance: Models and Cases, 4th Edition | 89.00 | author=H. Rosenquill;format=hardcover;pages=912;genre=textbook | business_books .9 | g.05
Inkmarrow | Interview Workbook with Practice Cards | 29.99 | author=Leila Costigan;format=spiral-bound;pages=184;genre=careers | business_books .8 | g.1 l2021-08
# CRFT Crafts & Art Supplies
Knotwick | Merino Yarn Bundle, Worsted, 10 Skeins | 58.00 | colour=autumn tones;material=merino wool;pack_size=10 | crafts 1 | c90 g.4
Knotwick | Crochet Starter Kit with 4 Animals | 26.99 | pieces=35;age_range=12 years+ | crafts .9 | g.7 a11:16
Knotwick | Computerized Sewing Machine, 100 Stitches | 199.00 | stitches=100;weight=10.5 lb | crafts 1 | g.3
Knotwick | Rotary Cutter and Self-Healing Mat Set | 31.99 | dimensions=24 x 18 in | crafts 1 | g.3
Knotwick | Embroidery Hoop and Thread Kit, 100 Colors | 18.99 | pack_size=100 skeins | crafts 1 | g.5
Daubney Lane | Acrylic Paint Set, 24 Tubes | 22.99 | pack_size=24 x 0.75 oz | painting 1, crafts .4 | c150 g.5
Daubney Lane | Professional Watercolor Half Pans, 36 Colors | 72.00 | pack_size=36;material=wood case | painting 1 | g.6
Daubney Lane | Studio Easel, Adjustable, Beechwood | 98.00 | height=48-92 in;material=beech | painting 1 | g.3
Daubney Lane | Stretched Canvas, 8 x 10 in, 12-Pack | 24.99 | dimensions=8 x 10 in;pack_size=12 | painting 1, crafts .2 | c120 g.2
Daubney Lane | Artist Brush Set, 15 Synthetic Rounds and Flats | 17.50 | pack_size=15 | painting 1 | g.3
Daubney Lane | Paint by Numbers, Harbor at Dusk, 16 x 20 in | 15.99 | dimensions=16 x 20 in | painting .6, puzzles .4, crafts .4 | g.6
# MUSI Musical Instruments
Chordwain | Full-Size Acoustic Guitar Starter Pack | 129.00 | colour=natural;material=spruce, mahogany | music_making 1 | g.5 a11:17
Chordwain | Digital Piano, 88 Weighted Keys | 469.00 | keys=88;colour=black | music_making 1, audio .1 | g.2
Chordwain | Concert Ukulele with Gig Bag | 57.99 | dimensions=23 in;material=mahogany | music_making .9 | g.7 a7:15
Chordwain | USB Condenser Microphone with Boom Arm | 74.99 | connectivity=USB;colour=black | music_making .7, gaming .4, computing .3 | g.4
Chordwain | Light Gauge Phosphor Bronze Strings, 3 Sets | 19.99 | pack_size=3 sets;gauge=.012-.053 | music_making 1 | c100 g.2
Chordwain | Clip-On Chromatic Tuner | 13.99 | battery=CR2032 | music_making 1 | g.3
# PUZZ Games & Puzzles
Tabletarn | Harvest of Embers, Strategy Board Game | 59.99 | players=2-4;age_range=12 years+;duration=90 min | board_games 1 | g.7
Tabletarn | Word Heist, Party Card Game | 19.99 | players=4-10;age_range=10 years+ | board_games .8, party .5 | g.7 a10:17
Tabletarn | Wooden Chess Set, 15 in Folding | 44.00 | material=walnut, maple | board_games .9 | g.7
Tabletarn | Trails and Taverns, Family Tile Game | 34.99 | players=2-5;age_range=8 years+;duration=45 min | board_games 1 | g.7 a7:15
Tabletarn | Legends of Varr, Cooperative Campaign Box | 119.00 | players=1-4;age_range=14 years+;duration=120 min | board_games 1, gaming .3 | g.5 l2021-11
Tabletarn | Double-Six Domino Set in Tin | 12.99 | pieces=28 | board_games .8 | g.5
Tabletarn | 1000-Piece Jigsaw, Mountain Village | 17.99 | pieces=1000 | puzzles 1 | g.7
Tabletarn | 2000-Piece Jigsaw, Antique World Map | 29.99 | pieces=2000 | puzzles 1, travel .1 | g.6
Tabletarn | Large Print Crossword Collection, 300 Puzzles | 11.99 | format=spiral-bound;pages=336 | puzzles .9, mobility .1 | g.5 c120
Tabletarn | 3D Wooden Mechanical Clock Kit | 46.00 | pieces=219;age_range=14 years+ | puzzles .9, crafts .5, diy .2 | g.7
Tabletarn | Metal Brain Teasers, Set of 16 | 14.99 | pack_size=16 | puzzles .9 | g.7
Tabletarn | Jigsaw Sorting Board with Cover, 1500 Pieces | 64.99 | dimensions=35 x 26 in;material=wood, felt | puzzles 1 | g.6
# OFFC Office & Stationery
Foldersby | Dotted Notebook, A5, Hardcover, 2-Pack | 18.99 | colour=forest green;pages=160;pack_size=2 | stationery 1, home_office .3 | c150 g.5
Quirelight | Fountain Pen with Converter, Fine Nib | 38.00 | colour=burgundy;nib=fine | stationery 1 | g.7
Quirelight | Dual Tip Brush Markers, 48 Colors | 25.99 | pack_size=48 | stationery .8, painting .4, crafts .3 | g.6 a8:16
Foldersby | Gel Pens, 0.5 mm, Black, 24 Count | 12.49 | colour=black;pack_size=24 | stationery .8, home_office .5 | c150 g.02
Quirelight | Letter Writing Set with Wax Seal | 29.50 | pieces=65 | stationery .9, crafts .3 | g.8
Foldersby | Undated Weekly Planner, Leather Cover | 49.00 | colour=tan;material=leather;pages=224 | stationery .8, home_office .5, business_books .2 | g.6 c365
Foldersby | Ergonomic Mesh Office Chair | 199.00 | colour=black;load=300 lb | home_office 1, furniture .4 | g.02 d.045
Foldersby | Electric Standing Desk, 55 x 28 in | 289.00 | colour=black/walnut;height=28-48 in | home_office 1, furniture .5 | g.01
Quillbyte | Wireless All-in-One Inkjet Printer | 119.00 | functions=print, scan, copy;connectivity=Wi-Fi | home_office .9, computing .4 | g.05 d.11
Foldersby | Printer Paper, 8.5 x 11 in, 5 Reams | 38.99 | pack_size=2500 sheets | home_office .9, stationery .3 | c180 g.0

## PETS Pets | .008-.030 | .10
# DOGS Dogs
Barkenfell | Adult Dry Dog Food, Chicken and Rice, 30 lb | 54.99 | pack_size=30 lb;life_stage=adult | dog 1 | c35 g.0
Barkenfell | Puppy Dry Food, Small Bites, 15 lb | 36.99 | pack_size=15 lb;life_stage=puppy | dog .9 | c30 g.0
Barkenfell | Grain-Free Salmon Dog Food, 24 lb | 82.00 | pack_size=24 lb;life_stage=adult | dog 1 | c30 g.0
Chewmoor | Natural Dental Chews, 40 Count | 24.99 | pack_size=40 | dog 1 | c40 g.1
Barkenfell | No-Pull Harness with Handle, Medium | 29.99 | colour=orange;chest_size=22-28 in | dog 1, hiking .1 | g.1
Barkenfell | Orthopedic Dog Bed, 36 in | 64.99 | dimensions=36 x 27 in;colour=gray | dog 1 | g.3
Chewmoor | Tough Rubber Chew Toy | 13.99 | colour=red;material=natural rubber | dog 1 | c90 g.4
Barkenfell | Waste Bags with Dispenser, 600 Count | 15.99 | pack_size=600 | dog .9 | c150 g.0
Barkenfell | GPS Tracking Collar, Subscription Required | 129.00 | battery=10 days;connectivity=LTE, GPS | dog .9, cat .2, smart_home .3 | g.1 l2021-07 d.05
# CATS Cats
Mewsbury | Indoor Cat Dry Food, Turkey, 16 lb | 39.99 | pack_size=16 lb;life_stage=adult | cat 1 | c45 g.0
Mewsbury | Wet Cat Food Variety Pack, 24 x 3 oz | 27.99 | pack_size=24 x 3 oz | cat 1 | c16 g.0
Mewsbury | Clumping Litter, Unscented, 40 lb | 22.99 | pack_size=40 lb | cat 1 | c30 g.0
Mewsbury | Cat Tree with Scratching Posts, 56 in | 84.99 | height=56 in;colour=beige | cat 1 | g.1
Mewsbury | Self-Cleaning Litter Box with App | 429.00 | connectivity=Wi-Fi;capacity=60 L | cat 1, smart_home .4 | g.02 l2022-05 d.07
Mewsbury | Feather Wand and Tunnel Toy Set | 16.99 | pieces=9 | cat 1 | g.4 c150
Mewsbury | Soft-Sided Pet Carrier, up to 18 lb | 37.99 | load=18 lb;colour=black | cat .7, dog .4, travel .3 | g.05
# FISH Fish & Aquatics
Finquarry | 20 Gallon Aquarium Kit with LED Hood | 139.00 | capacity=20 gal | fish_tank 1 | g.2 d.045
Finquarry | Tropical Flakes, 7 oz | 11.99 | pack_size=7 oz | fish_tank 1 | c90 g.0
Finquarry | Filter Cartridges, 6-Pack | 17.99 | pack_size=6 | fish_tank 1 | c150 g.0
Finquarry | Submersible Heater, 100 W | 24.99 | power=100 W | fish_tank 1 | g.01
Finquarry | Freshwater Test Kit, 800 Tests | 33.50 | pack_size=800 tests | fish_tank 1 | c365 g.02
Finquarry | Driftwood and Lava Rock Bundle | 44.00 | weight=12 lb | fish_tank .9 | g.1
Finquarry | Desktop Nano Tank, 5 Gallon | 58.00 | capacity=5 gal | fish_tank .9, home_decor .2, home_office .1 | g.4 a7:13
# BIRD Birds
Perchlin | Flight Cage with Rolling Stand, 64 in | 149.00 | height=64 in;colour=black | bird 1 | g.02
Perchlin | Parakeet Seed Blend, 5 lb | 16.49 | pack_size=5 lb | bird 1 | c60 g.0
Perchlin | Natural Wood Perches and Swing Set | 21.99 | material=pepperwood;pieces=6 | bird 1 | g.1
Perchlin | Foraging Toys for Parrots, 8-Pack | 18.99 | pack_size=8 | bird 1 | c90 g.2
Perchlin | Cuttlebone and Mineral Blocks, 12-Pack | 12.49 | pack_size=12 | bird .9 | c120 g.0

## GROC Grocery & Household | .005-.015 | .05
# COFF Coffee & Tea
Roastwick | Whole Bean Coffee, Medium Roast, 2 lb | 26.99 | pack_size=2 lb;roast=medium | coffee 1 | c30 g.2
Roastwick | Single-Origin Ethiopian Beans, Light Roast, 12 oz | 19.50 | pack_size=12 oz;roast=light | coffee 1 | c20 g.4
Roastwick | Dark Roast Coffee Pods, 72 Count | 36.99 | pack_size=72;roast=dark | coffee .9 | c36 g.05
Roastwick | Instant Coffee, 10 oz Jar | 12.49 | pack_size=10 oz | coffee .7 | c60 g.0
Leafmere | English Breakfast Tea Bags, 100 Count | 10.99 | pack_size=100 | tea 1 | c50 g.1
Leafmere | Loose Leaf Sencha Green Tea, 8 oz | 24.99 | pack_size=8 oz | tea 1 | c75 g.4
Leafmere | Herbal Tea Chest, 12 Varieties | 34.00 | pack_size=120 bags | tea .9 | c75 g.8
Leafmere | Ceremonial Grade Matcha, 1 oz | 29.00 | pack_size=1 oz | tea .9, vitamins .2 | c30 g.3
# SNAC Snacks & Sweets
Crumbleigh | Mixed Nuts, Lightly Salted, 40 oz | 21.99 | pack_size=40 oz | snacks 1 | c30 g.1
Crumbleigh | Sea Salt Dark Chocolate Assortment, 24 Pieces | 32.00 | pack_size=24 | snacks .8 | c30 g.8
Oatlander | Chewy Oat Bars Variety Pack, 48 Count | 18.99 | pack_size=48 | snacks .9 | c30 a4:16 g.02
Crumbleigh | Kettle Chips Variety Box, 30 Bags | 24.49 | pack_size=30 x 1 oz | snacks 1, party .4 | c30 a6:17 g.05
Brinemarsh | Peppered Beef Jerky, 10 oz | 17.49 | pack_size=10 oz | snacks .9, hiking .3, fishing .2 | c21 g.2
Crumbleigh | International Snack Box, 20 Items | 39.99 | pack_size=20 | snacks .9, travel .1 | g.7 l2021-06
Oatlander | Protein Bars, Peanut Butter, 12 Count | 27.99 | pack_size=12 | snacks .6, strength .6 | c14 g.02
# PNTY Pantry
Pantrelle | Extra Virgin Olive Oil, 1 L | 18.99 | pack_size=1 L | cooking .9 | c60 g.2
Pantrelle | Organic Bread Flour, 10 lb | 14.99 | pack_size=10 lb | baking 1 | c45 g.0
Pantrelle | Madagascar Vanilla Extract, 4 oz | 23.00 | pack_size=4 oz | baking .9 | c180 g.3
Pantrelle | World Spice Collection, 20 Jars | 42.00 | pack_size=20 jars | cooking .9 | c300 g.6
Brinemarsh | Small-Batch Hot Sauce Trio | 22.50 | pack_size=3 x 5 oz | cooking .6, barbecue .6, snacks .2 | c90 g.7
Pantrelle | Basmati Rice, Aged, 20 lb | 31.99 | pack_size=20 lb | cooking .9 | c90 g.0
# HSHD Household Supplies
Scrubberly | Laundry Detergent Pods, 112 Count | 28.99 | pack_size=112;scent=fresh | cleaning .9 | c75 g.0
Scrubberly | Fragrance-Free Liquid Detergent, 150 oz | 21.99 | pack_size=150 oz | cleaning .9 | c60 g.0 a0:3
Scrubberly | Dishwasher Tablets, 100 Count | 22.99 | pack_size=100 | cleaning .9 | c80 g.0
Scrubberly | Multi-Surface Cleaner Concentrate, 64 oz | 13.99 | pack_size=64 oz;scent=lemon | cleaning 1 | c90 g.0
Scrubberly | Toilet Paper, 2-Ply, 30 Mega Rolls | 31.49 | pack_size=30 rolls | cleaning .8 | c60 g.0
Scrubberly | Paper Towels, 12 Double Rolls | 24.99 | pack_size=12 rolls | cleaning .8 | c45 g.0
Scrubberly | Enzyme Stain and Odor Remover, 32 oz | 16.99 | pack_size=32 oz | cleaning .6, dog .5, cat .5 | c75 g.0
Kindlewax | Unscented Tealights, 100 Count | 15.49 | pack_size=100;burn_time=4 h | home_decor .5, religious_festive .5, party .3 | c120 g.05
"""


def _sizes(token: str) -> list[str]:
    """A = XS-XXL; S35:43 = EU shoes; B0:24 = baby, months; Y2:8 = child, years."""
    if token == "A":
        return list(ADULT_SIZES)
    lo, hi = map(int, token[1:].split(":"))
    if token[0] == "B":
        return [label for label, start in BABY_SIZES.items() if lo <= start < hi]
    suffix = {"S": "", "Y": "Y"}[token[0]]
    return [f"{n}{suffix}" for n in range(lo, hi + 1)]


def child_size(age: float, sizes: list[str]) -> str | None:
    """Best size for a child of `age` years in a kids' product, or None if the range does not reach them."""
    if sizes[0].endswith("M"):
        fits = [s for s in sizes if BABY_SIZES[s] <= max(age, 0) * 12]
        return (fits[-1] if fits else sizes[0]) if age < 2 else None
    years = max(0, min(17, int(age)))
    want = f"{years}Y" if sizes[0].endswith("Y") else str(KID_SHOE_EU[years])
    return want if want in sizes else None


def _attributes(text: str) -> dict:
    out: dict = {}
    for pair in filter(None, text.split(";")):
        key, value = pair.split("=", 1)
        if key == "dep":
            out["department"] = DEPARTMENTS[value]
        elif key == "sz":
            out["sizes"] = _sizes(value)
        else:
            out[key] = value
    return out


def _tags(text: str) -> dict[str, float]:
    if text == "-":
        return {}
    return {name: float(weight) for name, weight in (t.split() for t in text.split(","))}


def _listing_day(rng: random.Random, extra: dict) -> date:
    if not {"a", "c"} & extra.keys() and rng.random() < 1 / 9:
        return date(2021, 1, 1) + timedelta(days=rng.randrange(1700))
    return date(2016, 6, 1) + timedelta(days=rng.randrange(1660))


def build(table: str = TABLE, brands: dict = BRANDS, taken: Iterable[int] = (), listing_day=_listing_day) -> list[dict]:
    """`taken`: SKU numbers already used in other catalogue files."""
    records, used_numbers = [], set(taken)
    for line in table.strip().splitlines():
        if not line:
            continue
        if line.startswith("## "):
            head, defects, gift = (p.strip() for p in line[3:].split("|"))
            dept, category = head.split(" ", 1)
            defect_range = [float(x) for x in defects.split("-")]
            continue
        if line.startswith("# "):
            subc, subcategory = line[2:].split(" ", 1)
            continue
        brand, title, price, attrs, tags, extras = (p.strip() for p in line.split("|"))
        extra = {e[0]: e[1:] for e in extras.split()}
        rng = random.Random(f"{brand}/{title}")  # per product, so edits elsewhere change nothing here
        number = rng.randrange(100, 9999)
        while number in used_numbers:
            number = rng.randrange(100, 9999)
        used_numbers.add(number)
        if "l" in extra:
            listed = date.fromisoformat(extra["l"] + "-01") + timedelta(days=rng.randrange(28))
        else:
            listed = listing_day(rng, extra)
        records.append({
            "store": {
                "sku": f"{dept}-{subc}-{brands[brand]}-{number:04d}",
                "title": title, "brand": brand, "category": category, "subcategory": subcategory,
                "price": float(price), "listed_on": listed.isoformat(), "attributes": _attributes(attrs),
            },
            "hidden": {
                "tags": _tags(tags),
                "child_age": [float(x) for x in extra["a"].split(":")] if "a" in extra else None,
                "defect_rate": float(extra["d"]) if "d" in extra else round(rng.uniform(*defect_range), 3),
                "fit_bias": int(extra.get("f", 0)),
                "consumable_days": int(extra["c"]) if "c" in extra else None,
                "giftable": float(extra.get("g", gift)),
            },
        })
    return records


def main() -> None:
    records = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    print(f"{len(records)} products -> {OUT}")


if __name__ == "__main__":
    main()
