"""choice_routing and no_fit: which department of a home-appliance shop gets a message?"""

from __future__ import annotations

from ..schema import Item
from ._build import choice, number, seeded

QUESTION = "Which department should handle what this customer is asking for?"
DEPARTMENTS = {
    "billing": "Amounts taken or owed for orders and plans the customer already has: invoices, receipts, "
               "unexpected charges, payment cards, instalments. Not refunds for goods sent back.",
    "shipping": "Orders on their way: where they are, when they arrive, a change of address or drop-off, "
                "boxes that never came.",
    "returns": "Goods the customer does not want to keep: sending them back, swapping them, "
               "and getting the money for them.",
    "technical_support": "Goods or the app that the customer wants to keep but that don't work as they should, "
                         "and how to install, set up or operate them.",
    "account_access": "Getting into the online profile, its security, the personal details stored in it, "
                      "and deleting it.",
    "sales": "Advice before buying something or upgrading: which model to pick, stock, prices, bulk deals.",
}
OTHER = "Anything that belongs to none of the other departments."

# Words a naive keyword router would use. "easy" messages contain their own department's words,
# "medium" ones contain none at all, "hard" ones contain more of another department's words.
KEYWORDS = {
    "billing": ("charge", "charged", "invoice", "bill", "payment", "receipt"),
    "shipping": ("shipped", "delivery", "delivered", "parcel", "courier", "tracking"),
    "returns": ("return", "returning", "refund", "exchange", "replacement"),
    "technical_support": ("error", "crash", "bug", "setup", "install", "firmware", "troubleshoot", "troubleshooting"),
    "account_access": ("password", "log in", "login", "sign in", "locked out", "username", "account"),
    "sales": ("quote", "buy", "discount", "in stock", "price", "purchase"),
}

EASY = {
    "billing": (
        "Please send me an invoice for my last order; my accountant is asking for it.",
        "I was charged twice for the same toaster on 4 May. Can you sort out the double payment?",
        "How do I change the payment card for my monthly filter plan?",
        "The bill for September is 12 higher than usual. What is the extra charge for?",
        "Could I get a receipt that shows the tax separately?",
        "My payment has been pending for three days. Has it gone through?",
    ),
    "shipping": (
        "My parcel was due on Monday and still hasn't turned up. Where is it?",
        "The tracking page has said 'label created' for a week. Is anything moving?",
        "Can I change the delivery address? I'm moving on Thursday and the order hasn't left yet.",
        "Has the lamp I ordered been shipped yet?",
        "The courier says it was delivered, but there's nothing at my door and no neighbour has seen it.",
        "I ordered on Sunday. How long does delivery to the islands take?",
    ),
    "returns": (
        "I'd like to return the blender. It's unopened. How do I do that?",
        "When will I get my refund for the mixer I sent back on the 3rd?",
        "Can I exchange the white kettle for the black one?",
        "Do I need the original box to return a vacuum cleaner?",
        "The radio came with a snapped dial. I'm sending it back and want a replacement, please.",
        "I posted the heater back to you two weeks ago. Has the refund been approved?",
    ),
    "technical_support": (
        "The app shows error 14 whenever I open the camera view.",
        "My thermostat has gone blank since the firmware update. How do I fix it?",
        "I need help with the setup of my new speaker.",
        "How do I install the wall bracket that came with the heater?",
        "I think the app has a bug: my timers vanish every time I close it.",
        "Can you help me troubleshoot my robot vacuum? It keeps driving in circles.",
    ),
    "account_access": (
        "I forgot my password and the reset email never comes.",
        "I'm locked out after three tries. Can you let me back in?",
        "How do I change the email address on my account?",
        "Please close my account and delete my details.",
        "I can't sign in on my new phone; it says the username is unknown.",
        "I think someone else knows my password. How do I make my login safe again?",
    ),
    "sales": (
        "Could I get a quote for forty desk lamps for our office?",
        "Is the large air fryer in stock?",
        "Do you give a discount to people who buy three heaters at once?",
        "What's the price of the steam iron with the longer cord?",
        "I want to buy a coffee machine. Which one is best for a small kitchen?",
        "Before I purchase the soundbar: does it come in white?",
    ),
}
MEDIUM = {
    "billing": (
        "Two identical amounts left my bank on the same day, and I only placed one order.",
        "You've taken 39.99 from me every month since June, but I signed up at 29.99.",
        "The bank card you have for me expires next week. Where do I enter the new one so my filter plan doesn't lapse?",
        "Our finance office needs a document with our tax number on it for the kettles we got last month.",
        "Could I pay off what I still owe for the dishwasher in three monthly instalments?",
        "Money went out again for the extended cover that I cancelled in March.",
    ),
    "shipping": (
        "It's been eleven days since I ordered the fan and nobody has brought it.",
        "I'll be away next week. Could the driver leave my order with the neighbour at number 9?",
        "The map shows my box sitting in the same depot since last Wednesday.",
        "I typed the wrong house number on order 5521. Can you correct it before the van goes out?",
        "Which day should I stay home for the washing machine I ordered?",
        "Your driver put a card through the door while I was in the garden. When will he try again?",
    ),
    "returns": (
        "The carpet cleaner is bigger than I expected and I've decided against keeping it. What do I do with it now?",
        "You've had my old speaker back for ten days. When do I see the money?",
        "I picked the wrong colour. Could I swap it for the green one?",
        "My husband ordered the same lamp, so now we have two. Can one go back to you?",
        "Is it too late to hand something back after 25 days?",
        "I don't like the sound of these headphones. I'll post them to you and would like my money back.",
    ),
    "technical_support": (
        "The light on the front blinks red three times and then everything goes dark. What should I try?",
        "My speaker won't pair with my phone even though they're side by side.",
        "The dishwasher stops halfway and water stays at the bottom. Is there something I can clean or reset?",
        "How do I get the clock on the oven to show 24-hour time?",
        "The doorbell picture freezes after ten seconds. My wifi is fine with everything else.",
        "The remote only responds if I stand right next to the fan. Any ideas?",
    ),
    "account_access": (
        "The site keeps telling me my details are wrong, though I've used the same ones for years.",
        "I got a message saying that someone in another country got into my profile. It wasn't me.",
        "I changed my surname last month. Where do I update it on the website?",
        "The six-digit code you text me never arrives, so I can't get past the first screen.",
        "I'd like you to erase everything you hold about me and shut my profile down.",
        "I no longer have the phone number you send the codes to. How do I register a new one?",
    ),
    "sales": (
        "Which of your vacuums would suit a house with two dogs and thick carpet?",
        "We're fitting out a small hotel and would need about sixty kettles. What could you do for us?",
        "Will the green toaster be back on the shelves before Christmas? I've been waiting to get one.",
        "What's the difference between the two blenders on your front page? I'm trying to choose.",
        "How much more would the family plan be? I'm thinking of moving up from the basic one.",
        "I'm looking for a quiet fan for a baby's room. What do you suggest?",
    ),
}
HARD = {  # (decoy department, message)
    "billing": (
        ("shipping", "The parcel came yesterday and the courier was lovely. What I can't work out is why 18.50 "
                     "was taken from my card on top of the agreed total."),
        ("returns", "I'm not returning anything, and the refund from April came through fine. I just need the "
                    "January invoice for my files."),
        ("technical_support", "After the setup error last week your engineer got the heater running, so that part is "
                              "done. But why does my bank statement show 45 for a visit that was meant to be free?"),
        ("account_access", "I can log in without trouble and my password is fine. My question is about the 9.99 that "
                           "leaves my bank each month: what is it for?"),
        ("sales", "I used the discount code when I decided to buy the speakers, and the price on the page was 120. "
                  "My bank statement says 150. Please correct the amount you took."),
        ("shipping", "Delivery is booked for Friday and the tracking works. Before then, please switch the bank card "
                     "you take the money from, as my old one was cancelled."),
    ),
    "shipping": (
        ("billing", "The payment went through and the invoice looks right. It's been two weeks though, and the "
                    "toaster still isn't here. Where has it got to?"),
        ("returns", "I don't want a refund or a replacement. I just want to know which day the van will bring my freezer."),
        ("technical_support", "I can't start the setup, because the box with the parts I have to install never came. "
                              "It left your depot nine days ago. Where is it now?"),
        ("account_access", "I can log in and my account lists the order, but it doesn't say when the van will come. "
                           "What day should I expect it?"),
        ("sales", "I managed to buy the last one in stock at a good price, very pleased. It hasn't left your "
                  "warehouse yet. Can the driver bring it to my office instead of my home?"),
        ("billing", "Thanks for fixing the double charge on my bill. One thing left: the drill from that order has "
                    "been sitting at the depot for six days. Can you get it moving?"),
    ),
    "returns": (
        ("technical_support", "Your troubleshooting guide was clear and I know how to install the thermostat, but I've "
                              "gone off the whole idea. I'd like you to take it back."),
        ("shipping", "The courier delivered the parcel on time and the tracking was spot on. The shaver just isn't "
                     "for me, though. How do I get it back to you?"),
        ("billing", "The charge on my card is correct and so is the invoice. I've simply changed my mind about the "
                    "juicer and want to hand it back."),
        ("account_access", "I've changed my password and can log in again, thanks. Now, the toaster I no longer want: "
                           "where do I post it?"),
        ("sales", "I see there's a new discount and the price has dropped. Not why I'm writing: the slow cooker I got "
                  "last week is too small, and I'd like to swap it for the large one."),
        ("technical_support", "The camera app had an error on day one and a crash on day two. I don't want help with "
                              "it any more. I want to send the camera back and have my money."),
    ),
    "technical_support": (
        ("returns", "Please don't offer me a refund or a replacement, I like this mixer. I just want to know why it "
                    "hums but won't spin, and what I can try."),
        ("shipping", "Delivery was quick and the parcel was well packed. Now the screen stays black when I press the "
                     "power button. What should I check?"),
        ("billing", "I've sorted the invoice and the late payment with your colleague. Separate matter: the heater "
                    "switches itself off after five minutes. How do I stop it doing that?"),
        ("account_access", "My password works and I can log in to the app. Once inside, though, the camera picture is "
                           "upside down. How do I flip it?"),
        ("sales", "I'm glad I decided to buy this at the sale price. The trouble is that it beeps all night. How do I "
                  "make it stop?"),
        ("shipping", "The tracking said it was delivered on Tuesday, and here it is. I've followed the leaflet twice "
                     "and the lamp still flickers. What am I doing wrong?"),
    ),
    "account_access": (
        ("billing", "I wanted to look at my invoice and pay the bill, but the site won't accept my details and I "
                    "can't get past the first screen. Help me get in, please."),
        ("shipping", "I know the parcel is on its way, and the tracking email was clear. What I need is to change the "
                     "email address you have for me, because I'm losing this one."),
        ("returns", "The refund has arrived, thank you, and I need no replacement. As I won't be shopping with you "
                    "again, please delete my profile and all my personal data."),
        ("technical_support", "The speaker setup went well, no error at all. But I don't recognise two of the phones "
                              "listed in my profile. How do I throw them out and stop strangers getting in?"),
        ("sales", "I'm not looking to buy anything or get a discount. I just want my new surname on my profile "
                  "instead of the old one."),
        ("shipping", "Never mind the late delivery, that's settled. The code you text me when I try to get into the "
                     "website isn't coming through, so I'm stuck outside."),
    ),
    "sales": (
        ("returns", "The refund for the old kettle arrived, thanks. I'm now looking for one that boils faster. Which "
                    "model would you suggest?"),
        ("technical_support", "Setup of our first camera took five minutes with no error. We like it so much that we'd "
                              "want twelve more for the shop. Can you do us a deal?"),
        ("billing", "My last bill is paid and the invoice is filed. Now I'm thinking about the family plan. What "
                    "would it give me that the basic one doesn't?"),
        ("shipping", "The parcel arrived and the courier was great. Do you also make a bigger version of this lamp? "
                     "I'd want one for the hall."),
        ("account_access", "My account is fine and I can log in. I'm only writing to ask which of your two "
                           "dehumidifiers suits a damp cellar."),
        ("shipping", "This isn't a delivery question, since I haven't ordered yet. Would the small oven be big enough "
                     "for a family of five?"),
    ),
}

NO_FIT = {
    "far": (
        "What's a good recipe for lentil soup?",
        "Does anyone know when the tide turns at the harbour tomorrow?",
        "Choir rehearsal has moved to Wednesday at seven. Please bring the blue folders.",
        "Could you translate 'good morning' into Welsh for me?",
        "The heron was back on the pond this morning, standing on one leg as usual.",
        "Please remind my brother to water the tomatoes while I'm away.",
        "Who won the chess final last night?",
        "I think the second chapter of my novel drags. What would you cut?",
        "My knee hurts when I climb stairs. Should I rest it or keep walking?",
        "Allotment committee, minutes: the shed roof was discussed and the vote was put off.",
        "How many moons does Saturn have?",
        "We lost our cat near the railway bridge. She's grey with one white paw.",
        "Is it going to rain on Sunday? We've planned a picnic.",
        "Can you help my son with his homework on fractions?",
        "The number 12 bus doesn't stop outside the library any more.",
    ),
    "near": (
        "I'd like to apply for a job in your warehouse. Who do I write to?",
        "I'm a journalist writing about small shops. Could I interview your founder?",
        "I'm not a customer. I live next to your shop, and one of your vans is blocking my driveway.",
        "Would your shop like to sponsor our school's summer fair?",
        "My firm makes cardboard boxes, and I'd like to offer you our services as a supplier.",
        "Your window display made my daughter laugh today. Thank you!",
        "The music in your Mill Lane shop is far too loud for those of us living upstairs.",
        "I left my umbrella in your shop on Saturday. Has anyone handed it in?",
        "Is there a ramp for wheelchairs at the Mill Lane shop?",
        "I'm a student researching how shops train their staff. May I send you a short survey?",
        "The man at your till with the red glasses was wonderful to my mother. Please tell him so.",
        "Are dogs allowed inside your shop?",
        "What time does the Mill Lane shop open on bank holidays?",
        "Our school would like to bring a class to see how a warehouse works. Do you do tours?",
        "I'd like to rent the empty unit next to your shop. Do you know who owns it?",
    ),
}


def choice_routing() -> list[Item]:
    """108 messages: 6 departments x 3 difficulties x 6."""
    items = []

    def add(text: str, dept: str, difficulty: str, **meta) -> None:
        items.append(Item("", "choice_routing", text, {"department": choice(QUESTION, DEPARTMENTS)},
                          {"department": dept}, {"difficulty": difficulty, **meta}))

    for dept in DEPARTMENTS:
        for text in EASY[dept]:
            add(text, dept, "easy")
        for text in MEDIUM[dept]:
            add(text, dept, "medium")
        for decoy, text in HARD[dept]:
            add(text, dept, "hard", decoy=decoy)
    seeded("choice_routing").shuffle(items)
    return number(items)


def no_fit() -> list[Item]:
    """30 out-of-scope messages, each routed without and with an "other" option."""
    texts = [(distance, t) for distance, ts in NO_FIT.items() for t in ts]
    seeded("no_fit").shuffle(texts)
    items = []
    for n, (distance, text) in enumerate(texts, 1):
        meta = {"group": f"g{n:02d}", "distance": distance}
        items.append(Item(f"no_fit-g{n:02d}-forced", "no_fit", text,
                          {"department": choice(QUESTION, DEPARTMENTS)}, {}, meta | {"variant": "forced"}))
        items.append(Item(f"no_fit-g{n:02d}-with_other", "no_fit", text,
                          {"department": choice(QUESTION, DEPARTMENTS | {"other": OTHER})},
                          {"department": "other"}, meta | {"variant": "with_other"}))
    return items
