"""More breadth for a population of 300, expanded into data/shop/source/catalogue_more.jsonl.

Source side of the wall. Table syntax and record format are those of `catalogue.py`; most subcategories
gain a thrifty and a premium brand beside the ones already there.
Run: python -m gd2.shop.catalogue_more
"""

from __future__ import annotations

import json
import random
from datetime import date, timedelta
from pathlib import Path

from .catalogue import BRANDS, OUT as CATALOGUE, build

OUT = Path(CATALOGUE).with_name("catalogue_more.jsonl")

NEW_BRANDS = {
    # clothing
    "Plainfold": "PLNF", "Vauquelle": "VAUQ", "Ruddock Hill": "RUDH", "Zinnabar": "ZINB", "Softwick": "SFTW",
    # baby and kids
    "Little Quarrel": "LQRL", "Wigglepond": "WGPD",
    # electronics
    "Basewire": "BSWR", "Aldercrane": "ALDR", "Onyxfield": "ONXF", "Lumenorr": "LMNR",
    # home
    "Homespar": "HMSP", "Maison Verrel": "MVRL", "Ashcombe Loft": "ASHC", "Stovequill": "STVQ",
    # garden, DIY and car
    "Handyvale": "HNDV", "Ferrant & Oake": "FERR", "Motorwick": "MTWK",
    # sports
    "Fitmarrow": "FITM", "Alpenquist": "ALPQ", "Courtbrisk": "CTBR",
    # beauty and health
    "Plainly Kept": "PLKT", "Ondivelle": "ONDV", "Caredale": "CRDL", "Meridock": "MRDK",
    # books and hobbies
    "Fernhollow Press": "FRNH", "Cobblestitch": "COBB", "Merrivane": "MRVN",
    # pets
    "Tuftington": "TFTN", "Hound & Harrow": "HNDH", "Whiskerfold": "WHSK", "Vetharbor": "VTHB",
    # grocery and household
    "Pantry Acre": "PNAC", "Goldenrook": "GLDR", "Cleanthrift": "CLTF", "Verdantry": "VRDN",
}

TABLE = """
## CLTH Clothing & Shoes | .010-.032 | .15
# TOPS Tops & T-Shirts
Plainfold | Women's Short Sleeve Scoop Neck Tee | 7.99 | dep=W;sz=A;colour=navy;material=cotton blend | womenswear .9 | f-1
Plainfold | Men's Crew T-Shirts, 5-Pack | 19.99 | dep=M;sz=A;colour=white;material=cotton;pack_size=5 | menswear .9 | f-1 c330
Vauquelle | Women's Pima Cotton Boatneck Top | 88.00 | dep=W;sz=A;colour=ecru;material=pima cotton | womenswear 1 | g.3
Vauquelle | Men's Sea Island Cotton Polo | 115.00 | dep=M;sz=A;colour=ink;material=sea island cotton | menswear .9, golf .3 | g.4
Zinnabar | Women's Ribbed Cropped Tank, 3-Pack | 17.99 | dep=W;sz=A;colour=black/white/brown;material=cotton rib | womenswear .9 | f-1 a14:17
Zinnabar | Oversized Graphic Tee, Vintage Tour Print | 24.99 | dep=U;sz=A;colour=washed black;material=cotton | womenswear .6, menswear .5 | f1 a13:17 g.3
Softwick | Women's Button-Front Knit Top, 3/4 Sleeve | 24.95 | dep=W;sz=A;colour=periwinkle;material=cotton-poly | womenswear .9 | f1
Softwick | Men's Short Sleeve Snap-Front Shirt | 27.95 | dep=M;sz=A;colour=blue check;material=poly-cotton | menswear .9 | f1
Ruddock Hill | Men's Chambray Work Shirt | 54.00 | dep=M;sz=A;colour=mid blue;material=cotton chambray | menswear .9, workwear .5 | g.2
Ruddock Hill | Women's Plaid Boyfriend Shirt | 48.00 | dep=W;sz=A;colour=green plaid;material=brushed cotton | womenswear .9, hiking .1 | f1 g.2
# KNIT Knitwear & Sweatshirts
Plainfold | Crewneck Sweatshirt | 12.99 | dep=U;sz=A;colour=heather gray;material=cotton-poly fleece | womenswear .5, menswear .6 | a14:17
Plainfold | Women's V-Neck Pullover Sweater | 18.99 | dep=W;sz=A;colour=red;material=acrylic | womenswear .9 | f-1 d.05
Vauquelle | Men's Cashmere Half-Zip Sweater | 265.00 | dep=M;sz=A;colour=heather navy;material=cashmere | menswear 1 | g.6
Vauquelle | Women's Fine Merino Turtleneck | 145.00 | dep=W;sz=A;colour=black;material=merino wool | womenswear 1, workwear .3 | g.4
Softwick | Women's Zip-Front Fleece Jacket with Pockets | 29.95 | dep=W;sz=A;colour=heather lavender;material=fleece | womenswear .9, outerwear .4 | f1 g.3
Ruddock Hill | Men's Shawl Collar Cardigan | 79.00 | dep=M;sz=A;colour=oatmeal;material=lambswool blend | menswear .9 | g.5
Zinnabar | Hoodie, Boxy Fit, Heavy Fleece | 49.99 | dep=U;sz=A;colour=cobalt;material=cotton fleece | menswear .6, womenswear .5 | f1 a14:17 g.4
# DRES Dresses & Skirts
Plainfold | Women's T-Shirt Dress | 14.99 | dep=W;sz=A;colour=charcoal;material=cotton jersey | womenswear .9 | f-1
Zinnabar | Satin Slip Dress, Mini | 34.99 | dep=W;sz=A;colour=champagne pink;material=polyester satin | womenswear .8, party .3, formalwear .3 | f-1 a15:17.9
Zinnabar | Pleated Tennis Skirt with Shorts | 22.99 | dep=W;sz=A;colour=white;material=polyester | womenswear .8, team_sports .3 | f-1 a13:17
Vauquelle | Silk Crepe Shift Dress | 298.00 | dep=W;sz=A;colour=navy;material=silk crepe | womenswear 1, formalwear .6, workwear .3 | f-1
Softwick | Women's Snap-Front House Dress | 26.95 | dep=W;sz=A;colour=blue floral;material=cotton-poly seersucker | womenswear .9 | f1 g.2
# PANT Pants & Jeans
Plainfold | Women's Cotton Leggings, 2-Pack | 13.99 | dep=W;sz=A;colour=black;material=cotton-spandex | womenswear .9, yoga .3 | f-1 d.05
Plainfold | Men's Fleece Sweatpants | 14.99 | dep=M;sz=A;colour=gray;material=cotton-poly fleece | menswear .9 | f1
Softwick | Women's Elastic Waist Twill Pants | 25.95 | dep=W;sz=A;colour=stone;material=cotton twill | womenswear .9 | f1
Softwick | Men's Side-Elastic Relaxed Pants | 32.95 | dep=M;sz=A;colour=tan;material=poly-cotton twill | menswear .9 | f1
Ruddock Hill | Women's Straight Ankle Jeans | 68.00 | dep=W;sz=A;colour=vintage blue;material=cotton denim | womenswear 1 | f-1
Vauquelle | Women's Tapered Italian Wool Trousers | 210.00 | dep=W;sz=A;colour=charcoal;material=wool | womenswear .9, workwear .6, formalwear .3 |
Zinnabar | Baggy Cargo Pants, Drawstring Hem | 42.99 | dep=U;sz=A;colour=khaki;material=cotton canvas | womenswear .6, menswear .6 | f1 a14:17
Vauquelle | Men's Pleated Wool Trousers | 195.00 | dep=M;sz=A;colour=mid gray;material=wool flannel | menswear .9, workwear .5, formalwear .4 |
# FORM Suits & Formalwear
Plainfold | Men's Polyester Suit Jacket and Pants Set | 89.99 | dep=M;sz=A;colour=black;material=polyester-viscose | formalwear .9, menswear .6, workwear .3 | f-1 d.06
Vauquelle | Men's Wool-Mohair Suit, Half Canvas | 695.00 | dep=M;sz=A;colour=midnight;material=wool-mohair | formalwear 1, menswear .7, workwear .4 |
Vauquelle | Lace Evening Gown, Long Sleeve | 420.00 | dep=W;sz=A;colour=wine;material=lace, silk lining | formalwear 1, womenswear .7 | f-1
# COAT Coats & Jackets
Plainfold | Men's Padded Jacket with Hood | 34.99 | dep=M;sz=A;colour=black;material=polyester | outerwear .9, menswear .7 | f-1
Plainfold | Women's Lightweight Puffer Vest | 21.99 | dep=W;sz=A;colour=dusty blue;material=polyester | outerwear .8, womenswear .7 | f-1
Alpenquist | Expedition Down Parka, 800 Fill | 549.00 | dep=U;sz=A;colour=black;material=recycled nylon, goose down | outerwear 1, hiking .4 |
Zinnabar | Women's Faux Leather Biker Jacket | 69.99 | dep=W;sz=A;colour=black;material=polyurethane | outerwear .8, womenswear .9 | f-1 a15:17.9
Ruddock Hill | Men's Trucker Jacket, Sherpa Lined | 98.00 | dep=M;sz=A;colour=dark denim;material=denim, sherpa | outerwear .9, menswear .9 | g.3
# WORK Work & Safety Clothing
Plainfold | Men's Poly-Cotton Work Pants | 24.99 | dep=M;sz=A;colour=navy;material=poly-cotton twill | workwear 1, menswear .4 | f-1
Ruddock Hill | Insulated Bib Overalls | 119.00 | dep=U;sz=A;colour=brown duck;material=cotton duck | workwear .9, outerwear .5, fishing .2 | f1
Softwick | Compression Work Socks, 15-20 mmHg, 3 Pairs | 19.95 | dep=U;colour=black;material=nylon-spandex;pack_size=3 pairs | workwear .5, mobility .5 | c200 g.05
# SHOE Shoes
Plainfold | Women's Slip-On Canvas Shoes | 14.99 | dep=W;sz=S35:43;colour=navy stripe;material=canvas | womenswear .9 | f-1 d.05
Plainfold | Rubber Flip Flops | 8.99 | dep=U;sz=S35:48;colour=black;material=EVA | womenswear .4, menswear .4, swimming .3 | a13:17
Softwick | Women's Wide Walking Shoes, Adjustable Strap | 49.95 | dep=W;sz=S35:43;colour=white;material=leather | womenswear .6, mobility .6 | f1
Softwick | Men's Wide Walking Shoes, Adjustable Strap | 52.95 | dep=M;sz=S39:48;colour=black;material=leather | menswear .6, mobility .6 | f1
Vauquelle | Women's Italian Leather Loafers | 275.00 | dep=W;sz=S35:43;colour=oxblood;material=calf leather | womenswear .9, workwear .4 | f-1
Zinnabar | Women's Platform Combat Boots | 59.99 | dep=W;sz=S35:43;colour=black;material=faux leather | womenswear .9 | a14:17 d.06
Ruddock Hill | Men's Moc Toe Boots, Goodyear Welt | 215.00 | dep=M;sz=S39:48;colour=russet;material=full-grain leather | menswear .9, workwear .4 | f1
# UNDR Underwear & Sleepwear
Plainfold | Women's Cotton Briefs, 10-Pack | 15.99 | dep=W;sz=A;colour=assorted;material=cotton;pack_size=10 | womenswear .9 | c330 g.01
Plainfold | Men's Woven Boxers, 6-Pack | 18.99 | dep=M;sz=A;colour=plaid assorted;material=poly-cotton;pack_size=6 | menswear .9 | c330 g.03
Softwick | Women's Full Coverage Front-Close Bra, 2-Pack | 29.95 | dep=W;sz=A;colour=white/beige;material=cotton-spandex | womenswear .8, mobility .2 | f1 c300 g.0
Softwick | Women's Long Cotton Nightgown | 28.95 | dep=W;sz=A;colour=pink rosebud;material=cotton | womenswear .8, bedding .3 | f1 g.4
Vauquelle | Mulberry Silk Pajama Set, Piped | 245.00 | dep=W;sz=A;colour=pearl;material=mulberry silk | womenswear .8, bedding .4 | g.6
Ruddock Hill | Merino Hiking and Everyday Socks, 3 Pairs | 48.00 | dep=U;colour=forest marl;material=merino wool;pack_size=3 pairs | hiking .6, menswear .4, womenswear .3 | c330 g.5
# JEWL Jewelry & Watches
Zinnabar | Stacking Rings, Gold Tone, Set of 9 | 9.99 | dep=W;material=alloy | jewellery .8, womenswear .5 | a13:17 g.3 d.07
Vauquelle | Lab-Grown Diamond Studs, 1 ct Total | 595.00 | dep=W;material=14K white gold | jewellery 1, formalwear .3, womenswear .2 | g.8
Plainfold | Digital Sports Watch, Water Resistant | 14.99 | dep=U;colour=black;material=resin | jewellery .4, running .3, swimming .2 | a9:16 g.4
Softwick | Easy-Read Watch, Expansion Band | 34.95 | dep=U;colour=silver tone;material=stainless steel | jewellery .7, mobility .2 | g.5
# BAGS Bags & Luggage
Plainfold | Lightweight Duffel Bag, 40 L | 17.99 | colour=black;capacity=40 L;material=polyester | travel .7, strength .3 | a14:17 d.05
Vauquelle | Aluminum Cabin Suitcase | 495.00 | colour=silver;capacity=36 L;material=anodized aluminum | travel 1 | g.3 d.065
Zinnabar | Mini Belt Bag with Adjustable Strap | 19.99 | dep=U;colour=lilac;material=nylon | womenswear .6, travel .4, menswear .2 | a13:17 g.4

## KIDS Baby & Kids | .008-.030 | .30
# DIAP Diapers & Bathing
Wigglepond | Value Diapers Size 4, 164 Count | 25.99 | weight_range=22-37 lb;pack_size=164 | - | a0.9:2.6 c26 g.0 d.05
Little Quarrel | Plant-Based Diapers Size 2, 148 Count | 62.00 | weight_range=12-18 lb;pack_size=148 | - | a0.1:0.8 c20 g.05
Wigglepond | Baby Wipes, Lightly Scented, 12 x 72 | 14.99 | pack_size=864 wipes | - | a0:3.5 c40 g.01
Little Quarrel | Oat Baby Wash and Lotion Duo | 26.00 | pack_size=2 x 10 oz | - | a-0.2:4 c75 g.5
# NURS Nursery
Wigglepond | Mini Folding Crib with Mattress | 118.00 | colour=gray;material=pine | - | a-0.4:0.4 g.05 d.045
Little Quarrel | Walnut Crib with Toddler Rail | 640.00 | colour=walnut;material=solid beech, walnut veneer | - | a-0.4:0.4 g.1
# KCLO Kids' Clothing
Plainfold | Kids' Cotton T-Shirts, 5-Pack | 14.99 | dep=K;sz=Y3:14;colour=assorted;material=cotton | - | a3:14 f-1 g.05
Little Quarrel | Kids' Merino Base Layer Set | 78.00 | dep=K;sz=Y2:12;colour=moss;material=merino wool | - | a2:12 g.3
Plainfold | Kids' Elastic Waist Jeans | 12.99 | dep=K;sz=Y4:14;colour=mid blue;material=denim | - | a4:14 f-1 g.03
Zinnabar | Teen Wide-Leg Jeans | 36.99 | dep=K;sz=Y12:16;colour=light wash;material=cotton denim | womenswear .1 | a12:16.9 f1 g.2
# KSHO Kids' Shoes
Plainfold | Kids' Slip-On Play Shoes | 11.99 | dep=K;sz=S24:35;colour=navy;material=canvas | - | a2:9.9 f-1 g.05
# TOYS Baby & Preschool Toys
Wigglepond | Foam Bath Letters and Numbers, 36 Pieces | 8.99 | pieces=36;age_range=18 months+ | - | a1.4:5 g.5
Little Quarrel | Heirloom Wooden Train Set, 52 Pieces | 124.00 | pieces=52;material=beech;age_range=3 years+ | - | a2.7:7 g.8
Wigglepond | Bubble Machine with Solution | 16.99 | age_range=3 years+;battery=6 AA | party .3 | a2.5:8 g.5 d.08
# GAME Games & Building Toys
Wigglepond | Building Bricks Bucket, 600 Pieces | 22.99 | pieces=600;age_range=5 years+ | - | a4.5:11 g.6
Little Quarrel | Beginner Microscope with Prepared Slides | 95.00 | age_range=8-14 years;magnification=40-400x | nonfiction .1 | a7.5:14 g.6
# SCHL School & Study
Wigglepond | Washable Markers Classroom Pack, 80 Count | 13.99 | pack_size=80 | crafts .3 | a3:11 c200 g.1
Homespar | Folding Study Desk, No Assembly, 31 in | 54.99 | colour=black;material=engineered wood, steel | furniture .5, home_office .5 | a11:17.9 g.02

## ELEC Electronics | .015-.045 | .20
# AUDI Audio
Basewire | Over-Ear Bluetooth Headphones, Foldable | 19.99 | colour=black;connectivity=Bluetooth 5.0 | audio .7, computing .2 | a9:17 d.075 g.3
Aldercrane | Open-Back Studio Headphones | 379.00 | colour=black/walnut;impedance=250 ohm | audio 1, music_making .4 | g.3
Basewire | Mini Bluetooth Speaker | 14.99 | colour=blue;power=5 W | audio .6, party .3 | a11:17 g.4
Aldercrane | Tabletop Radio with FM and Bluetooth | 129.00 | colour=cherry;power=15 W | audio .9, home_decor .2 | g.6
# TVST TV & Streaming
Basewire | 32 in HD Smart TV | 119.00 | screen=32 in;resolution=1366x768 | tv 1 | d.055 g.1
Aldercrane | 55 in OLED 4K TV | 1399.00 | screen=55 in;resolution=3840x2160 | tv 1, gaming .3 | g.03 d.060
Basewire | Large Button Universal Remote | 12.99 | colour=gray;devices=2 | tv .8, mobility .4 | g.2
Basewire | Indoor HDTV Antenna, 60 Mile Range | 21.99 | length=16 ft cable | tv .8 | d.115 g.03
# GAMG Gaming
Basewire | Wired USB Game Controller | 17.99 | colour=black;connectivity=USB | gaming .9 | a8:17 d.06
Onyxfield | Console Charging Dock with Cooling Fan | 28.99 | colour=white;ports=2 | gaming .9 | a10:17
Onyxfield | Prebuilt Gaming Desktop, 16 GB RAM, 1 TB SSD | 1099.00 | memory=16 GB;storage=1 TB | gaming 1, computing .8 | g.05
# COMP Computers & Accessories
Basewire | 11.6 in Cloud Laptop, 4 GB RAM, 64 GB | 159.00 | screen=11.6 in;memory=4 GB;storage=64 GB | computing .8, home_office .3 | a8:17 d.06
Basewire | Wired Keyboard and Mouse Combo | 14.99 | colour=black;connectivity=USB | computing .7, home_office .6 | g.02
Onyxfield | USB-C Hub, 7-in-1 | 29.99 | ports=7;connectivity=USB-C | computing .8, home_office .5 | g.05
Basewire | Laptop Backpack Sleeve, 15.6 in | 12.99 | fits=15.6 in laptops;material=neoprene | computing .6, travel .3 | g.1
Onyxfield | 1080p Webcam with Privacy Cover | 36.99 | resolution=1080p;connectivity=USB | computing .6, home_office .7 | g.05
# PHON Phones & Accessories
Basewire | USB-C Charging Cables, 6 ft, 4-Pack | 11.99 | length=6 ft;pack_size=4 | phone .8, computing .3 | c240 g.02 d.05
Basewire | Prepaid Smartphone, 6.1 in, 32 GB | 59.99 | screen=6.1 in;storage=32 GB | phone .9 | d.07 g.1
Lumenorr | Leather Wallet Case for 6.1 in Phones | 34.99 | fits=6.1 in phones;material=leather | phone .8 | g.4
Lumenorr | Amplified Cordless Phone with Answering Machine | 69.99 | handsets=2;colour=black | phone .5, mobility .5 | g.3
# SMRT Smart Home
Basewire | Wi-Fi Indoor Security Camera, 2-Pack | 32.99 | resolution=1080p;pack_size=2 | smart_home .9, dog .1 | g.1 d.055
Lumenorr | Smart Deadbolt with Keypad | 219.00 | colour=satin nickel;connectivity=Wi-Fi | smart_home 1, diy .3 | g.05
# PHOT Cameras
Basewire | Compact Digital Camera, 20 MP | 64.99 | sensor=20 MP;colour=silver | photography .7, travel .3 | a9:16 g.4 d.06
# WEAR Wearables
Basewire | Pedometer Watch with Heart Rate | 24.99 | colour=black;battery=10 days | running .4, mobility .3, strength .2 | g.3 d.06

## HOME Home & Kitchen | .010-.035 | .20
# COOK Cookware
Homespar | Starter Pots and Pans Set, 12 Pieces | 44.99 | material=nonstick aluminum;pieces=12 | cooking .9 | g.3 d.05
Homespar | Kitchen Utensil Set with Holder, 15 Pieces | 16.99 | material=silicone, wood;pieces=15 | cooking .8, baking .3 | g.3
Stovequill | Copper Core Sauté Pan, 3 qt | 285.00 | material=copper core stainless;capacity=3 qt | cooking 1 | g.4
Stovequill | Forged Knife Block Set, 9 Pieces | 340.00 | material=German-style steel, acacia;pieces=9 | cooking 1, barbecue .2 | g.5
Homespar | Glass Food Storage Containers, 24 Pieces | 29.99 | material=borosilicate glass;pieces=24 | cooking .7, cleaning .2 | g.2
Homespar | Cast Iron Skillet, 12 in | 19.99 | material=cast iron | cooking .9, barbecue .4 | g.3
# BAKE Bakeware
Homespar | Baking Sheet and Muffin Tin Set, 5 Pieces | 17.99 | material=carbon steel;pieces=5 | baking .9 | g.15
Homespar | Hand Mixer, 5 Speed | 19.99 | power=250 W | baking .9, kitchen_appliances .5 | g.15
Stovequill | Stoneware Loaf and Pie Dish Set | 98.00 | material=stoneware;pieces=4 | baking 1 | g.6
# COFT Coffee & Tea Equipment
Homespar | 12-Cup Drip Coffee Maker | 24.99 | capacity=12 cups;colour=black | coffee .9, kitchen_appliances .5 | g.15
Stovequill | Dual Boiler Espresso Machine | 1190.00 | pressure=9 bar;colour=polished steel | coffee 1, kitchen_appliances .4 | g.1 d.070
Homespar | Stainless Travel Mug, 16 oz | 13.99 | capacity=16 oz;colour=black | coffee .7, tea .4, travel .3 | g.4
Stovequill | Hand-Thrown Stoneware Mugs, Set of 4 | 72.00 | material=stoneware;pack_size=4 | tea .7, coffee .7, home_decor .4 | g.7
# APPL Kitchen Appliances
Homespar | Compact Refrigerator, 3.2 cu ft | 149.00 | capacity=3.2 cu ft;colour=black | kitchen_appliances .8, furniture .2 | d.05 g.05
Homespar | Rice Cooker, 6 Cup | 18.99 | capacity=6 cups | kitchen_appliances .8, cooking .6 | g.15
Homespar | Personal Blender with Two Cups | 27.99 | power=300 W;capacity=20 oz | kitchen_appliances .8, strength .3 | g.2 d.06
Homespar | Electric Can Opener | 21.99 | colour=white | kitchen_appliances .6, mobility .5 | g.1
Stovequill | Countertop Convection Oven, 10 Functions | 329.00 | power=1800 W;colour=stainless | kitchen_appliances 1, baking .5, cooking .4 | g.2
Homespar | 0.7 cu ft Microwave, 700 W | 64.99 | power=700 W;capacity=0.7 cu ft | kitchen_appliances 1 | g.05
# FURN Furniture
Homespar | Metal Platform Bed Frame, Full | 84.99 | bed_size=Full;material=steel | furniture .9, bedding .4 | g.01 d.05
Homespar | Futon Sofa Bed, Linen Look | 179.00 | colour=charcoal;material=polyester, steel | furniture 1 | g.01 d.06
Homespar | 4-Drawer Dresser, Fabric Bins | 58.99 | colour=gray;material=steel, fabric | furniture .9 | g.02
Ashcombe Loft | Solid Oak Coffee Table | 495.00 | colour=natural oak;material=solid oak | furniture 1, home_decor .4 | g.01 d.110
Ashcombe Loft | Leather Accent Chair | 780.00 | colour=saddle;material=top-grain leather | furniture 1, home_decor .4 | g.01
Homespar | Folding Dining Chairs, Set of 4 | 74.99 | pack_size=4;material=steel, vinyl | furniture .7, party .4 | g.01
Ashcombe Loft | Upholstered Entry Bench with Storage | 189.00 | colour=cream;load=300 lb | furniture .9, home_decor .4 | g.02
# DECO Decor & Lighting
Homespar | LED Desk Lamp with USB Port | 19.99 | colour=white;settings=5 | home_decor .5, home_office .6 | a12:17.9 g.1
Homespar | Full-Length Wall Mirror, 48 in | 29.99 | height=48 in;colour=black | home_decor .8, womenswear .2 | g.02 d.115
Homespar | Removable Peel-and-Stick Wallpaper, 33 sq ft | 24.99 | colour=terrazzo | home_decor .9, diy .4 | g.02 d.055
Maison Verrel | Hand-Knotted Wool Rug, 6 x 9 ft | 690.00 | colour=ivory/rust;material=wool | home_decor 1, furniture .3 | g.01
Maison Verrel | Scented Candle Trio, Amber, Fig Leaf, Smoke | 92.00 | pack_size=3 x 6 oz | home_decor .7, fragrance .6 | c75 g.8
Homespar | Picture Frames, 8 x 10 in, 6-Pack | 21.99 | colour=black;pack_size=6 | home_decor .8, photography .3 | g.15
# BEDD Bedding & Bath
Homespar | Twin XL Microfiber Bedding Set, 6 Pieces | 44.99 | bed_size=Twin XL;colour=gray/white;pieces=6 | bedding .9 | a16.5:17.9 g.2
Homespar | Bed Pillows, Standard, 2-Pack | 17.99 | pack_size=2;material=polyester fill | bedding .9 | c540 g.02
Homespar | Mattress Topper, 2 in Foam, Twin XL | 59.99 | bed_size=Twin XL;height=2 in | bedding .9 | g.02
Homespar | Bath Towel Set, 6 Pieces | 18.99 | colour=navy;pieces=6 | bedding .6, home_decor .3 | g.1
Maison Verrel | Belgian Linen Duvet Cover Set, King | 289.00 | bed_size=King;colour=flax;material=linen | bedding 1, home_decor .3 | g.3
Maison Verrel | Hungarian Goose Down Pillow, Queen | 168.00 | bed_size=Queen;material=goose down, cotton | bedding 1 | g.2
Homespar | Heated Throw Blanket, 50 x 60 in | 36.99 | dimensions=50 x 60 in;settings=3 | bedding .7, mobility .3 | g.5
# CLEN Vacuums & Cleaning Tools
Homespar | Bagless Upright Vacuum | 69.99 | weight=11 lb;capacity=0.5 gal | cleaning .9 | g.02 d.05
Homespar | Broom and Dustpan Set | 14.99 | height=52 in | cleaning .8 | g.0
Cleanthrift | Lint Roller, 5 x 90 Sheets | 11.99 | pack_size=450 sheets | cleaning .6, dog .4, cat .5 | c120 g.0
# STOR Storage & Laundry
Homespar | Portable Shower Caddy, Mesh | 11.99 | colour=black;material=mesh | cleaning .3, travel .4 | a17:17.9 g.05
Homespar | Rolling Laundry Hamper, 3 Section | 32.99 | colour=gray;capacity=140 L | cleaning .6 | g.02
Homespar | Under-Bed Storage Bags, 4-Pack | 21.99 | pack_size=4;capacity=90 L | bedding .4, home_decor .3, cleaning .3 | g.01
Homespar | Slim Velvet Hangers, 50-Pack | 19.99 | pack_size=50;colour=black | home_decor .3, womenswear .3, menswear .2 | g.0
Ashcombe Loft | Woven Seagrass Baskets, Set of 3 | 68.00 | material=seagrass;pack_size=3 | home_decor .9 | g.3

## GRDN Garden, DIY & Car | .010-.035 | .15
# PLNT Gardening
Handyvale | Garden Hand Tool Set, 5 Pieces | 14.99 | pieces=5 | gardening .9 | g.3 d.05
Ferrant & Oake | Copper Watering Can, 1.5 gal | 86.00 | material=copper;capacity=1.5 gal | gardening .8, home_decor .4 | g.7
Handyvale | Nitrile-Coated Garden Gloves, 6 Pairs | 12.99 | pack_size=6 pairs | gardening .8, diy .3 | c300 g.1
Handyvale | All-Purpose Plant Food, 8 lb | 17.99 | pack_size=8 lb | gardening .9 | c120 g.0
Mossgarth | Low-Light Houseplant Trio in 4 in Pots | 36.00 | pack_size=3 | gardening .7, home_decor .7 | g.6 d.09
# LAWN Lawn & Outdoor Living
Handyvale | Zero Gravity Lounge Chair | 47.99 | load=300 lb;colour=gray | gardening .4, furniture .5, barbecue .2 | g.1
Ferrant & Oake | Teak Garden Bench, 5 ft | 480.00 | material=teak;length=5 ft | gardening .7, furniture .7 | g.1
Handyvale | Snow Shovel, 24 in Poly Blade | 27.99 | width=24 in | gardening .4, diy .5 | g.0
# GRIL Grills & Outdoor Cooking
Handyvale | Tabletop Charcoal Grill, 14 in | 24.99 | cooking_area=147 sq in | barbecue .9, hiking .2 | g.1
# TOOL Tools & Hardware
Handyvale | Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces | 19.99 | pieces=39 | diy .8 | g.3
Handyvale | 12 V Compact Drill with Bits | 34.99 | battery=12 V | diy .9 | g.2 d.06
Ferrant & Oake | Bench Chisel Set, 6 Pieces, Ash Handles | 148.00 | pieces=6;material=chrome-vanadium steel, ash | diy .9, crafts .5 | g.5
Handyvale | LED Flashlights, 2-Pack | 15.99 | pack_size=2;battery=AAA | diy .5, hiking .4, car .3 | g.2
Boltmere | Wet/Dry Shop Vacuum, 6 gal | 89.00 | capacity=6 gal;power=5 HP | diy .8, cleaning .5, car .4 | g.05
Handyvale | Carbon Monoxide and Smoke Alarm, 2-Pack | 39.99 | pack_size=2;battery=10 year | diy .5, smart_home .4 | g.02
Handyvale | Furnace Filters 16 x 25 x 1, 6-Pack | 32.99 | pack_size=6;filter=MERV 8 | diy .5, cleaning .5 | c300 g.0
Handyvale | Duct Tape, 3 Rolls | 10.99 | pack_size=3 | diy .7 | c240 g.0
Handyvale | Picture Hanging Strips, 44 Pairs | 13.99 | pack_size=44 pairs | diy .4, home_decor .6 | a14:17 c240 g.0
# CARS Car Care & Accessories
Motorwick | Universal Seat Covers, Full Set | 34.99 | colour=black/gray;material=polyester | car .9 | g.05 d.115
Motorwick | Beam Wiper Blades, Pair | 19.99 | length=26 in + 18 in | car .9 | c270 g.0 d.045
Motorwick | Microfiber Cloths, 36-Pack | 14.99 | pack_size=36 | car .7, cleaning .6 | c180 g.02
Motorwick | Emergency Roadside Kit, 65 Pieces | 38.99 | pieces=65 | car .9, travel .3 | g.4
Ferrant & Oake | Leather Conditioner and Detailing Set | 78.00 | pieces=7 | car .9 | c200 g.5
Motorwick | OBD2 Code Reader | 24.99 | connectivity=OBD2 | car .9, diy .3 | g.1
Motorwick | Car Air Fresheners, 8-Pack | 9.99 | pack_size=8;scent=new car | car .6 | c60 g.02
Motorwick | Folding Trunk Organizer | 23.99 | colour=black | car .7, travel .3 | g.2

## SPRT Sports & Outdoors | .010-.030 | .20
# RUNN Running
Fitmarrow | Women's Athletic Sneakers, Slip-On | 26.99 | dep=W;sz=S35:43;colour=gray/pink;material=mesh | running .5, womenswear .6 | f-1 d.06
Fitmarrow | Men's Athletic Sneakers | 29.99 | dep=M;sz=S39:48;colour=black;material=mesh | running .5, menswear .6 | f-1 d.05
Alpenquist | Carbon Plate Racing Shoes | 239.00 | dep=U;sz=S35:48;colour=neon yellow;material=engineered mesh | running 1 | f-1 g.02
# CYCL Cycling
Fitmarrow | Bike Helmet with Rear Light | 24.99 | head_size=56-61 cm;colour=black | cycling .9 | g.1
Alpenquist | Carbon Road Bike, 12 Speed, 56 cm | 2350.00 | frame=carbon, 56 cm | cycling 1 | g.01
# YOGA Yoga & Pilates
Fitmarrow | Basic Yoga Mat, 1/4 in | 11.99 | colour=teal;material=PVC | yoga .8 | g.1 a15:17.9
Fitmarrow | Women's Seamless Sports Bra, 3-Pack | 22.99 | dep=W;sz=A;colour=black/gray/pink;material=nylon-spandex | yoga .6, running .5, womenswear .4 | f-1 g.05
# STRN Strength Training
Fitmarrow | Neoprene Dumbbells, 5 lb, Pair | 16.99 | weight=5 lb;pack_size=2 | strength .7, yoga .3, mobility .3 | g.1
Alpenquist | Magnetic Rowing Machine, Folding | 590.00 | load=300 lb | strength .8, running .2 | g.02
Fitmarrow | Under-Desk Pedal Exerciser | 46.99 | colour=black | mobility .7, home_office .2, strength .2 | g.3
# HIKE Camping & Hiking
Fitmarrow | Polyester Sleeping Bag, 40 °F | 26.99 | colour=blue;weight=3 lb | hiking .7 | a8:17 g.1
Fitmarrow | Folding Camp Chair with Cup Holder | 21.99 | load=250 lb;colour=red | hiking .5, fishing .5, party .3 | g.1
Alpenquist | Ultralight 2-Person Tent | 429.00 | capacity=2 person;weight=2.4 lb | hiking 1, travel .3 | g.1
# SWIM Swimming
Fitmarrow | Women's Tankini Set with Skirt | 34.99 | dep=W;sz=A;colour=black/tropical;material=nylon-spandex | swimming .6, womenswear .7 | f-1 g.02
# TEAM Team Sports
Courtbrisk | Pickleball Paddle Set, 2 Paddles and 4 Balls | 39.99 | pieces=6;material=fiberglass | team_sports .9 | g.5 a11:17 l2022-04
Courtbrisk | Carbon Fiber Pickleball Paddle | 149.00 | material=raw carbon fiber;weight=8 oz | team_sports 1 | g.4 l2023-03
# FISH Fishing
Fitmarrow | Telescopic Fishing Rod Kit | 24.99 | length=6 ft 11 in;pieces=20 | fishing .9 | g.3 a8:15 d.06
# GOLF Golf
Fitmarrow | Recycled Golf Balls, 48 Pack | 22.99 | pack_size=48 | golf .9 | c90 g.05

## BEAU Beauty & Health | .005-.020 | .15
# SKIN Skincare
Plainly Kept | Daily Moisturizing Lotion, 20 oz | 8.99 | pack_size=20 oz | skincare .8 | c60 g.0
Plainly Kept | Oil-Free Face Wash, 2-Pack | 9.99 | pack_size=2 x 6 oz | skincare .8 | a12:17 c60 g.0
Ondivelle | Renewal Face Cream, 1.7 oz | 185.00 | pack_size=1.7 oz | skincare 1 | c90 g.4
Dermwillow | Acne Patches, 108 Count | 12.99 | pack_size=108 | skincare .7 | a12:17.9 c45 g.05
# MAKE Makeup
Plainly Kept | Tinted Lip Balm, 4-Pack | 8.49 | pack_size=4 | makeup .8, skincare .3 | a11:17 c90 g.2
Ondivelle | Radiance Cushion Compact | 68.00 | colour=light neutral;pack_size=0.5 oz | makeup 1 | c90 g.2
Rosquine | Waterproof Liquid Eyeliner, 2-Pack | 11.99 | colour=black;pack_size=2 | makeup .9 | a14:17.9 c75 g.02
# HAIR Haircare
Plainly Kept | 2-in-1 Shampoo and Conditioner, 32 oz | 7.99 | pack_size=32 oz | haircare .8 | c75 g.0
Ondivelle | Bond Repair Treatment Mask, 8 oz | 58.00 | pack_size=8 oz | haircare 1 | c75 g.2
Maneleigh | Satin Bonnet and Pillowcase Set | 18.99 | colour=black;material=satin | haircare .7, bedding .3 | g.4
Plainly Kept | 1 in Ceramic Flat Iron | 21.99 | settings=5;colour=black | haircare .9 | a13:17.9 g.1 d.05
# SHAV Shaving & Grooming
Plainly Kept | Disposable Razors, 3-Blade, 18 Count | 10.99 | pack_size=18 | shaving .9 | c75 g.0
Ondivelle | Badger-Style Brush, Bowl and Soap Set | 98.00 | pieces=4;material=horn-effect resin | shaving .9 | g.8
Plainly Kept | Shaving Gel, 3 x 7 oz | 9.49 | pack_size=3 x 7 oz | shaving .8 | c90 g.0
# FRAG Fragrance
Plainly Kept | Body Spray, Cool Cedar, 3-Pack | 12.99 | pack_size=3 x 4 oz;scent=cedar | fragrance .7, menswear .1 | a12:17.9 c75 g.1
Ondivelle | Parfum No. 12, Iris and Suede, 3.4 oz | 240.00 | pack_size=3.4 oz;scent=iris, suede | fragrance 1 | c365 g.6
# VITA Vitamins & Supplements
Caredale | Vitamin C 1000 mg, 300 Tablets | 12.49 | pack_size=300 | vitamins .9 | c200 g.0
Caredale | Calcium 600 mg with D3, 250 Tablets | 11.99 | pack_size=250 | vitamins .8, mobility .2 | c125 g.0
Caredale | Fiber Supplement Powder, 114 Servings | 19.99 | pack_size=114 servings | vitamins .7, mobility .2 | c60 g.0
Vitaharrow | Adults 50+ Multivitamin, 200 Tablets | 17.49 | pack_size=200 | vitamins .8, mobility .3 | c200 g.0
Vitaharrow | Probiotic, 50 Billion CFU, 60 Capsules | 34.99 | pack_size=60 | vitamins 1 | c60 g.0
Ondivelle | Collagen Peptides, Unflavored, 20 oz | 41.99 | pack_size=20 oz | vitamins .8, skincare .4 | c42 g.05
Caredale | Meal Replacement Shakes, Chocolate, 24 x 8 oz | 38.99 | pack_size=24 x 8 oz;flavour=chocolate | vitamins .6, mobility .4 | c24 g.0
# MOBI Health & Mobility Aids
Caredale | Adjustable Aluminum Walking Cane | 16.99 | load=300 lb;height=31-40 in | mobility .9 | g.05
Meridock | Carbon Fiber Rollator, 11 lb | 429.00 | weight=11 lb;load=300 lb | mobility 1 | g.05
Caredale | Bed Assist Rail with Storage Pocket | 39.99 | load=300 lb | mobility .9, bedding .1 | g.02 d.05
Caredale | Suction-Free Bath Grab Bars, 2-Pack | 27.99 | length=16 in;material=stainless steel | mobility .8, diy .3 | g.0
Caredale | Raised Toilet Seat with Arms | 46.99 | load=300 lb;height=5 in | mobility 1 | g.0
Meridock | Rechargeable Hearing Amplifiers, Pair | 199.00 | battery=20 h;pack_size=2 | mobility .9, audio .1 | g.05 d.115
Caredale | Incontinence Underwear, Large, 72 Count | 44.99 | pack_size=72;waist=44-58 in | mobility .7 | c30 g.0
Caredale | Compression Knee-High Stockings, 20-30 mmHg | 21.99 | dep=U;sz=A;colour=beige;material=nylon-spandex | mobility .8 | f-1 c180 g.0
Meridock | Talking Blood Glucose Meter Kit | 34.99 | pack_size=100 strips | mobility .5, vitamins .4 | c50 g.0
Caredale | Reading Glasses, +2.00, 5-Pack | 18.99 | strength=+2.00;pack_size=5 | mobility .5, fiction .3, nonfiction .3 | c365 g.05
Meridock | Massage Cushion with Heat | 64.99 | settings=4;colour=black | mobility .7, home_office .2, car .1 | g.5
Caredale | Reusable Gel Ice Packs, 3-Pack | 17.99 | pack_size=3 | mobility .6, team_sports .3, running .3 | g.0
# PERS Personal & Oral Care
Plainly Kept | Whitening Toothpaste, 6 oz, 5-Pack | 11.99 | pack_size=5 | cleaning .5, vitamins .2 | c150 g.0
Meridock | Sonic Electric Toothbrush with 4 Heads | 49.99 | modes=5;battery=30 days | skincare .3, vitamins .4, smart_home .1 | g.2
Meridock | Cordless Water Flosser | 39.99 | capacity=300 ml;modes=4 | vitamins .4, skincare .3 | g.1 d.06
Plainly Kept | Antiperspirant Stick, Unscented, 4-Pack | 13.49 | pack_size=4 | shaving .4, skincare .4 | a12:17.9 c120 g.0
Plainly Kept | Body Wash, Oat and Honey, 3 x 22 oz | 14.99 | pack_size=3 x 22 oz | skincare .7, haircare .3 | c90 g.02
Plainly Kept | Overnight Pads with Wings, 76 Count | 12.99 | pack_size=76 | womenswear .4, vitamins .2 | a11.5:17.9 c75 g.0
Caredale | First Aid Kit, 299 Pieces | 24.99 | pieces=299 | vitamins .4, hiking .3, car .3 | a0:14 g.1

## BOOK Books & Hobbies | .005-.015 | .40
# FICT Fiction
Fernhollow Press | Murder at the Quilting Bee | 8.99 | author=Dorothea Plimsoll;format=mass market paperback;pages=288;genre=cozy mystery | fiction 1, crafts .1 |
Fernhollow Press | The Long Fence, Large Print Edition | 19.99 | author=Wade Tallchester;format=large print paperback;pages=512;genre=western | fiction .9 |
Fernhollow Press | Wrecked for the Captain | 9.99 | author=Sable Monterran;format=paperback;pages=320;genre=romance | fiction 1 | g.2
Ravenscar & Holt | A Crown of Moth and Marrow | 18.99 | author=Isolde Vanterpool;format=paperback;pages=624;genre=fantasy romance | fiction 1 | a16:17.9 l2023-05
# NONF Nonfiction
Fernhollow Press | Daily Bread for Quiet Mornings: A Devotional | 12.99 | author=Ruth Ann Colgrove;format=hardcover;pages=384;genre=religion | nonfiction .5, religious_festive .8 | g.6
Fernhollow Press | Broke but Fed: Cheap Meals for One | 13.99 | author=Dev Castellane;format=paperback;pages=176;genre=cookbook | cooking .7, nonfiction .5 | g.4
Pentwhistle Books | The House That Wouldn't Leak: Home Repair in Plain English | 24.99 | author=Hank Oberdorf;format=paperback;pages=368;genre=home improvement | diy .7, nonfiction .6 | g.5
# BUSN Business & Careers
Fernhollow Press | Your First Real Budget | 11.99 | author=Marisol Teague;format=paperback;pages=160;genre=personal finance | business_books .7, nonfiction .5 | g.4 a16:17.9
# CRFT Crafts & Art Supplies
Cobblestitch | Acrylic Yarn, 12 Skeins, Assorted | 16.99 | pack_size=12 x 1.76 oz;material=acrylic | crafts .9 | c75 g.2
Cobblestitch | Quilting Fabric Bundle, 40 Fat Quarters | 39.99 | pack_size=40;material=cotton | crafts 1 | c120 g.4
Cobblestitch | Hot Glue Gun with 50 Sticks | 12.99 | pack_size=50 sticks | crafts .8, diy .4 | g.1
Knotwick | Die-Cutting Machine for Paper and Vinyl | 249.00 | connectivity=Bluetooth;width=12 in | crafts 1, stationery .3 | g.3 d.045
Cobblestitch | Diamond Dot Art Kit, Lighthouse, 12 x 16 in | 9.99 | dimensions=12 x 16 in | crafts .7, painting .4, puzzles .4 | a8:15 g.5
Daubney Lane | Sketchbook, 9 x 12 in, 100 Sheets | 11.99 | dimensions=9 x 12 in | painting .8, stationery .4 | a10:17.9 c150 g.3
# MUSI Musical Instruments
Basewire | 61-Key Portable Keyboard with Stand | 89.99 | keys=61 | music_making .8 | a6:14 g.6 d.055
Aldercrane | Solid-Top Acoustic Guitar, Rosewood Back | 640.00 | material=solid spruce, rosewood | music_making 1 | g.1
# PUZZ Games & Puzzles
Merrivane | Classic Checkers and Backgammon Set | 15.99 | players=2;dimensions=14 in | board_games .8 | a6:14 g.5
Merrivane | Pub Trivia Box, 800 Questions | 22.99 | players=2-12;age_range=14 years+ | board_games .7, party .6 | g.6
Merrivane | Playing Cards, Large Index, 4 Decks | 9.99 | pack_size=4 | board_games .6, party .3 | c365 g.2
Merrivane | 500-Piece Jigsaw, Covered Bridge, Large Pieces | 13.99 | pieces=500 | puzzles .9 | g.5
Merrivane | Sudoku for Every Day, Spiral Bound | 8.99 | format=spiral-bound;pages=256 | puzzles .9 | c100 g.3
# OFFC Office & Stationery
Homespar | Spiral Notebooks, College Ruled, 6-Pack | 12.99 | pages=140;pack_size=6 | stationery .8 | a11:17.9 c150 g.0
Quirelight | Birthday Card Assortment, 24 Cards | 17.99 | pack_size=24 | stationery .8, party .4 | c270 g.1
Foldersby | Two-Drawer File Cabinet, Locking | 89.99 | material=steel;colour=white | home_office .9, furniture .3 | g.0 d.045

## PETS Pets | .008-.030 | .10
# DOGS Dogs
Tuftington | Complete Dry Dog Food, Beef Flavor, 40 lb | 29.99 | pack_size=40 lb;life_stage=adult | dog 1 | c45 g.0
Hound & Harrow | Fresh-Baked Lamb Dog Food, 12 lb | 74.00 | pack_size=12 lb;life_stage=all | dog 1 | c21 g.0
Hound & Harrow | Small Breed Dry Food, Duck, 8 lb | 38.99 | pack_size=8 lb;life_stage=adult | dog .9 | c35 g.0
Barkenfell | Senior Dog Food, Chicken and Barley, 28 lb | 58.99 | pack_size=28 lb;life_stage=senior | dog .9 | c35 g.0
Tuftington | Wet Dog Food, Chunks in Gravy, 24 x 13 oz | 26.99 | pack_size=24 x 13 oz | dog .9 | c18 g.0
Tuftington | Crunchy Dog Biscuits, 10 lb | 13.99 | pack_size=10 lb | dog .9 | c60 g.1
Hound & Harrow | Freeze-Dried Beef Liver Treats, 16 oz | 32.99 | pack_size=16 oz | dog 1 | c45 g.3
Chewmoor | Long-Lasting Collagen Sticks, 12-Pack | 28.99 | pack_size=12 | dog .9 | c40 g.1
Tuftington | Rope Toys Assortment, 6-Pack | 10.99 | pack_size=6 | dog .9 | c120 g.3
Chewmoor | Squeaky Plush Toys, 5-Pack | 15.99 | pack_size=5 | dog .9 | c90 g.4 d.05
Tuftington | Machine Washable Pet Bed, 24 in | 19.99 | dimensions=24 x 18 in;colour=brown | dog .7, cat .6 | g.1
Hound & Harrow | Bolster Sofa Dog Bed, 44 in | 169.00 | dimensions=44 x 34 in;colour=charcoal;material=linen-look | dog 1, home_decor .2 | g.2
Tuftington | Nylon Leash and Collar Set | 11.99 | length=6 ft;colour=red | dog .9 | g.1
Tuftington | Puppy Training Pads, 100 Count | 23.99 | pack_size=100 | dog .8 | c40 g.0
Barkenfell | Waterproof Dog Coat, Medium | 27.99 | colour=yellow;chest_size=22-28 in | dog .9 | g.2 d.05
Barkenfell | Hard-Sided Travel Kennel, 36 in | 92.00 | dimensions=36 x 25 x 27 in | dog .8, travel .3 | g.0
# CATS Cats
Tuftington | Dry Cat Food, Ocean Fish, 22 lb | 24.99 | pack_size=22 lb;life_stage=adult | cat 1 | c60 g.0
Whiskerfold | Grain-Free Cat Food, Rabbit, 10 lb | 62.00 | pack_size=10 lb;life_stage=all | cat 1 | c35 g.0
Whiskerfold | Senior Cat Pâté, 24 x 5.5 oz | 48.00 | pack_size=24 x 5.5 oz;life_stage=senior | cat .9 | c20 g.0
Mewsbury | Kitten Dry Food, Chicken, 7 lb | 21.99 | pack_size=7 lb;life_stage=kitten | cat .8 | c30 g.0
Tuftington | Clay Litter, 50 lb | 12.99 | pack_size=50 lb | cat .9 | c28 g.0
Whiskerfold | Natural Tofu Litter, 4 x 6 lb | 39.99 | pack_size=4 x 6 lb | cat .9 | c35 g.0
Tuftington | Covered Litter Box with Scoop | 25.99 | colour=gray | cat .9 | g.0
Mewsbury | Lickable Cat Treats, 50 Tubes | 18.99 | pack_size=50 | cat 1 | c40 g.3
Tuftington | Cardboard Scratching Pads, 5-Pack | 14.99 | pack_size=5 | cat .9 | c150 g.1
Whiskerfold | Window Hammock Perch | 34.99 | load=40 lb | cat .9 | g.3 d.06
Whiskerfold | Modern Wall-Mounted Cat Shelves, Set of 4 | 155.00 | pack_size=4;material=birch | cat .9, home_decor .3 | g.1 d.085
Tuftington | Interactive Ball Track Toy | 9.99 | height=3 tier | cat .9 | g.3
# HLTH Pet Health & Grooming
Vetharbor | Flea and Tick Drops for Dogs 21-55 lb, 6 Doses | 58.99 | weight_range=21-55 lb;pack_size=6 | dog 1 | c180 g.0
Vetharbor | Flea and Tick Drops for Cats, 6 Doses | 52.99 | weight_range=over 5 lb;pack_size=6 | cat 1 | c180 g.0
Vetharbor | Hip and Joint Chews for Dogs, 120 Count | 29.99 | pack_size=120 | dog .9 | c60 g.0
Vetharbor | Hairball Control Gel, 2 Tubes | 14.99 | pack_size=2 x 3.5 oz | cat .8 | c75 g.0
Tuftington | Deshedding Brush | 12.99 | width=4 in | dog .8, cat .8 | g.1
Vetharbor | Quiet Pet Nail Grinder | 27.99 | battery=USB rechargeable | dog .8, cat .6 | g.1 d.05
Barkenfell | Oatmeal Pet Shampoo, 1 gal | 21.99 | pack_size=1 gal | dog .9, cat .2 | c150 g.0
Vetharbor | Calming Chews for Dogs, 90 Count | 25.99 | pack_size=90 | dog .8 | c45 g.0

## GROC Grocery & Household | .005-.015 | .05
# COFF Coffee & Tea
Pantry Acre | Ground Coffee, Classic Roast, 40 oz | 13.99 | pack_size=40 oz;roast=medium | coffee .9 | c40 g.0
Goldenrook | Estate Reserve Coffee, Whole Bean, 12 oz | 34.00 | pack_size=12 oz;roast=medium-light | coffee 1 | c20 g.5
Pantry Acre | Decaf Coffee Pods, 48 Count | 18.99 | pack_size=48;roast=medium | coffee .8 | c40 g.0
Pantry Acre | Black Tea Bags, 312 Count | 8.99 | pack_size=312 | tea .9 | c110 g.0
Goldenrook | First Flush Darjeeling, 4 oz Tin | 38.00 | pack_size=4 oz | tea 1 | c50 g.6
# SNAC Snacks & Sweets
Pantry Acre | Microwave Popcorn, Butter, 36 Bags | 14.99 | pack_size=36 | snacks .9, tv .1 | a6:17.9 c45 g.0
Goldenrook | Handmade Truffles, 36 Piece Box | 78.00 | pack_size=36 | snacks .7 | c60 g.9
Pantry Acre | Fun Size Candy Mix, 5 lb | 19.99 | pack_size=5 lb | snacks .7, party .7 | a4:14 c120 g.05
Crumbleigh | Sugar-Free Hard Candy, 2 lb | 12.99 | pack_size=2 lb | snacks .7, mobility .1 | c45 g.1
Pantry Acre | Sparkling Water Variety Pack, 24 Cans | 15.99 | pack_size=24 x 12 oz | snacks .7 | c14 g.0
Goldenrook | Energy Drink, Zero Sugar, 24 x 12 oz | 37.99 | pack_size=24 x 12 oz | snacks .5, gaming .4, strength .3 | c21 a16:17.9 g.0
# PNTY Pantry
Pantry Acre | Instant Ramen Noodles, 24-Pack | 9.99 | pack_size=24;flavour=chicken | snacks .5, cooking .3 | a13:17.9 c30 g.0
Pantry Acre | Peanut Butter, Creamy, 2 x 40 oz | 12.99 | pack_size=2 x 40 oz | snacks .5, cooking .4 | a3:15 c60 g.0
Pantry Acre | Boxed Macaroni and Cheese, 18-Pack | 17.99 | pack_size=18 | cooking .4, snacks .3 | a3:15 c45 g.0
Goldenrook | Aged Balsamic Vinegar, 8.5 oz | 46.00 | pack_size=8.5 oz | cooking .9 | c180 g.6
Pantry Acre | Vegetable Oil, 1 gal | 9.99 | pack_size=1 gal | cooking .8, baking .3 | c75 g.0
Pantry Acre | Canned Soup Variety Case, 12 Cans | 21.99 | pack_size=12 | cooking .5, snacks .3 | c30 g.0
Verdantry | Organic Quinoa and Lentil Mix, 4 lb | 19.99 | pack_size=4 lb | cooking .8, vitamins .3 | c60 g.0
Pantry Acre | Old-Fashioned Oats, 10 lb | 13.49 | pack_size=10 lb | cooking .6, baking .4 | c75 g.0
Pantry Acre | Long-Life Milk, 12 x 32 oz | 24.99 | pack_size=12 x 32 oz | cooking .4, tea .3, coffee .3 | a2:12 c21 g.0
# HSHD Household Supplies
Cleanthrift | Laundry Detergent, 300 Loads, Pail | 17.99 | pack_size=300 loads;scent=original | cleaning .9 | c150 g.0
Verdantry | Refillable Cleaning Starter Set, 4 Bottles | 42.00 | pack_size=4 bottles;scent=unscented | cleaning .9 | g.3
Cleanthrift | Bath Tissue, 1-Ply, 48 Rolls | 21.99 | pack_size=48 rolls | cleaning .8 | c60 g.0
Verdantry | Bamboo Toilet Paper, 24 Rolls | 38.99 | pack_size=24 rolls | cleaning .8 | c50 g.0
Cleanthrift | Tall Kitchen Trash Bags, 13 gal, 200 Count | 18.99 | pack_size=200 | cleaning .8 | c120 g.0
Cleanthrift | Disinfecting Wipes, 6 x 80 | 19.99 | pack_size=480 wipes | cleaning .8 | c75 g.0
Cleanthrift | AA Batteries, 48-Pack | 16.99 | pack_size=48 | diy .4, cleaning .3, gaming .2 | c240 g.02
Cleanthrift | Facial Tissues, 18 Boxes | 26.99 | pack_size=18 boxes | cleaning .7 | c90 g.0
Cleanthrift | Dish Soap, 3 x 38 oz | 11.99 | pack_size=3 x 38 oz;scent=citrus | cleaning .8 | c90 g.0
Verdantry | Wool Dryer Balls, 6-Pack | 15.99 | pack_size=6;material=wool | cleaning .7 | g.1
Cleanthrift | LED Bulbs, 60 W Equivalent, 24-Pack | 24.99 | pack_size=24;wattage=9 W | cleaning .3, diy .6 | c540 g.0
"""


def listing_day(rng: random.Random, extra: dict) -> date:
    """About 60% listed by 2020, 30% in 2021-2023, 10% later. Consumables are staples: 80/15/5."""
    early, middle = (0.80, 0.95) if "c" in extra else (0.60, 0.90)
    roll = rng.random()
    first, last = (
        (date(2016, 6, 1), date(2020, 12, 15)) if roll < early
        else (date(2021, 1, 4), date(2023, 12, 15)) if roll < middle
        else (date(2024, 1, 8), date(2026, 5, 31))
    )
    return first + timedelta(days=rng.randrange((last - first).days))


def main() -> None:
    taken = {
        int(r["store"]["sku"][-4:])
        for name in ("catalogue.jsonl", "catalogue_versions.jsonl")
        for r in map(json.loads, CATALOGUE.with_name(name).read_text(encoding="utf-8").splitlines())
        if "store" in r
    }
    records = build(TABLE, BRANDS | NEW_BRANDS, taken, listing_day)
    OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
    print(f"{len(records)} products -> {OUT}")


if __name__ == "__main__":
    main()
