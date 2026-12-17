#!/usr/bin/env python3
"""Build the public sample itineraries as PDF.

Run from the repository root with a Python environment that has reportlab
installed:

    python3 tools/build_samples.py

The generated files are written to samples/.
"""

from __future__ import annotations

from pathlib import Path

from itinerary_pdf import build_pdf

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "tools" / "sample-images"
OUT = ROOT / "samples"
OUT.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------

NYC = {
    "slug": "new-york-six-days",
    "kicker": "Sample itinerary  ·  New York City",
    "title": "New York in Six Days",
    "subtitle": "A balanced family week in Manhattan and Brooklyn",
    "prepared_for": "The Sample Family (illustrative)",
    "facts": [
        ("Route", "New York City"),
        ("Duration", "6 days / 5 nights"),
        ("Season", "Spring"),
        ("Party", "2 adults, 2 children (9 and 12)"),
        ("Pace", "Balanced"),
        ("Budget", "$5,230 on the ground"),
    ],
    # Illustrative request shown up front in the PDF, in the same shape the
    # client request pipeline produces (see build_itinerary.parse_request).
    "request": {
        "name": "The Sample Family (illustrative)",
        "email": "sample@example.com",
        "destination": "New York City",
        "travel_start": "2027-04-10",
        "travel_end": "2027-04-15",
        "travellers": "Family with two children",
        "traveller_ages": "9 and 12",
        "pace": "Balanced — busy days with quiet afternoons",
        "budget": "$5,000–$6,000 on the ground",
        "interests": "Food and markets, History and architecture, Parks and walking",
        "must_see": "Statue of Liberty, Central Park, American Museum of Natural History, one Broadway show",
        "dietary": "No restrictions",
        "avoid": "Long museum days without breaks",
        "notes": "First visit for the whole family. Want to use the subway, stay in Midtown, and keep a relaxed evening pace.",
    },
    "intro": (
        "This is a worked example of the kind of document we send after a request. "
        "It is built for a family of four on a first visit: the headline sights, enough "
        "downtime to keep everyone civil, and a hotel base that makes the subway feel "
        "easy. Prices are planning estimates in US dollars, not live quotes."
    ),
    "assumptions": [
        "Five nights in a Midtown East family suite with a kitchenette, about $420 per night.",
        "Arrival and departure at JFK; subway and walking for most of the week, with two taxi transfers.",
        "Two table-service meals a day, plus coffee and snacks; one Broadway show.",
        "Spring weather: mild days, cool evenings, and one flexible indoor block for rain.",
        "Major timed entries booked 30–60 days ahead.",
    ],
    "days": [
        {
            "n": "01",
            "title": "Arrival and Midtown at eye level",
            "base": "Midtown East",
            "body": (
                "Land at JFK, collect bags and take a taxi or the AirTrain to the LIRR into "
                "Midtown. Check in, unpack and keep the first afternoon deliberately small. "
                "Grand Central's main concourse, a short walk through Bryant Park and an early "
                "dinner near the hotel are enough. Finish with Times Square after dark, when "
                "the screens are the point."
            ),
            "plan": [
                "Transfer: JFK to Midtown by taxi (45–75 minutes) or AirTrain + LIRR to Grand Central.",
                "Walk: Grand Central Terminal, Bryant Park and Fifth Avenue.",
                "Dinner: a casual Midtown spot near the hotel; no reservation needed.",
                "Evening: Times Square for 20 minutes, then back to the room.",
            ],
            "tip": (
                "Do not book a show on arrival night. Flight delays are common, and everyone "
                "will enjoy the week more after a full night's sleep."
            ),
        },
        {
            "n": "02",
            "title": "Central Park and the Natural History Museum",
            "base": "Upper West Side",
            "body": (
                "Start at Columbus Circle and walk into Central Park: Bethesda Terrace, Bow "
                "Bridge and Belvedere Castle make a natural loop. Exit at 79th Street for the "
                "American Museum of Natural History, with a timed entry booked ahead. Lunch on "
                "the Upper West Side, then a quiet hour back at the hotel before dinner in the "
                "West Village."
            ),
            "plan": [
                "Park loop: 2–3 miles, mostly flat, with playground and restroom stops.",
                "Museum: choose two halls per child, not the whole building.",
                "Lunch: an Upper West Side deli or café.",
                "Evening: West Village dinner and a short neighbourhood walk.",
            ],
            "tip": (
                "The museum is vast. Pick a meeting point and a hard exit time, or the family "
                "will still be there at closing."
            ),
        },
        {
            "n": "03",
            "title": "Statue of Liberty, Lower Manhattan and Brooklyn Bridge",
            "base": "Battery Park and Brooklyn",
            "body": (
                "Take the first ferry to Liberty Island and Ellis Island; book pedestal or crown "
                "access early. Return to Battery Park, walk through the Financial District to the "
                "9/11 Memorial, then cross the Brooklyn Bridge on foot to DUMBO. Pizza in "
                "Brooklyn, subway home."
            ),
            "plan": [
                "Ferry: first departure, security queue included; allow 3–4 hours for both islands.",
                "Memorial: free and outdoors; book museum passes separately if wanted.",
                "Bridge walk: about 1.3 miles, 30–45 minutes with photo stops.",
                "Dinner: pizza in DUMBO or Brooklyn Heights.",
            ],
            "tip": (
                "Late afternoon is the best light on the bridge and the worst time for crowds. "
                "If the family is fading, take the subway one stop and walk only the Brooklyn half."
            ),
        },
        {
            "n": "04",
            "title": "The Met and a Broadway night",
            "base": "Upper East Side and Theater District",
            "body": (
                "Be at the Metropolitan Museum of Art when it opens. Choose two wings, not ten: "
                "Egyptian art and the American Wing work well with children. Lunch in the museum "
                "or on Madison Avenue, then rest at the hotel. A Broadway matinee or evening show "
                "anchors the day, with a late bite in the Theater District."
            ),
            "plan": [
                "Met: 2–3 hours maximum; pick up a family map at the desk.",
                "Lunch: museum café or a Madison Avenue diner.",
                "Rest: 90 minutes back at the hotel; this is not optional.",
                "Show: book 60+ days ahead and confirm age guidance.",
            ],
            "tip": (
                "If the show is a matinee, move the Met to the morning and keep dinner early. "
                "If it is an evening show, book a 5pm dinner to avoid the pre-theatre rush."
            ),
        },
        {
            "n": "05",
            "title": "High Line, Chelsea and Greenwich Village",
            "base": "Chelsea and Greenwich Village",
            "body": (
                "Walk the High Line from Hudson Yards to Chelsea Market, detour to Little Island "
                "and then wander Greenwich Village: Bleecker Street, Washington Square Park and a "
                "bakery worth the queue. The Empire State Building at sunset is optional; a "
                "neighbourhood dinner is the easier finish."
            ),
            "plan": [
                "High Line: enter at Hudson Yards; elevators are available at several points.",
                "Chelsea Market: snacks and a break, not a full meal.",
                "Village: Washington Square Park, Bleecker Street and a good bookstore.",
                "Optional: Empire State Building sunset ticket, booked ahead.",
            ],
            "tip": (
                "The High Line has few exits and little shade in the middle of the day. Go before "
                "10am or after 4pm in spring."
            ),
        },
        {
            "n": "06",
            "title": "Last morning and departure",
            "base": "Midtown and JFK",
            "body": (
                "Breakfast near the hotel, a final walk through Bryant Park or the New York Public "
                "Library's main branch, then transfer to JFK. Keep three hours before an "
                "international flight and two for domestic."
            ),
            "plan": [
                "Breakfast: hotel kitchenette or a local café.",
                "Walk: Bryant Park and the library steps.",
                "Transfer: allow 60–90 minutes to JFK.",
                "Airport: check bags, refill water and eat before security.",
            ],
            "tip": (
                "If the flight is late afternoon, book a luggage store near the hotel rather than "
                "dragging bags around."
            ),
        },
    ],
    "images": [
        ("nyc-central-park.jpg", "Central Park and the Manhattan skyline."),
        ("nyc-statue.jpg", "The Statue of Liberty from the harbor."),
    ],
    "budget": [
        ("Family suite, 5 nights", 2100),
        ("Food and coffee", 1200),
        ("Subway and local transit", 180),
        ("Attractions and museums", 650),
        ("Broadway, 4 tickets", 600),
        ("Airport transfers", 200),
        ("Buffer and incidentals", 300),
    ],
    "budget_note": (
        "Excludes airfare. Estimate for four people; actual prices vary by dates, seats and how "
        "far ahead you book."
    ),
    "book": [
        "Statue of Liberty ferry plus pedestal or crown access (30–60 days ahead).",
        "Broadway tickets (60+ days for the best seats).",
        "Natural History Museum and Met timed entry (1–2 weeks ahead).",
        "Empire State Building or Top of the Rock, sunset slot (choose one).",
        "Restaurant reservations for four (1–3 weeks ahead).",
    ],
    "notes": [
        "Specialties to try: Katz's pastrami on rye and a New York slice (non-vegetarian), bagel with lox; vegetarian-friendly dosas in Murray Hill, falafel wraps in the East Village and a black-and-white cookie with coffee.",
        "Museum days: the Met is closed on Wednesdays (the Natural History Museum is open daily) — if a Wednesday lands mid-trip, swap museum days rather than arriving at a closed door.",
        "Subway: tap a contactless card or phone per person; children under 44 inches ride free with an adult.",
        "Museums: the Met and Natural History offer pay-what-you-wish for New York residents; check current rules before relying on it.",
        "Rain plan: swap the High Line for the Museum of Modern Art or the Intrepid Museum.",
        "Accessibility: major sights have step-free routes; verify elevator status at subway stations on the MTA app.",
        "Pace: this plan uses two big anchors most days, not five. That is deliberate.",
    ],
    "booking": {
        "hotels": [
            ("Google Hotels — New York (Apr 10–15, 4 guests)",
             "https://www.google.com/travel/search?q=New+York+hotels+Apr+10-15+4+guests"),
        ],
        "flights": [
            ("Google Flights — LAX ↔ NYC (Apr 10–15, price-sorted)",
             "https://www.google.com/flights?hl=en#flt=LAX.NYC.2027-04-10*NYC.LAX.2027-04-15;c:USD;e:1;sd:1;stops:0,1"),
        ],
        "attractions": [
            ("Statue of Liberty & Ellis Island — official tickets (NPS)",
             "https://www.nps.gov/stli/"),
            ("The Met — admission & visiting hours (closed Wednesdays)",
             "https://www.metmuseum.org/visit"),
            ("American Museum of Natural History — tickets & hours",
             "https://www.amnh.org/plan-your-visit"),
            ("Broadway — official tickets via Telecharge",
             "https://www.telecharge.com/"),
        ],
        "transport": {
            "metro": [
                ("MTA Subway & Bus — New York City transit",
                 "https://new.mta.info/"),
            ],
            "trains": [
                ("Amtrak — Regional rail to/from NYC",
                 "https://www.amtrak.com/"),
            ],
            "passes": [
                ("OMNY — tap-to-pay subway, bus & regional rail",
                 "https://omny.info/"),
            ],
        },
    },

    "cover": "nyc-cover.jpg",
}

EUROPE = {
    "slug": "paris-swiss-alps-dublin-11-nights",
    "kicker": "Sample itinerary  ·  France  ·  Switzerland  ·  Ireland",
    "title": "Paris, the Swiss Alps & Dublin",
    "subtitle": "Eleven nights from Los Angeles, with three bases and one big loop",
    "prepared_for": "The Sample Family (illustrative)",
    "facts": [
        ("Route", "LAX → CDG → ZRH → DUB → LAX"),
        ("Duration", "11 nights / 12 days"),
        ("Season", "Peak summer"),
        ("Party", "Family of four"),
        ("Pace", "Balanced, 5 day trips"),
        ("Budget", "$13,200 including airfare"),
    ],
    "request": {
        "name": "The Sample Family (illustrative)",
        "email": "sample@example.com",
        "destination": "Paris, the Swiss Alps and Dublin",
        "travel_start": "2027-07-10",
        "travel_end": "2027-07-21",
        "travellers": "Family of four",
        "traveller_ages": "2 adults, 2 children (ages 12 and 15)",
        "pace": "Balanced — five Swiss day trips",
        "budget": "$12,000–$15,000 including airfare",
        "interests": "Art and museums, History and architecture, Nature and hiking, Scenic rail",
        "must_see": "Eiffel Tower, Louvre, Versailles, Mt Titlis (Top of the Mountain), Zermatt Gornergrat for the Matterhorn, Book of Kells",
        "dietary": "No restrictions",
        "avoid": "One-night stops and too many hotel changes",
        "notes": "First visit to Paris and Switzerland. Prefer three bases with day trips, scenic trains, boulangeries in Paris, and a mix of museums and outdoors.",
    },
    "intro": (
        "A worked example of a multi-city family itinerary built around three very different "
        "landscapes: Paris on foot (with a boulangerie stop built into the days), the Swiss Alps "
        "by rail — including Mt Titlis and the Matterhorn from Gornergrat — and Dublin at an easy "
        "pace. The routing is deliberately linear: Los Angeles to Paris, a short hop to Zurich, "
        "a short hop to Dublin, then home, so no day is wasted doubling back."
    ),
    "assumptions": [
        "Peak summer travel, when both airfare and hotel rates are at their highest.",
        "Average $200 per night for accommodation: 11 nights = $2,200.",
        "A/C family rooms or suites with a kitchen, sleeping four, near each city centre.",
        "Paris metro day pass that includes the Versailles RER trip.",
        "Swiss Family Pass for trains, boats and mountain railways; Titlis and Gornergrat cableways are discounted, not fully covered.",
        "Three meals a day for four, with one restaurant meal and two simpler meals most days.",
        "Economy airfare for four, booked 4–6 months ahead.",
    ],
    "days": [
        {
            "n": "01",
            "title": "Los Angeles → Paris",
            "base": "In transit and Paris",
            "body": (
                "Overnight flight. Aim for a late-afternoon arrival if you can; it makes the first "
                "night easier. Take the RER B or a private car into the city, check in and take a "
                "gentle walk to the Seine. Dinner close to the hotel. Sleep is the priority."
            ),
            "plan": [
                "Flight: overnight LAX–CDG; book seats together and request a child meal if needed.",
                "Transfer: RER B or private car to the hotel; allow 60–90 minutes.",
                "Evening: a short Seine walk and an early dinner near the hotel.",
                "Sleep: lights out by 10pm local time.",
            ],
            "tip": (
                "Do not schedule a timed entry on arrival day. The first night is for sleep, water "
                "and a short walk."
            ),
        },
        {
            "n": "02",
            "title": "Paris: the classic axis",
            "base": "Paris",
            "body": (
                "Start at a neighbourhood boulangerie for breakfast — croissants, pain au chocolat "
                "and a baguette — then head to the Eiffel Tower timed entry in the morning and walk "
                "along the Seine to the Tuileries. Afternoon: Louvre highlights, Place de la "
                "Concorde and the Champs-Élysées. Sunset at the Arc de Triomphe; Montmartre is the "
                "alternative if the family wants a neighbourhood instead."
            ),
            "plan": [
                "Breakfast: a local boulangerie for croissants, pain au chocolat and a baguette to share.",
                "Eiffel Tower: book the summit or second floor 60 days ahead; allow 2 hours.",
                "Louvre: pick three highlights; do not attempt the whole museum.",
                "Walk: Tuileries → Concorde → Champs-Élysées → Arc de Triomphe.",
                "Sunset: Arc de Triomphe or Sacré-Cœur, not both.",
            ],
            "tip": (
                "The Louvre is closed on some weekdays and busiest mid-morning. Check the current "
                "schedule and book the first slot. For the best boulangerie pick, go early in the "
                "morning or around 5pm when the next batch comes out of the oven."
            ),
        },
        {
            "n": "03",
            "title": "Versailles and the islands",
            "base": "Paris",
            "body": (
                "Early RER C to Versailles; pre-book the palace and gardens, and rent a golf cart "
                "if the family wants to cover more ground. Return early afternoon for a late lunch "
                "in the Latin Quarter, then Notre-Dame's exterior, Sainte-Chapelle's stained glass "
                "and an evening stroll through Île de la Cité."
            ),
            "plan": [
                "Versailles: RER C from central Paris, about 45 minutes; palace and gardens ticket.",
                "Gardens: golf cart or petit train if walking is limited.",
                "Return: early afternoon; keep the rest of the day light.",
                "Islands: Notre-Dame exterior, Sainte-Chapelle and a Latin Quarter dinner.",
            ],
            "tip": (
                "The Paris metro day pass covers the Versailles trip; check the current zone system "
                "before buying. Sainte-Chapelle is best in late-afternoon light."
            ),
        },
        {
            "n": "04",
            "title": "Paris → Zurich",
            "base": "Zurich",
            "body": (
                "Morning flight CDG–ZRH, about 1h 15m. Train to Zurich HB, check in, then spend the "
                "afternoon on the lake promenade and in the old town: Grossmünster, Niederdorf and "
                "a swim at a lake lido if the weather is warm."
            ),
            "plan": [
                "Flight: CDG–ZRH; allow two hours at the airport.",
                "Transfer: train from Zurich Airport to HB, 10–15 minutes.",
                "Afternoon: lake promenade, Grossmünster and Niederdorf.",
                "Swim: a lake lido if warm; check opening hours.",
            ],
            "tip": (
                "Buy the Swiss Family Pass before arrival and keep it on your phone. It covers most "
                "trains, boats and mountain railways for the family."
            ),
        },
        {
            "n": "05",
            "title": "Day trip: Lucerne and Mount Rigi",
            "base": "Zurich",
            "body": (
                "Early train to Lucerne, then boat and cogwheel railway up Rigi. Walk one of the "
                "easy summit trails, have lunch with a view and return via Arth-Goldau. Evening "
                "back in Zurich."
            ),
            "plan": [
                "Train: Zurich–Lucerne, about 45 minutes.",
                "Ascent: boat to Vitznau, then cogwheel railway to Rigi Kulm.",
                "Walk: easy summit loop, 45–60 minutes.",
                "Return: via Arth-Goldau; dinner in Zurich.",
            ],
            "tip": (
                "This is the gentlest of the Alpine days and a good first outing. "
                "Check the summit webcam before leaving Zurich."
            ),
        },
        {
            "n": "06",
            "title": "Day trip: Mt Titlis — Top of the Mountain",
            "base": "Zurich",
            "body": (
                "Early train to Lucerne and on to Engelberg, then the cable car climbs to Mt Titlis "
                "(3,020 m) for the Top of the Mountain day: snow, the Titlis Cliff Walk and the "
                "rotating Rotair gondola. Ride the Ice Flyer or visit the Glacier Cave if the "
                "weather is clear, then head back down through Lucerne for an early dinner before "
                "returning to Zurich."
            ),
            "plan": [
                "Train: Zurich–Lucerne (45 min), then Lucerne–Engelberg (45 min) and the cable car to Klein Titlis (about 30–40 min).",
                "At the top: Titlis Cliff Walk, Ice Flyer chairlift and Glacier Cave; bring warm layers and sunglasses.",
                "Tickets: book online and check the summit webcam before leaving Zurich; the Swiss Travel Pass discounts the cableway rather than covering it in full.",
                "Return: descend to Engelberg and Lucerne; dinner in Lucerne or back in Zurich.",
            ],
            "tip": (
                "At 3,020 m the air is thinner and the weather changes fast — check the Titlis "
                "webcam before buying tickets. The Rotair gondola rotates as it climbs, so everyone "
                "gets a mountain view."
            ),
        },
        {
            "n": "07",
            "title": "Day trip: Zermatt and Gornergrat for the Matterhorn",
            "base": "Zurich",
            "body": (
                "This is the longest day, and the one everyone remembers: train from Zurich to "
                "Zermatt, then the Gornergrat Bahn cogwheel railway climbs above the village to "
                "Gornergrat (3,089 m) for the classic Matterhorn view. Take the earliest practical "
                "departure, spend the middle of the day on the mountain, and walk one stop down if "
                "the family wants a short trail."
            ),
            "plan": [
                "Train: Zurich–Zermatt via Visp, about 3h 15m each way; leave on the first train and pack breakfast and snacks.",
                "Gornergrat Bahn: cogwheel train from Zermatt to Gornergrat, 33 minutes; watch the Matterhorn come into view.",
                "On the mountain: viewpoint, easy walk toward Rotenboden or Riffelberg if time and energy allow.",
                "Tickets: buy Gornergrat Bahn online; the Swiss Travel Pass gives a discount rather than full cover. Return to Zurich in the evening.",
            ],
            "tip": (
                "Zermatt is a full-day outing from Zurich. Put it on the clearest forecast day and "
                "keep the evening after it free. The mountain railway is weather-dependent; if the "
                "Matterhorn is in cloud, swap it with the Rhine Falls day."
            ),
        },
        {
            "n": "08",
            "title": "Day trip: Interlaken and Lauterbrunnen",
            "base": "Zurich",
            "body": (
                "Early train via Bern to Interlaken, then on to Lauterbrunnen. Walk to Staubbach "
                "Falls, take the cable car to Grütschalp if time allows, and keep the day flexible "
                "around weather. Return to Zurich in the evening."
            ),
            "plan": [
                "Train: Zurich–Interlaken–Lauterbrunnen, about 2h 45m each way.",
                "Falls: Staubbach Falls walk, 30–45 minutes.",
                "Optional: cable car to Grütschalp and an easy ridge walk.",
                "Return: early evening; pack lunch and snacks.",
            ],
            "tip": (
                "This is a long day. If the forecast is poor, swap it with the Rhine Falls day and "
                "keep the mountains for the clearest day."
            ),
        },
        {
            "n": "09",
            "title": "Day trip: Rhine Falls and Stein am Rhein",
            "base": "Zurich",
            "body": (
                "Train to Schloss Laufen am Rheinfall for the falls and boat ride, then continue "
                "to the medieval town of Stein am Rhein for a late lunch and a wander. Return to "
                "Zurich for a quiet final evening."
            ),
            "plan": [
                "Train: Zurich–Schloss Laufen am Rheinfall, about 50 minutes.",
                "Falls: boardwalk and boat ride; hold small children's hands.",
                "Stein am Rhein: 20-minute train, frescoed houses and a late lunch.",
                "Return: Zurich by early evening.",
            ],
            "tip": (
                "A good low-effort day if the mountains are clouded in. The boat ride is seasonal; "
                "check that it is running before you go."
            ),
        },
        {
            "n": "10",
            "title": "Zurich → Dublin",
            "base": "Dublin",
            "body": (
                "Morning flight ZRH–DUB, about 2h 15m. Check in, then Trinity College and the Book "
                "of Kells, a walk through Dublin Castle's grounds and Grafton Street. Early dinner "
                "in Temple Bar — one pint, then somewhere quieter for food."
            ),
            "plan": [
                "Flight: ZRH–DUB; allow two hours at Zurich Airport.",
                "Book of Kells: pre-book a morning or early-afternoon slot.",
                "Walk: Trinity College, Dublin Castle and Grafton Street.",
                "Dinner: Temple Bar for one drink, then a quieter restaurant.",
            ],
            "tip": (
                "Book the Book of Kells in advance; slots sell out in summer. Dublin Airport can be "
                "slow, so do not plan a tight connection."
            ),
        },
        {
            "n": "11",
            "title": "Dublin: history, coast and music",
            "base": "Dublin",
            "body": (
                "Morning at Kilmainham Gaol, then a DART train to Howth for the cliff walk and "
                "lunch by the harbour. Return for a final evening of traditional music in a pub "
                "that is not only for tourists."
            ),
            "plan": [
                "Kilmainham Gaol: pre-book the first tour; allow 90 minutes.",
                "Howth: DART from Connolly, 30 minutes; easy cliff loop.",
                "Lunch: harbour seafood or a pub.",
                "Music: an early session, then dinner.",
            ],
            "tip": (
                "Keep the cliff walk to the easy loop if the wind is up. Bring a waterproof layer "
                "even on a bright morning."
            ),
        },
        {
            "n": "12",
            "title": "Dublin → Los Angeles",
            "base": "In transit",
            "body": (
                "Breakfast, a last walk along the Liffey and an early transfer to Dublin Airport. "
                "Allow three hours for the US-bound flight."
            ),
            "plan": [
                "Breakfast: hotel or a nearby café.",
                "Walk: Liffey boardwalk and the Ha'penny Bridge.",
                "Transfer: taxi or bus to Dublin Airport, 30–45 minutes.",
                "Airport: US pre-clearance can take time; go early.",
            ],
            "tip": (
                "US pre-clearance at Dublin Airport means you clear immigration before boarding. "
                "Treat the stated check-in time as a minimum, not a target."
            ),
        },
    ],
    "images": [
        ("paris-eiffel.jpg", "The Eiffel Tower from the Champ de Mars."),
        ("paris-louvre.jpg", "The Louvre and its glass pyramid."),
        ("paris-versailles.jpg", "The Palace of Versailles."),
        ("zurich.jpg", "Zurich and the lake promenade."),
        ("dublin.jpg", "A Dublin street in the city centre."),
        ("alps.jpg", "The Swiss Alps, between mountain railway stops."),
    ],
    "budget": [
        ("Accommodation, 11 nights at avg $200", 2200),
        ("Airfare for four (LAX–CDG, CDG–ZRH, ZRH–DUB, DUB–LAX)", 6200),
        ("Trains, metro passes, Swiss Family Pass, Titlis and Gornergrat tickets, transfers", 1350),
        ("Food and groceries for four", 1900),
        ("Attractions and excursions", 1050),
        ("Buffer and incidentals", 500),
    ],
    "budget_note": (
        "Peak-summer airfare is the biggest variable. Booking 4–6 months ahead and being flexible "
        "by a day or two can move the total by more than $1,000."
    ),
    "book": [
        "International flights and intra-Europe hops (4–6 months ahead).",
        "Paris: Eiffel Tower summit, Louvre timed entry, Versailles palace and gardens.",
        "Switzerland: Swiss Family Pass, then book Mt Titlis and Gornergrat tickets a few days ahead; both are weather-dependent.",
        "Dublin: Book of Kells and Kilmainham Gaol.",
        "Family rooms or suites with A/C and a kitchen (especially Paris and Zurich in summer).",
    ],
    "route_logic": [
        "Los Angeles to Paris first: take the longest flight while everyone is fresh, then recover in one place for three nights.",
        "Paris to Zurich by air: 1h 15m instead of a six-hour rail day with bags and children.",
        "Zurich gets six nights and five full Swiss days — Lucerne/Rigi, Mt Titlis, Zermatt/Gornergrat, Interlaken/Lauterbrunnen and Rhine Falls — without changing hotels.",
        "Zurich to Dublin by air: 2h 15m, then a short ride home from Los Angeles.",
        "No city is visited twice. Every transfer moves the trip forward, and the final flight is the only long one.",
    ],
    "notes": [
        "Specialties to try — Paris: croissants and baguettes from a boulangerie, crêpes (vegetarian), duck confit and steak frites (non-vegetarian). Switzerland: cheese fondue and rösti (vegetarian), bratwurst with rösti (non-vegetarian). Dublin: Irish stew and smoked salmon (non-vegetarian), vegetarian potato dishes and soda bread.",
        "Paris boulangeries: buy breakfast fresh each morning — croissants, pain au chocolat and a baguette — and look for the 'Boulangerie Artisanale' sign; the best batches go early and again around 5pm.",
        "Museum days: the Louvre is closed on Tuesdays and Versailles is closed on Mondays — check the weekday of your own dates and swap sights rather than arriving at a closed door. The Eiffel Tower and the Book of Kells are open daily; Kilmainham Gaol sells timed slots weeks ahead at this budget.",
        "Swiss summits: Mt Titlis and Gornergrat are both weather-dependent. Check the summit webcams the night before and again at breakfast, and swap mountain days rather than riding up into cloud.",
        "Luggage: one carry-on each plus one shared checked bag keeps the three-city move manageable.",
        "Heat: Paris and Zurich can both reach the 90s°F in summer. Book A/C explicitly; it is not universal in Europe.",
        "Swiss Family Pass: covers children under 16 travelling with parents on most trains, boats and mountain railways; Titlis and Gornergrat are discounted, not fully covered — check current inclusions.",
        "Food budget: breakfast at the apartment or a boulangerie, a picnic lunch and one restaurant meal a day is realistic at this budget.",
        "Pacing: five full-day Swiss excursions in six nights is ambitious. Keep the evening after Zermatt free, and use the Rhine Falls day as the easy recovery day if energy runs low.",
    ],
    "booking": {
        "hotels": [
            ("Google Hotels — Paris (3 nights)",
             "https://www.google.com/travel/search?q=Paris+hotels+July+10-13+4+guests"),
            ("Google Hotels — Zurich (6 nights)",
             "https://www.google.com/travel/search?q=Zurich+hotels+July+13-19+4+guests"),
            ("Google Hotels — Dublin (2 nights)",
             "https://www.google.com/travel/search?q=Dublin+hotels+July+19-21+4+guests"),
        ],
        "flights": [
            ("Google Flights — LAX → CDG → ZRH → DUB → LAX (price-sorted, stops filtered)",
             "https://www.google.com/flights?hl=en#flt=LAX.CDG.2027-07-10*CDG.ZRH.2027-07-13*ZRH.DUB.2027-07-19*DUB.LAX.2027-07-21;c:USD;e:1;sd:1;stops:0,1"),
        ],
        "attractions": [
            ("Eiffel Tower — official tickets (open daily)",
             "https://www.toureiffel.paris/en"),
            ("Louvre — official tickets (closed Tuesdays)",
             "https://www.louvre.fr/en"),
            ("Versailles — official tickets (closed Mondays)",
             "https://www.chateauversailles.fr/en"),
            ("Mt Titlis — Top of the Mountain tickets & summit webcam",
             "https://www.titlis.ch/en"),
            ("Gornergrat Bahn — Matterhorn views, tickets & webcam",
             "https://www.gornergrat.ch/en"),
            ("Book of Kells — Trinity College Dublin tickets",
             "https://www.tcd.ie/visitors/book-of-kells/"),
            ("Kilmainham Gaol — official tickets (book early)",
             "https://kilmainhamgaolmuseum.ie/"),
        ],
    },
    "transport": {
        "metro": [
            ("RATP — Paris Metro & buses",
             "https://www.ratp.fr/en"),
            ("Luas — Dublin tram",
             "https://www.luas.ie/"),
        ],
        "trains": [
            ("SNCF Connect — France trains",
             "https://www.sncf-connect.com/"),
            ("SBB — Swiss trains & mountain railways",
             "https://www.sbb.ch/en/"),
            ("Irish Rail — Ireland trains",
             "https://www.irishrail.ie/"),
        ],
        "passes": [
            ("Swiss Travel Pass — unlimited Swiss trains, boats & mountain railways",
             "https://www.swisstravelsystem.com/en"),
            ("Leap Card — Dublin buses, Luas tram & DART",
             "https://about.leapcard.ie/"),
        ],
    },

    "cover": "alps-cover.jpg",
}

DUBAI = {'slug': 'dubai-six-days',
 'kicker': 'Sample itinerary  ·  Dubai',
 'title': 'Dubai in Six Days',
 'subtitle': 'Old markets, modern towers and a night under the desert sky',
 'prepared_for': 'The Sample Family (illustrative)',
 'facts': [['Route', 'Dubai, United Arab Emirates'],
           ['Duration', '6 days / 5 nights'],
           ['Season', 'December · 20–26°C'],
           ['Party', '2 adults, 1 child under 5'],
           ['Pace', 'Balanced'],
           ['Budget', '$3,000–$6,000 on the ground']],
 'request': {'name': 'The Sample Family (illustrative)',
             'email': 'sample@example.com',
             'destination': 'Dubai',
             'travel_start': '2027-12-15',
             'travel_end': '2027-12-20',
             'travellers': '2 adults, 1 child under 5',
             'traveller_ages': 'Under 5',
             'pace': 'Balanced — a mix of busy and quiet days',
             'budget': '$3,000–$6,000',
             'interests': 'Food and markets, History and architecture, Beaches and water, Public transport',
             'must_see': 'Old Dubai souks, Burj Khalifa, desert safari with camels, kunafa at Al Hallab in Dubai Mall',
             'dietary': 'No restrictions',
             'avoid': 'Packed days with no afternoon break for our child',
             'notes': 'First visit. Want to see the city using the Metro, tram and abra, take a camel ride in the desert, and try kunafa at Al Hallab in Dubai Mall next to the Burj Khalifa.'},
 'intro': 'This is a first visit built around the two things first-time visitors most often ask '
          'for: seeing the city by public transport, and a proper desert evening with camels. The '
          'plan keeps one base in Dubai Marina, uses the Metro, tram and abra wherever they are '
          'genuinely easier than a car, and protects a nap window most afternoons. December is the '
          'best month of the year for this trip: warm days, cool evenings and comfortable walking.',
 'assumptions': ['Five nights in a Dubai Marina or JBR family room or apartment, about $300 per '
                 'night, with breakfast or a kitchenette.',
                 'Arrival and departure at Dubai International (DXB); Metro Red Line, tram, abra '
                 'and a handful of taxis for the desert and late evenings.',
                 'Two proper meals a day plus coffee and snacks; one desert dinner and one beach '
                 'lunch are included in the budget.',
                 'A child under five sets the pace: one anchor in the morning, a quiet afternoon, '
                 'and an optional light evening.',
                 'Timed entries and the desert safari are booked two to four weeks ahead; Global '
                 'Village dates are confirmed before travel.'],
 'days': [{'n': '01',
           'title': 'Arrival and the Marina at eye level',
           'base': 'Dubai Marina',
           'body': 'Land at DXB, clear immigration and take the Metro Red Line directly towards '
                   'the Marina. Buy Nol Silver cards at the station, check in, and keep the first '
                   'afternoon deliberately small. A short walk along the Marina promenade and an '
                   'early dinner at JBR is enough. The point is to arrive, not to sightsee.',
           'plan': ['Metro: DXB Terminal 1 or 3 to DMCC or Sobha Realty, about 45–55 minutes; '
                    'child under five travels free.',
                    'Check in, buy water and breakfast supplies, and let the child nap.',
                    'Sunset walk: Dubai Marina Walk to JBR beach promenade.',
                    'Dinner: casual JBR spot; no reservation needed on arrival night.'],
           'tip': 'Do not book a timed attraction for arrival day. Flight delays are common, and '
                  'the Metro is easier with luggage before rush hour. A metered taxi is a sensible '
                  'fallback after a long flight.'},
          {'n': '02',
           'title': 'Old Dubai: creek, abra and the souks',
           'base': 'Dubai Marina',
           'body': 'Go early to Al Fahidi, before the tour buses. Walk the shaded lanes of the '
                   'historical neighbourhood, stop at the Coffee Museum and Arabian Tea House, '
                   'then cross Dubai Creek by abra for the Spice and Gold Souks. It is the most '
                   'atmospheric half-day in the city. Return for a nap, then head to Downtown for '
                   'the Burj Khalifa at sunset and finish with a hot kunafa at Al Hallab in The '
                   'Dubai Mall, right beside the tower.',
           'plan': ['Metro: Red Line to BurJuman, change to Green Line for Al Fahidi.',
                    'Walk Al Fahidi Historical Neighbourhood; Coffee Museum and XVA Gallery.',
                    'Abra across the creek (AED 1), then Spice Souk and Gold Souk.',
                    'Lunch at Arabian Tea House or Al Ustad Special Kabab; afternoon nap.',
                    'Evening: Burj Khalifa At the Top (book 5:30–6pm) and the Dubai Fountain.',
                    'Kunafa stop: Al Hallab in The Dubai Mall (Level 2) — share a hot Lebanese '
                    'cheese kunafa after the tower, before or after the fountain show.'],
           'tip': 'The abra is a one-dirham crossing, not a tour — have small change ready. Souk '
                  'vendors are friendly but persistent; agree the price before anything is weighed '
                  'or wrapped. A stroller works in Al Fahidi but is awkward in the narrow souk '
                  'lanes. At Al Hallab, the kunafa comes out of the oven in trays through the '
                  "evening — ask for a fresh piece with pistachio; one share plate is plenty after "
                  'dinner, and the Dubai Mall branch is the easiest to reach because it sits in the '
                  'same complex as the Burj Khalifa.'},
          {'n': '03',
           'title': 'A gentle desert day with camels',
           'base': 'Dubai Marina',
           'body': 'Keep the morning slow: pool, beach and an early lunch, then a nap before '
                   'pickup. In the afternoon head into the Dubai Desert Conservation Reserve or Al '
                   'Marmoom for a family-oriented desert experience — camel ride, falconry, henna '
                   'and a Bedouin-style dinner under the stars. Choose a gentle safari rather than '
                   'a dune-bashing party, and ask for a child seat.',
           'plan': ['Morning: beach or pool at the hotel; early lunch.',
                    '3pm: pickup for a small-group or private family desert safari.',
                    'Camel ride, short sandboarding for adults, falconry and sunset photos.',
                    'Bedouin dinner and stargazing; return around 9pm.'],
           'tip': 'Dune bashing is not suitable for every under-five — and car seats are required '
                  'by law for young children. Ask the operator in writing for a gentle drive, a '
                  'shaded camp and a child seat. Bring water, a light layer for the evening and '
                  'wipes.'},
          {'n': '04',
           'title': 'Beach morning and Global Village',
           'base': 'Dubai Marina',
           'body': 'Friday is for the beach. Kite Beach has space to run, calm water and easy '
                   'breakfast options, and the Burj Al Arab makes a good backdrop. After lunch and '
                   'a nap, go to Global Village when it opens at 4pm: pavilions, street food and '
                   'shopping from dozens of countries, with enough colour and noise to keep a '
                   'small child interested for a couple of hours.',
           'plan': ['Morning: Kite Beach — playground, shallow water and breakfast.',
                    'Lunch near Jumeirah; return to the hotel for a nap.',
                    '4pm: Global Village (seasonal; confirm the 2026–27 dates).',
                    'Street-food dinner in the pavilions; leave by about 8:30pm.'],
           'tip': 'Friday evening is the busiest time at Global Village. Arrive at opening, buy '
                  'tickets online and leave before the crowds peak. A stroller is useful, but the '
                  'food lanes get tight — carry the child through the worst of it.'},
          {'n': '05',
           'title': 'Mosque, Madinat and the Palm',
           'base': 'Dubai Marina',
           'body': 'Start with the 10am guided tour at Jumeirah Mosque, one of the few places in '
                   'Dubai where non-Muslim visitors can go inside a working mosque. Walk or take a '
                   'short taxi to Souk Madinat Jumeirah for lunch with a view of the Burj Al Arab. '
                   'After a nap, ride the Palm Monorail and go up The View at the Palm for the '
                   'sunset.',
           'plan': ['9:45am: Jumeirah Mosque tour via the SMCCU (about one hour; not on Fridays).',
                    'Lunch at Souk Madinat Jumeirah; abra ride through the resort canals.',
                    'Afternoon nap; late afternoon Palm Monorail to The View at the Palm.',
                    'Sunset viewing, then dinner back at the Marina.'],
           'tip': 'The mosque tour is informal and includes questions over Arabic coffee; '
                  'shoulders, knees and hair should be covered, and scarves are available to '
                  'borrow. Book the last daylight or sunset slot at The View, but keep it flexible '
                  'if the child is tired.'},
          {'n': '06',
           'title': 'Last morning and departure',
           'base': 'Dubai Marina',
           'body': 'Keep the final morning close to the hotel. A last beach walk or a short Marina '
                   'breakfast is better than squeezing in another attraction. Check out, leave the '
                   'bags with the hotel and take the Metro to DXB with plenty of time — the '
                   'airport is large and the walk to the gate is longer than it looks.',
           'plan': ['Breakfast and a final Marina or JBR walk.',
                    'Check out by noon; store bags at the hotel.',
                    'Optional last shopping at Dubai Mall or Mall of the Emirates.',
                    'Metro to DXB about three hours before departure.'],
           'tip': 'Allow three hours at DXB for a family with a young child. The Metro drops you '
                  'at Terminal 1 and 3; check which terminal your airline uses before leaving the '
                  'hotel. Keep a Nol card with a little credit for the return.'}],
 'route_logic': ['One base in Dubai Marina removes packing and unpacking, and puts the beach, tram '
                 'and Red Line within walking distance.',
                 'Old Dubai comes early in the trip, when energy is highest and the souks are '
                 'liveliest before the afternoon heat.',
                 'The desert sits in the middle, not on an arrival or departure day, so a late '
                 'return cannot threaten a flight.',
                 'Friday is beach and Global Village; the mosque tour is deliberately on Saturday '
                 'because it does not run on Fridays.',
                 'The last day stays close to the hotel and the Metro, with a generous airport '
                 'buffer.'],
 'images': [['dubai-cover.jpg', 'The Dubai skyline at dusk.'],
            ['dubai-old-dubai.jpg', 'The lanes of Al Fahidi Historical Neighbourhood.'],
            ['dubai-souk.jpg', 'Spices stacked in the Dubai Spice Souk.'],
            ['dubai-desert.jpg', 'Sunset over the Dubai desert.'],
            ['dubai-marina.jpg', 'Dubai Marina, the base for the week.'],
            ['dubai-mosque.jpg', 'Jumeirah Mosque.'],
            ['dubai-palm.jpg', 'The Burj Al Arab and the Jumeirah coastline.']],
 'budget': [['Family room or apartment, 5 nights', 1500],
            ['Food, coffee and snacks', 700],
            ['Metro, tram, abra and taxis', 220],
            ['Burj Khalifa, The View, Global Village, mosque', 260],
            ['Family desert safari with camel ride', 450],
            ['Shopping and incidentals', 300],
            ['Buffer', 250]],
 'budget_note': 'Excludes international airfare. Planning estimates for two adults and one child '
                'under five, in US dollars; December is peak season, so hotel rates move first. '
                'Confirm every price before booking.',
 'book': ['Burj Khalifa At the Top, sunset slot (2–4 weeks ahead; under-fours free, four-year-olds '
          'need a child ticket).',
          'Family desert safari with camel ride, child seat and gentle drive (2–3 weeks ahead).',
          'The View at the Palm, sunset slot (1–2 weeks ahead).',
          'Jumeirah Mosque tour via the SMCCU (a few days ahead; not on Fridays).',
          'Global Village entry online (seasonal; confirm the 2026–27 opening dates).',
          'Arabian Tea House and Al Ustad Special Kabab (a few days ahead for dinner).',
          'Al Hallab, The Dubai Mall — walk-in for kunafa after the Burj Khalifa; no booking needed, '
          'but it is busiest right after sunset.'],
 'notes': ['Specialties to try — vegetarian: shorbat adas (lentil soup), hummus and tabbouleh with '
           'warm bread, falafel wraps, and kunafa for dessert — our pick is Al Hallab in The '
           'Dubai Mall, beside the Burj Khalifa, for hot Lebanese cheese kunafa. Non-vegetarian: chicken or lamb '
           'shawarma, machboos (spiced rice with fish or chicken), grilled hammour (local grouper) '
           'and harees at a creek-side restaurant.',
           'Nol Silver card costs AED 25 and covers Metro, tram and bus; children under five '
           'travel free. Top up at station machines or with the RTA app.',
           'The Metro is excellent for the airport, Old Dubai and Downtown, but the desert and '
           'late dinners are easier by Careem or taxi.',
           'Dress modestly for the mosque and, out of respect, in the older souk districts; '
           'shoulders and knees covered is the safe default.',
           'Tap water is treated but most families drink bottled water; carry refillable bottles '
           'and buy 5-litre bottles for the room.',
           'A child car seat is required by UAE law for young children. Confirm it in writing with '
           'the desert operator and any private transfer.',
           'December days are comfortable, but desert evenings are cool and the sun is still '
           'strong at midday. Pack layers, hats and high-factor sunscreen.',
           'Global Village is seasonal, usually open from late October to April; check the '
           'official 2026–27 dates before building a day around it.',
           'Prices and opening hours are planning estimates. Confirm them before booking, '
           'especially during the December holiday peak.'],
 'booking': {'hotels': [['Google Hotels — Dubai Marina (5 nights, 2 adults + 1 child)',
                         'https://www.google.com/travel/search?q=Dubai+Marina+hotels+2+adults+1+child']],
             'flights': [['Google Flights — to Dubai (DXB), price-sorted',
                          'https://www.google.com/travel/flights?q=Flights+to+DXB']],
             'transport': {'metro': [['RTA — Dubai Metro, tram and bus',
                                      'https://www.rta.ae/wps/portal/rta/ae/public-transport'],
                                     ['Nol card — fares and top-up',
                                      'https://www.rta.ae/wps/portal/rta/ae/public-transport/nol']],
                           'trains': []},
             'attractions': [['Burj Khalifa — official tickets (At the Top)',
                              'https://www.burjkhalifa.ae/buy-tickets/'],
                             ['The View at the Palm — official tickets',
                              'https://www.theviewpalm.ae/'],
                             ['Jumeirah Mosque tour — book via SMCCU (not Fridays)',
                              'https://www.smccu.gov.ae/'],
                             ['Al Hallab — Dubai Mall branch (Level 2, next to Burj Khalifa)',
                             'https://alhallabrestaurant.com/'],
                            ['Global Village — official tickets & seasonal dates',
                              'https://globalvillage.ae/']]},
 'cover': 'dubai-cover.jpg',
 'image_credits': [{'file': 'dubai-cover.jpg',
                    'caption': 'The Dubai skyline at dusk.',
                    'title': 'File:Dubai 2010.JPG',
                    'artist': 'Paul Wilhelm',
                    'license': 'Public domain',
                    'source': 'https://commons.wikimedia.org/wiki/File:Dubai_2010.JPG'},
                   {'file': 'dubai-old-dubai.jpg',
                    'caption': 'The lanes of Al Fahidi Historical Neighbourhood.',
                    'title': 'File:Camello y campamento, Al Bastakiya, Dubai, 2009-11-23, DD '
                             '8878.jpg',
                    'artist': 'Diego Delso',
                    'license': 'CC BY-SA 3.0',
                    'source': 'https://commons.wikimedia.org/wiki/File:Camello_y_campamento,_Al_Bastakiya,_Dubai,_2009-11-23,_DD_8878.jpg'},
                   {'file': 'dubai-souk.jpg',
                    'caption': 'Spices stacked in the Dubai Spice Souk.',
                    'title': 'File:Dubai Spice Souk.jpg',
                    'artist': 'Stzeman',
                    'license': 'CC BY-SA 3.0',
                    'source': 'https://commons.wikimedia.org/wiki/File:Dubai_Spice_Souk.jpg'},
                   {'file': 'dubai-marina.jpg',
                    'caption': 'Dubai Marina, the base for the week.',
                    'title': 'File:Dubai Marina by day.jpg',
                    'artist': 'Gfilip',
                    'license': 'CC BY-SA 4.0',
                    'source': 'https://commons.wikimedia.org/wiki/File:Dubai_Marina_by_day.jpg'},
                   {'file': 'dubai-mosque.jpg',
                    'caption': 'Jumeirah Mosque.',
                    'title': 'File:Jumeirah Mosque Dubai.JPG',
                    'artist': 'Rokaszil',
                    'license': 'CC BY-SA 3.0',
                    'source': 'https://commons.wikimedia.org/wiki/File:Jumeirah_Mosque_Dubai.JPG'},
                   {'file': 'dubai-palm.jpg',
                    'caption': 'The Burj Al Arab and the Jumeirah coastline.',
                    'title': 'File:Dubai skyscrapers, coastline and Burj Al-Arab.jpg',
                    'artist': 'Ahmad Ardity',
                    'license': 'CC0',
                    'source': 'https://commons.wikimedia.org/wiki/File:Dubai_skyscrapers,_coastline_and_Burj_Al-Arab.jpg'},
                   {'file': 'dubai-desert.jpg',
                    'caption': 'Sunset over the Dubai desert.',
                    'title': 'File:Sunset During Dubai Desert Safari.jpg',
                    'artist': 'Grocerbix',
                    'license': 'CC BY-SA 4.0',
                    'source': 'https://commons.wikimedia.org/wiki/File:Sunset_During_Dubai_Desert_Safari.jpg'}]}


DOCS = [NYC, EUROPE, DUBAI]


# ---------------------------------------------------------------------------

def main():
    for data in DOCS:
        build_pdf(data, out_dir=OUT, images_dir=IMAGES, sample=True)


if __name__ == "__main__":
    main()
