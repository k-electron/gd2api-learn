"""Probes that hold the facts still and change only how the question is put:
negation, option_order, paraphrase and batch_shape."""

from __future__ import annotations

from typing import Any

from ..schema import Item
from ._build import choice, noul, score, seeded

# positive question, negated question, text where the positive is true, text where it is false
NEGATION = (
    ("Is it true that the parcel arrived on time?", "Is it true that the parcel did not arrive on time?",
     "The parcel was promised for the 9th. On the 9th, at ten sharp, the bell rang and there it was.",
     "The parcel was promised for the 9th. I signed for it on the 13th."),
    ("Is it true that Tuesday's meeting took place?", "Is it true that Tuesday's meeting did not take place?",
     "We met on Tuesday as planned and agreed the budget in under an hour.",
     "With three people ill, Tuesday's meeting was called off an hour before the start."),
    ("Is it correct that the shop is open on Sundays?", "Is it correct that the shop is not open on Sundays?",
     "Shop hours: Mon-Sat 9-6, Sun 10-4.", "Shop hours: Mon-Fri 9-6, Sat 10-4, Sun closed."),
    ("Is it the case that the recipe contains nuts?", "Is it the case that the recipe does not contain nuts?",
     "Fold in the flour, the melted butter and a handful of chopped walnuts, then bake.",
     "Full list of ingredients: flour, butter, eggs, sugar and a pinch of salt."),
    ("Is it true that the home team won?", "Is it true that the home team did not win?",
     "Two goals in the last ten minutes, and the home team finished 3-2 up.",
     "The home team led at half time and lost 2-1 in the end."),
    ("Is it correct that the applicant has finished the training course?",
     "Is it correct that the applicant has not finished the training course?",
     "Applicant record: training course completed 14 February, certificate issued.",
     "Applicant record: four of six training modules attended, the last two still to do."),
    ("Is it the case that the flat has a balcony?", "Is it the case that the flat does not have a balcony?",
     "Third floor, two bedrooms, and doors from the living room to a south-facing balcony.",
     "Third floor, two bedrooms. No outdoor space of any kind, but there is a park across the road."),
    ("Is it true that the machine was off when the workshop was locked?",
     "Is it true that the machine was not off when the workshop was locked?",
     "I pulled the plug on the machine, watched its lights die, and then locked the workshop.",
     "I left the machine running, as we always do with long jobs, and locked the workshop."),
    ("Is it correct that Orla took her tablets this morning?", "Is it correct that Orla did not take her tablets this morning?",
     "Orla swallowed both tablets with her tea at breakfast this morning.",
     "It's noon, and this morning's two tablets are still in Orla's pillbox."),
    ("Is it the case that the bridge is open to traffic?", "Is it the case that the bridge is not open to traffic?",
     "Since the ribbon was cut on Monday, cars have been streaming over the bridge.",
     "Drivers have to use the ferry until the bridge reopens in the spring."),
    ("Is it true that the reviewer liked the film?", "Is it true that the reviewer did not like the film?",
     "I laughed, I cried, and I've already booked to see this film a second time.",
     "This film took two hours of my life. I'd have walked out, had I been nearer the aisle."),
    ("Is it correct that the report is finished?", "Is it correct that the report is not finished?",
     "The report is done: 40 pages, proofread and signed off.",
     "The report still lacks its last two chapters."),
    ("Is it the case that the window was broken?", "Is it the case that the window was not broken?",
     "There was window glass all over the carpet, and a football in the middle of it.",
     "The ball bounced off the window and left a smudge, which I wiped away."),
    ("Is it true that adults have to pay to enter the museum?",
     "Is it true that adults do not have to pay to enter the museum?",
     "Museum tickets: adults 8, children 4, under-fives free.",
     "Anyone can walk into the museum without paying a penny, any day of the week."),
    ("Is it correct that the council approved the plan?", "Is it correct that the council did not approve the plan?",
     "Nine councillors voted for the plan and two against, so work begins in May.",
     "The plan fell by two votes, and the council sent the architects home."),
    ("Is it the case that the soup is free of meat?", "Is it the case that the soup is not free of meat?",
     "The soup is lentils, carrots, onion and water, with oil and salt, and that is all.",
     "The soup has chunks of ham in it and simmers all day."),
    ("Is it true that the train stopped at Fennick?", "Is it true that the train did not stop at Fennick?",
     "At Fennick half the passengers got off the train and stood blinking in the sun.",
     "The train went through Fennick at full speed. I waved at the people on the platform."),
    ("Is it correct that the lease has been signed by everyone?", "Is it correct that the lease has not been signed by everyone?",
     "All three signatures are on the lease, and we get the keys on Friday.",
     "The lease is on my desk, waiting for the owner's signature."),
    ("Is it the case that the lamp is suitable for use in the rain?", "Is it the case that the lamp is not suitable for use in the rain?",
     "The lamp is sealed against water and made for gardens in any weather.",
     "Warning: this lamp is for dry indoor rooms only."),
    ("Is it true that the dog obeyed the first command?", "Is it true that the dog did not obey the first command?",
     "I said 'sit' once and the dog sat at once.",
     "I said 'sit' four times. The dog looked at me and wandered off."),
)

# text, question, right description, two wrong descriptions
OPTIONS = (
    ("We ordered twelve chairs. Eleven came, all in good shape.", "What went wrong with the order?",
     "An item is missing.", "An item is broken.", "An item is the wrong model."),
    ("I've nothing against the author, but I was asleep by page thirty every night.", "How did the reader find the book?",
     "Dull", "Frightening", "Offensive"),
    ("We set out at six, turned back at the ridge when the fog came down, and were home by noon.",
     "Why did the walkers turn back?", "They could not see well.", "Someone was hurt.", "They had run out of food."),
    ("The soup was cold, the waiter was charming and the bill was fair.", "Which part of the meal disappointed the guest?",
     "The food", "The service", "The price"),
    ("The watch lay in a drawer for years, and it started at the first turn of the crown.",
     "What state is the watch in?", "It works.", "It is broken.", "It is lost."),
    ("She read the contract twice, put down the pen and said she would sleep on it.",
     "What did she do about the contract?", "She put off the decision.", "She signed it.", "She turned it down."),
    ("The bakery opens at seven. I was there at half past six and stood in the cold.", "What happened to the writer?",
     "The writer came too early.", "The writer came too late.", "The writer went to the wrong bakery."),
    ("The seedlings were fine until the heatwave, when nobody came by with the watering can for nine days.",
     "What most likely harmed the seedlings?", "Too little water", "Frost", "Insects"),
    ("Of the three paths, the coastal one is the longest, the forest one the shortest, and the valley one has the café.",
     "Which path covers the least ground?", "The one through the forest", "The one along the coast", "The one in the valley"),
    ("Grandad has taken the stairs ever since the lift stopped between floors with him in it.",
     "Why does he take the stairs?", "He is afraid of getting stuck.", "He wants the exercise.", "The building has no lift."),
    ("The committee praised our design, and then gave the grant to the other team.", "How did it end for the writer's team?",
     "They did not get the grant.", "They got the grant.", "They withdrew before the decision."),
    ("Rehearsal is in the hall on Thursday as usual, only an hour later because of the school play.",
     "What is different about this rehearsal?", "The time", "The place", "The day of the week"),
    ("The paint is dry to the touch, but the tin says not to hang any pictures until the weekend.",
     "What does the tin advise?", "Wait before hanging pictures.", "Hang the pictures now.", "Add another coat first."),
    ("My flight lands at 14:10, and the last bus leaves the airport at 13:30.", "What follows for the writer?",
     "The writer cannot take the last bus.", "The writer can take the last bus.", "The writer will miss the flight."),
    ("The puppy has eaten one slipper and is eyeing the other.", "What is the owner dealing with?",
     "The dog chews things.", "The dog is ill.", "The dog has run away."),
    ("Thanks for asking me to the party. I'll be out at sea that week, so raise a glass for me.",
     "How does the writer answer the invitation?", "The writer declines.", "The writer accepts.", "The writer asks for another date."),
    ("The recipe for the glaze called for 1200 degrees. The kiln only got to 900, and the glaze came out chalky.",
     "What was wrong with the firing?", "The kiln was too cool.", "The kiln was too hot.", "The kiln was opened too soon."),
    ("Our tallest player is also our youngest. Our captain is the oldest of us all.", "Which statement is right?",
     "The captain is not the tallest player.", "The captain is the tallest player.", "The tallest player is the oldest."),
    ("The museum lets children under twelve in free and charges everyone else. We paid for two adults, and nothing for "
     "the twins.", "How old are the twins?", "Under twelve", "Between twelve and eighteen", "Over eighteen"),
    ("The landlord fixed the boiler in a day. The window he promised to see to in March still won't shut, and it's October.",
     "What is the tenant still waiting for?", "A window repair", "A boiler repair", "A new front door"),
    ("I asked for decaf. My hands have been shaking since eleven and I couldn't nap.", "What does the writer suspect?",
     "The coffee had caffeine in it.", "The coffee had gone cold.", "The coffee had sugar in it."),
)
KEY_SETS = (("a_x", "m_x", "z_x"), ("b_opt", "k_opt", "t_opt"), ("k1", "k2", "k3"))  # each in alphabetical order

PARAPHRASE = (  # text, answer, three wordings of one question
    ("The kettle switches itself off long before the water boils.", True,
     "Is the kettle faulty?", "Does the text describe a kettle that isn't working properly?",
     "Is something wrong with the kettle?"),
    ("We changed trains twice, sat on our cases for an hour and reached the cottage at a quarter to one in the morning.", True,
     "Did the travellers arrive after midnight?", "Was it past twelve at night when they got to the cottage?",
     "Did their journey end later than midnight?"),
    ("The plumber quoted 200, and 200 is what I paid.", False,
     "Did the job cost more than the quote?", "Was the final price higher than the one first stated?",
     "Did the writer end up paying more than the quoted amount?"),
    ("Nobody had fed the parrot, so it had started eating the curtains.", True,
     "Did the parrot damage the curtains?", "Were the curtains harmed by the bird?", "Has the parrot been chewing up the curtains?"),
    ("I handed in my notice on Monday, and my last day at the bank is the 30th.", True,
     "Is the writer leaving the bank?", "Has the writer resigned from the job at the bank?",
     "Will the writer stop working at the bank?"),
    ("They offered me the post in the city. I thanked them and said no.", False,
     "Did the writer accept the job offer?", "Has the writer taken the post that was offered?",
     "Did the writer say yes to the job in the city?"),
    ("The library let me off the fine, because the book had been handed in at another branch all along.", False,
     "Does the borrower have to pay the fine?", "Is the borrower still liable for the fine?", "Must the library fine be paid?"),
    ("Every seat was taken and people stood along the back wall.", True,
     "Was the venue full?", "Were all the seats occupied?", "Did the audience fill the room?"),
    ("Eleven people came, to a hall that holds three hundred.", False,
     "Was the hall close to full?", "Did attendance come near the hall's capacity?", "Were most of the places in the hall taken?"),
    ("The surgeon says the operation did all it was meant to, and she can go home tomorrow.", True,
     "Did the operation succeed?", "Was the surgery a success?", "Did the operation go well?"),
    ("He asked for the recipe twice and took a third helping.", True,
     "Did he enjoy the food?", "Was the dish to his liking?", "Did the meal please him?"),
    ("She pushed the plate away after one bite, pulled a face and asked for toast.", False,
     "Did she like what she was served?", "Was the dish to her taste?", "Did the food on the plate please her?"),
    ("No ferries today: the storm has shut the harbour until tomorrow.", False,
     "Can passengers cross by ferry today?", "Is the ferry running today?", "Is there a ferry service today?"),
    ("Both brothers claim the shed, and they haven't spoken a word to each other since the row at Easter.", True,
     "Are the brothers in a dispute?", "Is there a quarrel between the two brothers?", "Have the brothers fallen out?"),
    ("The manuscript turned up in a biscuit tin, with every page still there.", True,
     "Is the manuscript complete?", "Did the whole manuscript survive?", "Are all the pages of the manuscript present?"),
    ("My passport runs out in March and we fly in June. The renewal form is still blank on my desk.", False,
     "Has the writer renewed the passport?", "Is the passport renewal already done?",
     "Has the writer already sorted out a new passport?"),
    ("The code you texted opened the gate at the first try.", True,
     "Did the code work?", "Was the gate opened with the code?", "Did the code do its job?"),
    ("I typed in the voucher number three times, and each time the till said 'invalid'.", False,
     "Did the voucher work?", "Was the voucher accepted?", "Did the till take the voucher?"),
    ("The vote was tied at six each, so the chair will decide next week.", False,
     "Has a decision been made?", "Is the matter already settled?", "Is the outcome of the matter known yet?"),
    ("The orchard gave us four crates of apples last year and not a single one this year.", False,
     "Did the orchard produce apples this year?", "Was there an apple harvest this year?", "Did the trees bear any apples this year?"),
)

# input, target question, expected answer, how open the text is to a second reading
TARGETS: tuple[tuple[str, dict[str, Any], Any, str], ...] = (
    ("The mug arrived in four pieces.", noul("Did the item arrive damaged?"), True, "low"),
    ("Thanks, everything came yesterday and it all works.", noul("Is the writer reporting a problem?"), False, "low"),
    ("The invoice is attached. Please pay it by Friday.",
     choice("What is the message about?", {"money": "A payment.", "travel": "A trip.", "health": "An illness."}), "money", "low"),
    ("The train leaves at 8:05. I ran onto the platform at 8:04, out of breath.",
     noul("Did the writer reach the platform before the train was due to leave?"), True, "medium"),
    ("I suppose the paint is fine, if you like that shade of green.",
     noul("Is the writer enthusiastic about the colour?"), False, "medium"),
    ("The tap drips about once a minute. I've put a cup under it and forgotten about it.",
     score("How much water is coming out of the tap?", ["None", "Drops", "A steady stream", "Enough to flood the room"]),
     1, "medium"),
    ("He said he would try to make it, and then asked what time the last train home was.",
     noul("Did he promise to come?"), False, "high"),
    ("The soup wasn't bad.", noul("Did the writer find the soup at least acceptable?"), True, "high"),
    ("The flat is tiny and the stairs are steep, but with the window open you can hear the sea.",
     choice("Which side does the writer end on?", {"good": "Something good about the flat.",
                                                   "bad": "Something bad about the flat.",
                                                   "neither": "Neither a good nor a bad side."}), "good", "high"),
    ("I've phoned twice now. I know you're busy, but I'd like an answer this week.",
     score("How hard does the writer push for a reply?",
           ["Does not ask for a reply", "Asks for a reply without saying by when", "Asks for a reply by a stated time",
            "Threatens consequences if no reply comes"]), 2, "high"),
)
SIBLINGS = (
    "Is the text written in English?", "Does the text contain a question?", "Does the text mention a number?",
    "Is a person named in the text?", "Is a town or country named in the text?", "Does the writer apologise?",
    "Does the writer say thank you?", "Is a deadline mentioned?", "Does the text mention money?",
    "Is the text about the weather?", "Is food or drink mentioned?", "Is an animal mentioned?",
    "Does the text describe something in the past?", "Does the text talk about the future?",
    "Is the text longer than three sentences?", "Is the text meant to be funny?", "Does the text quote someone?",
    "Does the text give instructions?", "Is the text written in the first person?", "Is the tone polite?",
    "Is someone's health discussed?", "Are children mentioned?", "Is the text about someone's job?",
    "Is a phone call mentioned?", "Does the text compare two things?", "Does the text contain a web address?",
    "Is a colour mentioned?", "Is a time of day mentioned?", "Is a day of the week mentioned?",
    "Is this a complaint?", "Does the text praise someone?", "Is legal action mentioned?",
    "Does the writer ask for help?", "Is a sport mentioned?", "Is music mentioned?", "Is clothing mentioned?",
    "Is a vehicle mentioned?", "Is a building mentioned?", "Is a piece of furniture mentioned?",
    "Is a plant mentioned?", "Does the text reveal a secret?", "Does the text contain a list?",
    "Does the text use technical terms?", "Is the matter urgent?", "Is the text addressed to a company?",
    "Is the writer sad?", "Is the text formal?", "Does the text mention a holiday?", "Is a computer mentioned?",
)


def negation() -> list[Item]:
    """40 groups: 20 facts, each once true and once false, asked positively and negated."""
    cases = [(pos, neg, text, truth) for pos, neg, yes, no in NEGATION for text, truth in ((yes, True), (no, False))]
    seeded("negation").shuffle(cases)
    items = []
    for n, (pos, neg, text, truth) in enumerate(cases, 1):
        for variant, question, want in (("positive", pos, truth), ("negated", neg, not truth)):
            items.append(Item(f"negation-g{n:02d}-{variant}", "negation", text, {"q": noul(question)}, {"q": want},
                              {"group": f"g{n:02d}", "variant": variant}))
    return items


def option_order() -> list[Item]:
    """21 groups x 3: the right description under the first, middle and last key alphabetically."""
    items = []
    for n, (text, question, right, *wrong) in enumerate(OPTIONS, 1):
        keys = KEY_SETS[n % len(KEY_SETS)]
        for place, variant in enumerate(("first", "middle", "last")):
            described = list(wrong)
            described.insert(place, right)
            items.append(Item(f"option_order-g{n:02d}-{variant}", "option_order", text,
                              {"q": choice(question, dict(zip(keys, described, strict=True)))}, {"q": keys[place]},
                              {"group": f"g{n:02d}", "variant": variant, "right_position": place}))
    return items


def paraphrase() -> list[Item]:
    """20 groups x 3 wordings."""
    return [Item(f"paraphrase-g{n:02d}-{variant}", "paraphrase", text, {"q": noul(question)}, {"q": answer},
                 {"group": f"g{n:02d}", "variant": variant})
            for n, (text, answer, *questions) in enumerate(PARAPHRASE, 1)
            for variant, question in zip("abc", questions, strict=True)]


def batch_shape() -> list[Item]:
    """10 groups: the target question alone, with 9 siblings and with 49 (which include the 9)."""
    items = []
    for n, (text, target, answer, ambiguity) in enumerate(TARGETS, 1):
        for size in (1, 10, 50):
            siblings = {f"s{i:02d}": noul(q) for i, q in enumerate(SIBLINGS[: size - 1], 1)}
            items.append(Item(f"batch_shape-g{n:02d}-{size}", "batch_shape", text, {"target": target, **siblings},
                              {"target": answer},
                              {"group": f"g{n:02d}", "n_questions": size, "ambiguity": ambiguity}))
    return items
