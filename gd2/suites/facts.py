"""noul_facts: messages assembled from independent latent facts, each worded several ways.

A question is only asked when its fact was written into the text. In FACTS the first wording of
each side states the fact outright; the others imply it.
"""

from __future__ import annotations

from collections import Counter
from typing import NamedTuple

from ..schema import Item
from ._build import noul, number, seeded


class Fact(NamedTuple):
    question: str
    true: tuple[str, str, str]
    false: tuple[str, str, str]


class Domain(NamedTuple):
    openers: tuple[str, ...]
    slots: dict[str, tuple[str, ...]]
    facts: dict[str, Fact]


DOMAINS = {
    "order": Domain(
        ("Hello, this is about the {item} I ordered.", "Order note, one {item}.", "Hi, a few words about my {item}."),
        {"item": ("desk lamp", "teapot", "wall clock", "picture frame", "fruit bowl", "plant stand")},
        {
            "damaged": Fact(
                "Did the item arrive physically damaged?",
                ("The {item} arrived damaged.",
                 "When I lifted the {item} out of the box, a piece had snapped clean off.",
                 "There's a crack down one side of the {item}, and it was there when I opened the parcel."),
                ("The {item} arrived in perfect condition.",
                 "I've checked the {item} all over and there isn't a mark or a chip on it.",
                 "The {item} looked exactly like the photos when I unpacked it, every edge clean.")),
            "late": Fact(
                "Did the delivery arrive later than promised?",
                ("The delivery came later than you promised.",
                 "You promised it for Tuesday the 4th and the courier turned up on Friday the 7th.",
                 "I was told delivery would take two days. It took nine."),
                ("The delivery came on the promised date.",
                 "You said Thursday the 12th, and it was on my doorstep on Wednesday the 11th.",
                 "You quoted five days for delivery and it took three.")),
            "gift": Fact(
                "Is the item a present for someone else?",
                ("I bought it as a gift.",
                 "My nephew gets to unwrap it on his birthday.",
                 "It's meant as a surprise for my neighbour, who just moved in."),
                ("I bought it for myself, not as a gift.",
                 "I needed one for my own flat after my old one gave out.",
                 "It has a spot in my own study, where I look at it every day.")),
            "wants_refund": Fact(
                "Is the customer asking for their money back?",
                ("Please refund me.",
                 "I'd like the full amount returned to the card I paid with.",
                 "No replacement and no voucher, please; just put the money back in my bank."),
                ("I'm not asking for a refund.",
                 "All I want from you is a copy of the care instructions.",
                 "I'm keeping it, and the only reason I write is to ask which cloth to clean it with.")),
            "repeat_customer": Fact(
                "Has the customer bought from this shop before this order?",
                ("I have ordered from you before.",
                 "This is my fourth order with you this year.",
                 "The mirror I got from you two years ago is still the best thing in my hallway."),
                ("This is the first time I've bought anything from you.",
                 "I had never heard of your shop until a friend mentioned it, so this was my first go.",
                 "I only came across your shop last month and had to register as a new customer to place this order.")),
        }),
    "hotel": Domain(
        ("Review of our stay, {nights} nights.", "We stayed {nights} nights in {month}.", "Guest feedback form, {month}."),
        {"nights": ("two", "three", "four", "five"), "month": ("April", "June", "September", "October")},
        {
            "breakfast_included": Fact(
                "Was breakfast included in the room price?",
                ("Breakfast was included in the rate.",
                 "We never paid extra for the morning buffet; it came with the room.",
                 "The room rate already covered the eggs and pastries downstairs each morning."),
                ("Breakfast was not included in the rate.",
                 "The morning buffet was added to our bill at 14 a head.",
                 "Anyone who wanted to eat downstairs in the morning had to pay at the counter, us included.")),
            "noise": Fact(
                "Did noise disturb the guests' sleep?",
                ("Noise kept us awake at night.",
                 "The bar below us thumped until three and we barely closed our eyes.",
                 "We ended up with pillows over our heads because of the lorries under the window."),
                ("We were not disturbed by noise at night.",
                 "We slept straight through every night; you could hear a pin drop.",
                 "The street goes silent after dark and we woke up rested each day.")),
            "will_return": Fact(
                "Do the guests plan to stay at this hotel again?",
                ("We will stay here again.",
                 "We've already booked the same room for next year.",
                 "See you next summer, same week, same room!"),
                ("We will not stay here again.",
                 "Next time we're in town we'll book somewhere else.",
                 "That was our last visit; there are other hotels on that street.")),
            "pool_open": Fact(
                "Was the hotel pool open during the stay?",
                ("The pool was open while we were there.",
                 "We were in the hotel pool every afternoon.",
                 "Our towels never dried, because we couldn't stay out of the hotel pool."),
                ("The pool was closed while we were there.",
                 "The hotel pool had been drained for repairs before we came and was still empty when we left.",
                 "We packed swimsuits for nothing: the pool door stayed locked our whole stay.")),
            "came_by_car": Fact(
                "Did the guests drive to the hotel?",
                ("We drove to the hotel.",
                 "The hotel car park had a space for us every night.",
                 "After six hours behind the wheel, we were glad to see the front door."),
                ("We did not come by car.",
                 "Our train got in at noon and we walked over from the station.",
                 "We took a coach and wheeled our cases the last stretch.")),
        }),
    "tenant": Domain(
        ("Message from the tenant of flat {flat}.", "Hello, it's {flat} here.", "Flat {flat}, repairs inbox."),
        {"flat": ("2B", "3A", "4C", "5D", "6A", "7F", "9B")},
        {
            "leaking_now": Fact(
                "Is water still leaking at the time of writing?",
                ("The pipe under the sink is still leaking.",
                 "I'm emptying the bucket under the sink every two hours, and just did so again.",
                 "Water keeps dripping from the pipe onto the cupboard floor as I type."),
                ("The pipe under the sink has stopped leaking.",
                 "I turned the valve on Sunday and the cupboard under the sink has been bone dry since.",
                 "The drip under the sink dried up two days ago and nothing has come through since.")),
            "has_pet": Fact(
                "Does the tenant keep a pet?",
                ("I have a pet.",
                 "Please don't leave the front door open, or my cat will be out in a flash.",
                 "My dog barks at strangers but he's harmless."),
                ("I don't have any pets.",
                 "The scratches on the door were there when I moved in; I've never kept an animal here.",
                 "The previous tenant's dog left with him, and I live here without animals.")),
            "may_enter_alone": Fact(
                "Does the tenant allow workers to enter while the tenant is out?",
                ("You may let the plumber in while I'm out.",
                 "If I'm at work when the plumber comes, just use your spare key.",
                 "No need to wait for me to be home; the porter can open up for whoever you send."),
                ("Please do not let anyone in while I'm out.",
                 "Whoever comes has to come when I'm here to open the door myself.",
                 "I want to be present for any visit, so ring me first to agree a time.")),
            "rent_paid": Fact(
                "Has this month's rent been paid?",
                ("This month's rent has been paid.",
                 "This month's rent left my bank on the 1st and you confirmed that you got it.",
                 "You already sent me a receipt for this month's rent."),
                ("I haven't paid this month's rent yet.",
                 "This month's rent will go out on Friday, once my wages land.",
                 "I'm holding back this month's rent until this is sorted.")),
            "heating_works": Fact(
                "Is the heating working?",
                ("The heating is working.",
                 "At least the radiators are warm, so I'm not freezing.",
                 "The boiler hasn't given me any trouble, and every room is toasty."),
                ("The heating isn't working.",
                 "The radiators have been stone cold since Monday.",
                 "I'm wearing a coat indoors because the boiler won't fire up.")),
        }),
    "software": Domain(
        ("Ticket: {symptom}.", "Subject: {symptom}.", "Support request. In short: {symptom}."),
        {"symptom": ("the calendar shows the wrong week", "the export button does nothing",
                     "totals come out blank", "the search box freezes", "charts print upside down",
                     "new entries appear twice")},
        {
            "after_update": Fact(
                "Did the problem begin after an update was installed?",
                ("The problem began right after I installed the latest update.",
                 "It worked on Monday, I installed the new version on Tuesday, and it has misbehaved since.",
                 "When I roll back to the previous version it's fine; it never happened before I moved off that one."),
                ("The problem was there before I installed any update.",
                 "It has done this since the first day I had the program, and I've never updated it.",
                 "I'm on the same version I've had all year, no updates installed, yet this began last week.")),
            "data_lost": Fact(
                "Was any data permanently lost?",
                ("Some data is permanently lost.",
                 "Two weeks of entries are gone and there was no backup to restore them from.",
                 "Your engineer confirmed that the March records can't be recovered."),
                ("No data was lost.",
                 "I went through the records one by one and every single one is still there.",
                 "The entries that went missing came back in full from the backup.")),
            "others_affected": Fact(
                "Is anyone other than the writer affected by the problem?",
                ("Other people here are affected too.",
                 "Everyone on my team sees the same thing.",
                 "The woman at the next desk gets it on her machine as well."),
                ("I'm the only person affected.",
                 "I tried it at every other desk in the office and it works fine there; it's just mine.",
                 "I work alone and am the only one who has the program.")),
            "needed_today": Fact(
                "Does the writer need this solved today?",
                ("I need this fixed today.",
                 "My report has to be with a client by five this afternoon, and I can't send it until this works.",
                 "My presentation starts in two hours and it depends on this."),
                ("I don't need this fixed today.",
                 "Nothing of mine is due until the end of next month, so take your time.",
                 "Put me at the back of the queue; I won't need this before next quarter.")),
            "restarted": Fact(
                "Has the writer already restarted the program since the problem began?",
                ("I have already restarted the program.",
                 "Closing it and opening it again made no difference.",
                 "It behaves for a minute after each relaunch and then goes wrong again."),
                ("I haven't restarted the program yet.",
                 "I've left it running since it went wrong, because I was afraid to close it.",
                 "The program has been open the whole time. Should I close it and start it again?")),
        }),
    "vet": Domain(
        ("Message for the vet about {pet}, our terrier.", "Hello, I'm writing about our spaniel, {pet}.",
         "Enquiry form. Animal: {pet}, dog, six years old."),
        {"pet": ("Biscuit", "Rufus", "Pickle", "Monty", "Otto", "Bramble")},
        {
            "eating": Fact(
                "Is the dog eating normally?",
                ("He is eating normally.",
                 "He cleared his bowl this morning and came back for more, as always.",
                 "His appetite hasn't changed at all."),
                ("He is not eating normally.",
                 "He has turned away from his bowl since yesterday.",
                 "Even his favourite treats stay on the floor untouched.")),
            "vaccinated": Fact(
                "Are the dog's vaccinations up to date?",
                ("His vaccinations are up to date.",
                 "He had his yearly booster last month, so nothing is outstanding on his card.",
                 "According to his card, no jabs are due until next spring."),
                ("His vaccinations are not up to date.",
                 "His yearly booster was due in the spring and we never got round to it.",
                 "We keep meaning to book the jabs he should have had last year.")),
            "known_patient": Fact(
                "Has this clinic treated the dog before?",
                ("You have treated him before.",
                 "You took out two of his teeth last winter.",
                 "It was your team who stitched up his ear in May."),
                ("You have never treated him before.",
                 "We've just moved to the area and need to register him with you as a new patient.",
                 "His old vet retired, so we'd like to join your clinic. How do we sign him up?")),
            "trouble_walking": Fact(
                "Is the dog having trouble walking?",
                ("He is having trouble walking.",
                 "He holds his back left leg off the ground and hops along on three.",
                 "He used to race up the stairs, and now he has to be carried."),
                ("He is walking without any trouble.",
                 "He was tearing round the garden an hour ago.",
                 "He bounds up the stairs the same as ever.")),
            "wants_home_visit": Fact(
                "Is the owner asking for a vet to come to them?",
                ("Could someone come and see him at our home?",
                 "We can't get him into the car. Is there a vet who could come out to us?",
                 "Would one of your vets stop by the farm, so that we don't have to drive in?"),
                ("We'll bring him to the clinic; we don't need a home visit.",
                 "I can drive him over to you any time after four.",
                 "You're just round the corner, so we'll pop in with him.")),
        }),
    "party": Domain(
        ("Catering enquiry for a {occasion}.", "Hi, we're planning a {occasion}.", "Planning notes: {occasion}."),
        {"occasion": ("wedding party", "retirement do", "seventieth birthday", "naming day", "reunion", "leaving party")},
        {
            "outdoors": Fact(
                "Will the event be held outdoors?",
                ("The party will be held outdoors.",
                 "The tables will stand on the lawn, so please think about wind.",
                 "If it rains we'll need umbrellas, because there's no roof over the terrace we're using."),
                ("The party will be held indoors.",
                 "Everything happens inside the village hall.",
                 "Rain won't matter, since we're using the ballroom on the first floor.")),
            "alcohol": Fact(
                "Will alcohol be served?",
                ("Alcohol will be served.",
                 "Please chill a dozen bottles of sparkling wine.",
                 "My cousins are bringing a keg of beer for everyone."),
                ("No alcohol will be served.",
                 "It's a dry event, so soft drinks and tea.",
                 "The only drinks on the table will be water, juice and coffee.")),
            "date_fixed": Fact(
                "Has the date of the event been decided?",
                ("The date is fixed.",
                 "Invitations went out yesterday with Saturday the 14th printed on them.",
                 "We've paid the deposit for the 21st, so that day can't be moved."),
                ("We haven't settled on a date yet.",
                 "It will be either the first or the second weekend of June, depending on my aunt.",
                 "Once the family agrees on a day, I'll let you know.")),
            "meat_free": Fact(
                "Does at least one guest need a meat-free meal?",
                ("At least one guest needs a meat-free meal.",
                 "Three of the guests are vegetarian.",
                 "My grandfather hasn't touched meat in forty years, and he'll be at the table."),
                ("Nobody needs a meat-free meal.",
                 "We asked every guest, and they all want the roast beef.",
                 "Everyone who is coming eats meat; I checked with each of them.")),
            "over_fifty": Fact(
                "Will more than fifty guests attend?",
                ("More than fifty guests will attend.",
                 "There are 80 names on the list and every one of them has said yes.",
                 "Set up six tables of twelve; every seat will be taken."),
                ("Fewer than fifty guests will attend.",
                 "It's a small do, just the twenty-two of us.",
                 "Two tables of eight will seat everyone.")),
        }),
    "warehouse": Domain(
        ("Shift handover, bay {bay}.", "Notes for the next shift, bay {bay}.", "End of shift report ({bay})."),
        {"bay": ("N1", "N2", "S1", "S3", "E2", "W4")},
        {
            "forklift_ok": Fact(
                "Can the next shift use the forklift?",
                ("The forklift can be used.",
                 "Forklift came back from repair and moved pallets all afternoon without trouble; keys on the hook for you.",
                 "Forklift passed today's safety check and is charged for you."),
                ("The forklift can't be used.",
                 "Red tag on the forklift: nobody drives it until the brakes are replaced on Thursday.",
                 "We moved pallets by hand because the forklift won't start, and the mechanic isn't due before the weekend.")),
            "understaffed": Fact(
                "Did the shift have fewer workers than it needed?",
                ("We were short of staff.",
                 "Four of us covered a shift meant for seven.",
                 "Two people called in sick, no cover was found, and two stations stood empty."),
                ("We were not short of staff.",
                 "All seven posts were filled, with a trainee on top.",
                 "Someone called in sick, but a stand-in came before we started, so every station was staffed.")),
            "injury": Fact(
                "Was anyone hurt during the shift?",
                ("One person was hurt.",
                 "The first aider bandaged a packer's hand, sliced on a strap mid-shift.",
                 "A picker went to hospital with a broken wrist after falling off the steps at ten."),
                ("Nobody was hurt.",
                 "A crate fell but missed everyone, and the accident book has no entries for today.",
                 "The safety board went up by one tonight: 112 days without an injury.")),
            "truck_on_time": Fact(
                "Did the evening truck leave on schedule?",
                ("The evening truck left on schedule.",
                 "Evening truck was due out at 18:00 and cleared the gate at 18:00 on the dot.",
                 "No delays with the evening truck, which rolled out exactly when the plan said."),
                ("The evening truck did not leave on schedule.",
                 "Evening truck was due out at 18:00 and was still in the bay at 19:10.",
                 "The evening driver sat waiting for the last pallets an hour past departure time.")),
            "count_matches": Fact(
                "Did the stock count match the system?",
                ("The stock count matched the system.",
                 "Stock count, aisle 9: 340 on the shelf, 340 on the screen. The rest tallied too.",
                 "The stock count threw up no differences to report."),
                ("The stock count did not match the system.",
                 "Stock count, aisle 9: the screen says 340 and we found 312.",
                 "The stock count turned up 28 units that the system knows nothing about.")),
        }),
    "bicycle": Domain(
        ("For sale: {colour} touring bicycle.", "Selling my {colour} bicycle.", "Advert no. {no}: bicycle, {colour}."),
        {"colour": ("green", "silver", "dark blue", "orange", "cream"), "no": ("118", "204", "367", "452")},
        {
            "first_owner": Fact(
                "Is the seller the bicycle's first owner?",
                ("I am the first owner.",
                 "I bought it new from the shop in 2021 and nobody else has ever owned it.",
                 "It has been mine since the day it left the factory."),
                ("I am not the first owner.",
                 "I got it from a neighbour who had ridden it for years.",
                 "It had two owners before me, both careful.")),
            "negotiable": Fact(
                "Is the seller open to a lower price?",
                ("The price is negotiable.",
                 "Make me an offer; I'm not fixed on the asking price.",
                 "Say yes this week and I'll happily knock a bit off."),
                ("The price is not negotiable.",
                 "The asking price is what I'll take, so please keep your offers.",
                 "Hagglers will get no answer.")),
            "needs_repair": Fact(
                "Does the bicycle need a repair before it can be ridden?",
                ("It needs a repair before it can be ridden.",
                 "The chain has snapped, so you'd have to fit a new one before going anywhere.",
                 "It won't roll right now: the front wheel is bent and jams against the frame."),
                ("It can be ridden as it is, no repair needed.",
                 "It was serviced last week and I rode it to work this morning.",
                 "You could ride it twenty miles today; there's nothing left to fix.")),
            "will_deliver": Fact(
                "Will the seller bring the bicycle to the buyer?",
                ("I will deliver it to you.",
                 "I'm out in the van all weekend and will drop it at your door.",
                 "You needn't come and get it; I'll bring it over."),
                ("I will not deliver it.",
                 "You'll have to come to my house to pick it up.",
                 "I have no car, so whoever buys it has to come and fetch it.")),
            "lock_included": Fact(
                "Is a lock included in the sale?",
                ("A lock is included.",
                 "I'll throw in the lock and both keys at no extra cost.",
                 "The lock on the frame goes with it."),
                ("No lock is included.",
                 "You'll need to buy your own lock.",
                 "I'm keeping my lock for the next bike.")),
        }),
}


def _layout(rng, opener: str, lines: list[str]) -> str:
    style = rng.choice(("message", "bullets", "lines"))
    if style == "message":
        return " ".join([opener, *lines])
    if style == "bullets":
        return "\n".join([opener, *(f"- {s}" for s in lines)])
    return "\n".join([opener, "", *lines])


def noul_facts() -> list[Item]:
    """90 inputs, 3-4 questions each. Each question gets yes and no equally often (within one)."""
    rng = seeded("noul_facts")
    used: Counter = Counter()  # how often each question or wording was used, to rotate evenly
    flip = {(d, f): rng.random() < 0.5 for d, dom in DOMAINS.items() for f in dom.facts}
    # Start each rotation somewhere else, or an item would get all its facts in the same style.
    offset = {(d, f, side): rng.randrange(3) for d, dom in DOMAINS.items() for f in dom.facts for side in (True, False)}
    items = []
    for n in range(90):
        name = list(DOMAINS)[n % len(DOMAINS)]
        dom = DOMAINS[name]
        slots = {k: rng.choice(v) for k, v in dom.slots.items()}
        keys = list(dom.facts)
        rng.shuffle(keys)
        keys.sort(key=lambda k: used[name, k])
        shown = keys[: rng.choice((4, 5))]
        asked = shown[: rng.choice((3, 4))]
        rng.shuffle(shown)
        lines, labels, styles = [], {}, {}
        for key in shown:
            label = bool((used[name, key, "shown"] + flip[name, key]) % 2)
            used[name, key, "shown"] += 1
            wording = (used[name, key, label] + offset[name, key, label]) % 3
            used[name, key, label] += 1
            lines.append(dom.facts[key][1 if label else 2][wording].format(**slots))
            if key in asked:
                used[name, key] += 1
                labels[key] = label
                styles[key] = "implied" if wording else "explicit"
        opener = rng.choice(dom.openers).format(**slots)
        opener = opener[0].upper() + opener[1:]
        items.append(Item("", "noul_facts", _layout(rng, opener, lines),
                          {k: noul(dom.facts[k].question) for k in labels}, labels,
                          {"domain": name, "styles": styles}))
    rng.shuffle(items)
    return number(items)
