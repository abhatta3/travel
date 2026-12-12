#!/usr/bin/env python3
"""
Build the trip guide pages and the itineraries listing from structured data.

Run from the site root:
    python3 tools/build_trips.py

Generated files: <slug>.html and itineraries.html.
The hand-written demo guides (Japan, Portugal, Kerala, Bali) are listed as cards
only; their pages are maintained separately.
"""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent.parent
IMG = "https://images.unsplash.com/photo-{id}?auto=format&fit=crop&w={w}&q=80"


def img(photo_id, width=900):
    return IMG.format(id=photo_id, w=width)


def esc(text):
    # Content already uses HTML entities; only escape stray ampersands.
    return text.replace("& ", "&amp; ")


TRIPS = [
    {
        "slug": "paris-switzerland-ireland",
        "tag": "Europe",
        "region": "europe",
        "title": "Paris, Switzerland &amp; Ireland",
        "meta_title": "Paris, Switzerland & Ireland — a 12-day itinerary — Bhattacharya – Custom Travel Itineraries",
        "meta_desc": "A 12-day Europe itinerary: Paris, the Swiss Alps and Ireland's west coast. Trains, ferries and the honest bits, from our family trip.",
        "h1": "Three countries, one long exhale.",
        "kicker": ["France · Switzerland · Ireland", "12 days", "Paris to Galway"],
        "lede": "City mornings in Paris, mountain air in Lauterbrunnen, then the green edge of Ireland. A three-country trip that still leaves room to sit down.",
        "img": "1530122037265-a5f1f91d3b99",
        "alt": "The village of Lauterbrunnen in a green valley beneath snow-dusted Swiss cliffs",
        "stats": [("Duration", "12 days, 11 nights"), ("Best time", "May–September"), ("Budget", "from ₹2.6L / $3,000 pp"), ("Pace", "Balanced")],
        "intro": [
            "This is the trip for people who want a city, a mountain and a coast in one go &mdash; without spending half of it in an airport. Paris gives you the museums and the long lunches. Switzerland gives you the version of silence you can only get at altitude. Ireland gives you weather, music and the best pub conversation of the trip.",
            "We did it as a family, which shaped the pace: one big thing a day, a proper sit-down lunch, and no pretending that everyone wants a fourth museum.",
        ],
        "why": "Paris first, because it is easier to arrive into than the Alps. Three nights in Switzerland, based in one valley rather than hotel-hopping. Then a short flight to Dublin and a slow run west to Galway and the Cliffs of Moher. Flying open-jaw into Paris and out of Dublin saves a wasted return day.",
        "route": [("Paris", "3 nights · museums, markets, river"), ("Lauterbrunnen", "3 nights · valleys &amp; mountain railways"), ("Dublin", "2 nights · city, music, pubs"), ("Galway", "2 nights · coast &amp; cliffs"), ("Dublin", "1 night · easy exit")],
        "days": [
            ("Paris, on arrival", "Drop bags in the Marais, walk until you find a bakery, then take the Seine at sunset. Keep the first evening small: a bistro, a bottle, an early night. Jet lag is not a sightseeing companion.", "Arrival · easy"),
            ("The Louvre and the Left Bank", "Book the Louvre for opening time and give it three hours, not six. Cross to Sainte-Chapelle for the glass, then wander the Latin Quarter. Eiffel Tower tickets go on sale about 60 days ahead &mdash; set a reminder.", "Museums · 10k steps"),
            ("Montmartre, slowly", "Morning at a market, afternoon up the hill to Montmartre, and a long dinner in the 11th. Skip the portrait artists; sit on the steps of Sacré-Cœur with everyone else and watch the city go gold.", "Neighbourhoods · food"),
            ("Paris to the Alps", "TGV to Basel, then a regional train into Interlaken and the valley. Check in, walk to the river, and eat something cheesy. The mountain reveals itself tomorrow.", "Train · 5–6 hours"),
            ("Lauterbrunnen valley", "Waterfalls, a valley floor path, and the Trümmelbach glacier falls inside the mountain. Take the cable car up to Wengen for lunch, then walk back down if knees allow. This is the day you will remember.", "Valley · cable car"),
            ("A mountain, weather permitting", "Jungfraujoch is spectacular and expensive; Schilthorn is cheaper and has the better view of the peaks. If cloud is low, take the boat on Lake Brienz instead and save the money. Check the webcams before buying.", "Choose by weather"),
            ("Fly to Dublin", "Train to Zurich airport, short flight, and a bus into Dublin. Check in, walk the Ha'penny Bridge, and find a pub with music that isn't a tribute act. Sleep.", "Travel · easy evening"),
            ("Dublin, properly", "Trinity College and the Book of Kells early, then Kilmainham Gaol (book ahead) or the National Museum. Afternoon in St Stephen's Green; evening in a proper snug with a pint and no television.", "History · city"),
            ("West to Galway", "Train or bus across the country &mdash; sit on the left for the greenest views. Galway's Latin Quarter, the Spanish Arch, and a seafood dinner. Book a table; the good places fill.", "Train · 2.5 hours"),
            ("The Cliffs of Moher", "A day tour or a rental car. Go early: the cliffs are best before the coaches. Walk the path towards Doolin if the wind behaves, then warm up with soup in a pub. Bring a waterproof layer, always.", "Coast · weather-dependent"),
            ("Back to Dublin", "Slow morning in Galway, then the bus back. Last-night dinner somewhere simple, a final walk along the Liffey, and pack the wool you swore you wouldn't buy.", "Return · last night"),
            ("Home", "Dublin airport. If your flight is late, the city bus is easy and the airport is small. Buy the soda bread at the last possible moment.", "Departure"),
        ],
        "stays": [
            ("Paris &mdash; the Marais or the 11th", "Central, walkable and full of bakeries. A small hotel is fine; you will not be in the room."),
            ("Lauterbrunnen &mdash; one valley base", "A guesthouse with a balcony facing the falls. Stay three nights in one place rather than moving between villages."),
            ("Dublin &mdash; south of the river", "Near Grafton Street or Portobello. Walkable to everything, and a short taxi to the airport bus."),
            ("Galway &mdash; Latin Quarter", "A small hotel or guesthouse within walking distance of the pubs. Parking is a nuisance; take the bus."),
        ],
        "budget": [("11 nights of stays", "₹95,000 – ₹1,25,000"), ("Trains &amp; one flight", "₹45,000 – ₹65,000"), ("Food &amp; coffee", "₹35,000 – ₹50,000"), ("Museums, cable cars, tours", "₹25,000 – ₹40,000"), ("Buffer", "₹15,000"), ("Total (excl. long-haul flights)", "₹2.15L – ₹2.95L")],
        "budget_note": "Per person, two sharing, mid-range. Switzerland is the expensive third; Ireland and Paris can be done more cheaply. Flights from the US or India are extra.",
        "tips": [
            "Book the Louvre, Eiffel Tower and Kilmainham Gaol ahead. Everything else can wait.",
            "Swiss Travel Pass only pays off if you are doing several big journeys; do the maths on your actual route.",
            "Mountain weather changes fast. Build one flexible day into Switzerland and check webcams each morning.",
            "Ireland runs on layers, not umbrellas. A good rain jacket beats a cheap umbrella in the wind.",
            "Use contactless cards on London-style transport in Paris and Dublin; get a Leap card in Ireland for buses.",
            "Three currencies: euro in France and Ireland, Swiss francs in Switzerland. Cards work almost everywhere, but carry a little cash.",
        ],
        "rainy": "Paris: Musée d'Orsay or a cinema. Switzerland: a spa or the Trümmelbach falls (wet anyway). Ireland: a pub lunch and a book &mdash; the rain rarely lasts all day.",
        "ideal": "Families, couples, first-time Europe",
        "skip": "You want a beach-first holiday",
        "from": "Our family trip, done by train where possible. Prices checked late 2025.",
        "cta": "Plan my Europe trip",
    },
    {
        "slug": "london",
        "tag": "England",
        "region": "europe",
        "title": "London",
        "meta_title": "London in 6 days — a slow city itinerary — Bhattacharya – Custom Travel Itineraries",
        "meta_desc": "A 6-day London itinerary that skips the checklist: Westminster, the Tower, museums, markets and one good Sunday roast. Written from our own trip.",
        "h1": "London, without the checklist.",
        "kicker": ["England", "6 days", "London"],
        "lede": "A city best done in neighbourhoods, not monuments. Six days of markets, museums, long walks and one very good Sunday roast.",
        "img": "1513635269975-59663e0ac1ad",
        "alt": "Aerial view of Tower Bridge and the River Thames winding through London at dusk",
        "stats": [("Duration", "6 days, 5 nights"), ("Best time", "May–September, December"), ("Budget", "from ₹1.2L / $1,400 pp"), ("Pace", "Balanced")],
        "intro": [
            "London punishes the tick-list. You can see Big Ben, the Tower and the British Museum in a day, and remember none of them. This plan gives each day a small area, a proper lunch and a reason to sit down.",
            "It is also a good city for families: most big museums are free, the Tube is easy, and there is always a park within ten minutes.",
        ],
        "why": "We keep the first three nights central and walkable, then use the last two for markets and a slower London. One day trip &mdash; Greenwich or Windsor &mdash; breaks up the city without a mad dash.",
        "route": [("Westminster", "Day 1 · big sights, small doses"), ("The City", "Day 2 · Tower &amp; river"), ("Bloomsbury", "Day 3 · museums &amp; Soho"), ("Notting Hill &amp; Camden", "Day 4 · markets, canals"), ("Greenwich", "Day 5 · boats &amp; park"), ("Home", "Day 6 · departure")],
        "days": [
            ("Land, then the South Bank", "Check in, walk the South Bank from Waterloo, and let the city introduce itself. Tate Modern if you have energy, Borough Market for a late lunch. Early dinner, early night.", "Arrival · walk"),
            ("Westminster, in small doses", "Big Ben, Westminster Abbey and St James's Park. Book the Churchill War Rooms for late morning; they are better than the queue suggests. Afternoon tea is optional; a pub lunch is cheaper and just as London.", "Icons · 10k steps"),
            ("Tower, bridge and a view", "Tower of London at opening &mdash; go straight to the Crown Jewels. Walk Tower Bridge, then cross to the Sky Garden for a free view (book ahead). Evening in Shoreditch or Clerkenwell.", "History · city views"),
            ("Museums and Soho", "British Museum for two hours, not five. Lunch in Covent Garden, then the National Gallery or a wander through Soho. Catch a West End show with same-day tickets if the mood takes you.", "Museums · theatre"),
            ("Markets and canals", "Portobello Road on Saturday, or Columbia Road flower market on Sunday. Camden for the chaos, then Regent's Canal to King's Cross. Dinner in Islington.", "Markets · canal walk"),
            ("Greenwich, then home", "Boat to Greenwich, the Cutty Sark and the park, and a slow lunch. Back for your flight or one last night. If it is Sunday, find a roast &mdash; book it.", "Day trip · departure"),
        ],
        "stays": [
            ("Bloomsbury", "Quiet, central and walkable to the British Museum and the West End. Good for first-timers."),
            ("Clerkenwell", "Better restaurants, fewer tourists, still close to the City. Our pick for a couple."),
            ("South Bank", "Big views and easy riverside walks; slightly noisier at night."),
        ],
        "budget": [("5 nights of stays", "₹55,000 – ₹75,000"), ("Tube &amp; transport", "₹6,000 – ₹9,000"), ("Food &amp; coffee", "₹22,000 – ₹32,000"), ("Sights &amp; one show", "₹15,000 – ₹25,000"), ("Buffer", "₹8,000"), ("Total (excl. flights)", "₹1.06L – ₹1.49L")],
        "budget_note": "Per person, two sharing. London is expensive mostly in accommodation; museums are free and street food is good value.",
        "tips": [
            "Use contactless on the Tube; the daily cap does the maths for you.",
            "Book the Tower, Sky Garden and any theatre ahead. Same-day theatre tickets can be cheap but not reliable in peak season.",
            "Most museums are free; special exhibitions are not. Pick one paid exhibition, not three.",
            "Sunday is quieter for walking but many small shops close early. Plan around it.",
            "Stand on the right on escalators, look right when crossing, and never stop in the middle of a pavement.",
            "The Elizabeth line is often faster than the Heathrow Express and much cheaper.",
        ],
        "rainy": "The British Museum, National Gallery, Tate Modern, a theatre matinee, or a long pub lunch. London is built for rain.",
        "ideal": "First-timers, families, theatre lovers",
        "skip": "You want countryside and quiet",
        "from": "Our own London trip, including the day we abandoned the checklist for a park bench. Prices checked late 2025.",
        "cta": "Plan my London trip",
    },
    {
        "slug": "vancouver",
        "tag": "Canada",
        "region": "north-america",
        "title": "Vancouver",
        "meta_title": "Vancouver in 7 days — city, coast and mountains — Bhattacharya – Custom Travel Itineraries",
        "meta_desc": "A 7-day Vancouver itinerary: Stanley Park, Granville Island, Capilano, Whistler and Victoria. Written from our own trip, with budgets and tips.",
        "h1": "Vancouver, where the city ends in forest.",
        "kicker": ["Canada", "7 days", "Vancouver &amp; beyond"],
        "lede": "A harbour city with mountains at the end of the street. Seven days of seawall walks, market lunches, temperate rainforest and one day in Whistler.",
        "img": "1559511260-66a654ae982a",
        "alt": "The Vancouver skyline and marina reflected in still water under a blue sky",
        "stats": [("Duration", "7 days, 6 nights"), ("Best time", "June–September"), ("Budget", "from ₹1.5L / $1,750 pp"), ("Pace", "Balanced")],
        "intro": [
            "Vancouver is one of the easiest big cities to love: you can walk from a glass tower to a rainforest in twenty minutes, and the seafood is genuinely good. The trick is to spend time on the water and in the mountains, not just downtown.",
            "We based ourselves in the West End, used transit for the city and rented a car for the Sea-to-Sky. That mix kept costs sane and the days varied.",
        ],
        "why": "Two city days, one day in the Capilano/Lynn canyon area, one long day up the Sea-to-Sky to Whistler, one day on Vancouver Island, and a slow final day. It is a holiday, not a hike-a-thon.",
        "route": [("Downtown &amp; Stanley Park", "2 nights · seawall, markets"), ("North Vancouver", "Day trip · canyons &amp; gondola"), ("Whistler", "Day trip · Sea-to-Sky"), ("Victoria", "Day trip · ferry &amp; harbour"), ("Kitsilano", "Last night · beach &amp; food")],
        "days": [
            ("Arrive and walk the seawall", "Check in near Coal Harbour or the West End, then walk the Stanley Park seawall until you are hungry. Dinner on Denman Street &mdash; sushi, ramen, something casual.", "Arrival · seawall"),
            ("Granville Island and Kits", "Take the tiny False Creek ferry to Granville Island for the market and lunch. Afternoon in Kitsilano: beach, bookshop, coffee. Sunset at Spanish Banks if the sky is clear.", "Ferry · market"),
            ("Canyons, not queues", "Lynn Canyon for the free suspension bridge and river pools, then Capilano if you want the bigger, paid version. Afternoon at Grouse Mountain for the view, or skip it if the cloud is low.", "Rainforest · North Van"),
            ("The Sea-to-Sky", "Rent a car or take a tour to Whistler, stopping at Shannon Falls and Squamish. Walk the village, ride the Peak 2 Peak if it is clear, and drive back before dark. Long day; pack snacks.", "Road trip · full day"),
            ("Vancouver Island", "Ferry to Swartz Bay and bus or drive into Victoria. The harbour, the Empress, a walk through Beacon Hill Park, and fish and chips. Back on the evening ferry.", "Ferry · full day"),
            ("A slow city day", "Gastown's steam clock, Chinatown, the Queen Elizabeth Park quarry garden, and Mount Pleasant's breweries. Or hire bikes and ride the seawall again. No agenda.", "City · choose your pace"),
            ("Home, via Richmond", "If your flight is later, dim sum in Richmond is the correct last meal. Otherwise, coffee and the SkyTrain to the airport.", "Departure · dim sum"),
        ],
        "stays": [
            ("West End", "Walk to Stanley Park and the water; lots of small restaurants. Our pick."),
            ("Yaletown", "Polished, central and close to the SkyTrain; good for a short stay."),
            ("Kitsilano", "Beach-town feel, good coffee, 15 minutes from downtown by bus."),
        ],
        "budget": [("6 nights of stays", "₹60,000 – ₹85,000"), ("Transit &amp; ferries", "₹10,000 – ₹15,000"), ("Car rental &amp; fuel (2 days)", "₹14,000 – ₹20,000"), ("Food &amp; coffee", "₹25,000 – ₹35,000"), ("Activities", "₹15,000 – ₹25,000"), ("Total (excl. flights)", "₹1.24L – ₹1.80L")],
        "budget_note": "Per person, two sharing. Whistler activities and Capilano tickets add up; choose one big-ticket experience rather than all of them.",
        "tips": [
            "Get a Compass Card for transit; it works on buses, SkyTrain and SeaBus.",
            "You do not need a car for the city. Rent one only for the Sea-to-Sky or Vancouver Island.",
            "Book Capilano and the Peak 2 Peak ahead in summer; walk-ups can wait hours.",
            "The weather changes fast. A light rain shell lives in the day bag, even in July.",
            "Tipping is expected at restaurants: 15–20% on the pre-tax total.",
            "Check ferry sailing times before planning Victoria; the return trip can eat your evening.",
        ],
        "rainy": "The Vancouver Aquarium, the Museum of Anthropology, Granville Island market, or a long dim sum lunch in Richmond.",
        "ideal": "Families, outdoor lovers, first-time Canada",
        "skip": "You want warm beaches and nightlife",
        "from": "Our own Vancouver and Sea-to-Sky trip. Prices checked late 2025.",
        "cta": "Plan my Vancouver trip",
    },
    {
        "slug": "cabo-cruise",
        "tag": "Mexico",
        "region": "cruise",
        "title": "Cabo &amp; the Mexican Riviera cruise",
        "meta_title": "Cabo & Mexican Riviera cruise — a 7-night guide — Bhattacharya – Custom Travel Itineraries",
        "meta_desc": "A 7-night Mexican Riviera cruise from California: Cabo San Lucas, Mazatlán and Puerto Vallarta, with port tips, budgets and what to skip on board.",
        "h1": "Cabo, from the water.",
        "kicker": ["Mexico · Cruise", "8 days", "Round-trip from California"],
        "lede": "A week at sea with three Mexican ports and no packing in between. The easiest family holiday we know &mdash; if you choose the right cabin and the right excursions.",
        "img": "1702593496618-68fa8af7b5e1",
        "alt": "Sailing boats and the arch rocks of Cabo San Lucas at golden hour",
        "stats": [("Duration", "8 days, 7 nights"), ("Best time", "November–April"), ("Budget", "from ₹1.1L / $1,300 pp"), ("Pace", "Easy")],
        "intro": [
            "A cruise is a strange, wonderful way to travel: you unpack once, wake up somewhere new, and your children are entertained without a screen. The trade-off is crowds, upselling and a schedule you do not control.",
            "This is the classic seven-night Mexican Riviera loop from Long Beach: two sea days, Cabo San Lucas, Mazatlán and Puerto Vallarta. It suits families and multi-generation groups especially well.",
        ],
        "why": "Cabo is a tender port, so book an early excursion or stay close to the marina. Mazatlán is best on foot in the old town. Puerto Vallarta rewards a taxi to the south beaches or a food walk. Sea days are for the spa, the promenade and doing nothing.",
        "route": [("Long Beach", "Embark · sail away"), ("At sea", "Rest · sea day"), ("Cabo San Lucas", "Tender · arch &amp; beach"), ("Mazatlán", "Old town · food"), ("Puerto Vallarta", "Beach · Malecón"), ("At sea", "Two quiet days"), ("Long Beach", "Disembark")],
        "days": [
            ("Board in Long Beach", "Arrive early enough to avoid the rush, drop bags and explore the ship before the safety drill. Sail away from the bow if you can. Dinner in the main dining room beats the buffet on night one.", "Embarkation"),
            ("A sea day, properly", "Breakfast late, walk the promenade, and book any spa or speciality dinner for the quieter days. The pool is busiest from 11 to 3; go at 9 or 4. Sunset on deck with a book.", "At sea"),
            ("Cabo San Lucas", "Tender ashore early. Walk the marina, take a small boat to the arch, and spend the afternoon at Medano Beach. Whale watching is excellent December–April. Be back at the tender with an hour to spare.", "Tender port · 1 day"),
            ("Mazatlán", "Skip the tourist strip and walk the old town: the cathedral, Plaza Machado, and a shrimp lunch. The blue church and the market are worth the detour. It is flatter and easier than it looks.", "Port · old town"),
            ("Puerto Vallarta", "Taxi to Playa Las Animas or Boca de Tomatlán for a quieter beach, or stay in town for the Malecón sculpture walk and a food tour. Watch the clock; this is the longest port day.", "Port · beach or food"),
            ("Two days at sea", "Use one for a spa treatment or a cooking class, one for absolutely nothing. Packing day comes faster than you think. Try the quiet aft bar at sunset.", "At sea · slow"),
            ("Long Beach", "Disembark after breakfast. If you are driving home, wait for the second baggage call and avoid the stampede. If flying, book a later flight &mdash; delays happen.", "Disembarkation"),
        ],
        "stays": [
            ("Interior cabin", "The value pick. Dark, quiet and you will sleep better than you expect."),
            ("Balcony cabin", "Worth it for sea days and the Cabo sail-in. Choose mid-ship if you are prone to motion sickness."),
            ("Family suite", "Only if you need the space and the perks; otherwise two connecting cabins are often cheaper."),
        ],
        "budget": [("7-night cruise fare (interior)", "₹55,000 – ₹75,000"), ("Flights to California", "₹25,000 – ₹45,000"), ("Port excursions", "₹10,000 – ₹18,000"), ("Onboard extras", "₹8,000 – ₹15,000"), ("Gratuities &amp; buffer", "₹8,000 – ₹12,000"), ("Total", "₹1.06L – ₹1.65L")],
        "budget_note": "Per person, two sharing. Cruise fares swing wildly by date and cabin; book early or late, not in the middle. Drinks and Wi-Fi are extra unless bundled.",
        "tips": [
            "Check the gratuity policy before booking; it is often added per person per day.",
            "You do not need a drinks package unless you drink consistently. Do the maths on your actual habits.",
            "Book independent excursions only if the operator guarantees return to the ship; otherwise use the ship's tours for long days.",
            "Bring a refillable bottle and seasickness tablets; the ship's shop is expensive.",
            "A passport is strongly recommended even on closed-loop cruises, in case of a medical diversion.",
            "Cabo is a tender port: allow 30–45 minutes to get ashore and do not cut it fine on return.",
        ],
        "rainy": "At sea, the ship is the plan: spa, gym, cooking demonstration, a long lunch. In port, choose a museum or a covered market rather than a beach.",
        "ideal": "Families, grandparents, first-time cruisers",
        "skip": "You hate crowds or rigid schedules",
        "from": "Our family cruise on the Mexican Riviera. Prices checked late 2025.",
        "cta": "Plan my cruise",
    },
    {
        "slug": "italy-florence-pisa-venice",
        "tag": "Italy",
        "region": "europe",
        "title": "Italy: Florence, Pisa &amp; Venice",
        "meta_title": "Florence, Pisa & Venice — an 8-day Italy itinerary — Bhattacharya – Custom Travel Itineraries",
        "meta_desc": "An 8-day Italy itinerary by train: Venice, Florence and a day in Pisa. Art, markets, cicchetti and the honest bits, from our own trip.",
        "h1": "Italy, by train and appetite.",
        "kicker": ["Italy", "8 days", "Venice to Florence"],
        "lede": "Venice at dawn, Florence at lunch, Pisa before the crowds. Three cities, one train line, and an unreasonable amount of pasta.",
        "img": "1523906834658-6e24ef2386f9",
        "alt": "A gondola passing beneath the Rialto Bridge on the Grand Canal in Venice",
        "stats": [("Duration", "8 days, 7 nights"), ("Best time", "April–May, September–October"), ("Budget", "from ₹1.65L / $1,900 pp"), ("Pace", "Balanced")],
        "intro": [
            "Italy is easy to overdo. This route keeps it to two bases and one day trip, so you spend your time looking at things rather than checking out of hotels. Venice first, before the day-trippers; Florence second, with Pisa as a morning out.",
            "We travelled by train the whole way. It is cheaper than a car, faster than you think, and the espresso at the station is better than it has any right to be.",
        ],
        "why": "Venice rewards an overnight stay more than any city in Italy &mdash; at 8am it belongs to residents and you. Florence is the natural next stop, and Pisa is an easy 50-minute train ride for a half-day. No need for a car.",
        "route": [("Venice", "3 nights · canals &amp; islands"), ("Florence", "4 nights · art &amp; Oltrarno"), ("Pisa", "Day trip · tower &amp; river"), ("Florence", "Last night · market &amp; sunset")],
        "days": [
            ("Venice, on the water", "Arrive by train or bus, buy a vaporetto pass, and take the slow boat down the Grand Canal. Check in, get lost in Cannaregio, and eat cicchetti standing up. San Marco after dark, when the day-trippers have gone.", "Arrival · vaporetto"),
            ("San Marco and the Doge", "Book the Doge's Palace and St Mark's Basilica for opening. Climb the campanile if it is clear. Afternoon in Dorsoduro: the Accademia, a quiet square, a spritz. Avoid the cafés on the square unless you enjoy paying for the orchestra.", "Art · history"),
            ("Murano, Burano, and quiet canals", "Morning boat to Murano for glass, then Burano for colour and lunch. Back via Cannaregio for the Jewish Ghetto and a slow dinner. This is the Venice people mean when they say it is magical.", "Islands · slow"),
            ("Train to Florence", "A late morning train, then check in near Santa Croce or the Oltrarno. First look at the Duomo, a walk through the San Lorenzo market, and dinner in Santo Spirito. Book the Uffizi and Accademia now if you haven't.", "Train · 2h 15m"),
            ("Florence, the big rooms", "Uffizi at opening, then the Accademia for David (timed entry). Lunch in the market, a long afternoon in the Boboli Gardens, and a sunset at Piazzale Michelangelo with everyone else. It earns the crowd.", "Art · gardens"),
            ("Pisa, before the queues", "Early train, then the Field of Miracles: the tower, the duomo and the baptistery. Climb the tower if you booked ahead. Lunch by the river, and optionally stop in Lucca on the way back for a wall walk.", "Day trip · 50m each way"),
            ("Florence, slowly", "The Oltrarno workshops, Santo Spirito market, a leather school or a cooking class. Afternoon at Santa Croce, then a final dinner with a proper bottle of Chianti. Pack.", "Craft · food"),
            ("Home", "Breakfast, one last espresso, and the tram to the airport. If your flight is late, the Mercato Centrale is a good place to wait and eat.", "Departure"),
        ],
        "stays": [
            ("Venice &mdash; Cannaregio or Dorsoduro", "Away from the San Marco crush, near real bakeries and bars. A water-bus stop nearby matters with luggage."),
            ("Florence &mdash; Santa Croce or Oltrarno", "Walkable to everything, with better dinners than the tourist core. Avoid the streets immediately around the Duomo."),
        ],
        "budget": [("7 nights of stays", "₹65,000 – ₹90,000"), ("Trains", "₹12,000 – ₹18,000"), ("Food &amp; wine", "₹30,000 – ₹45,000"), ("Museums &amp; tower", "₹15,000 – ₹22,000"), ("City tax &amp; buffer", "₹10,000 – ₹15,000"), ("Total (excl. flights)", "₹1.32L – ₹1.90L")],
        "budget_note": "Per person, two sharing. Venice accommodation is the big variable; staying in Cannaregio saves a lot without losing the atmosphere.",
        "tips": [
            "Book Uffizi, Accademia, Doge's Palace and the Pisa tower weeks ahead. Timed entries are not optional in peak season.",
            "Validate paper train tickets; digital tickets are tied to your name and need ID.",
            "A vaporetto pass is worth it in Venice; single tickets are expensive.",
            "Coffee at the bar costs a fraction of coffee at a table. Stand like a local.",
            "Pisa is a half-day, not a day. Lucca is a lovely add-on if you have the energy.",
            "Many churches require covered shoulders and knees. Carry a light scarf.",
        ],
        "rainy": "Venice: the Accademia, St Mark's, or a long lunch. Florence: the Uffizi, Palazzo Pitti, or the Mercato Centrale. Pisa: the cathedral and a riverside café.",
        "ideal": "Couples, art lovers, first-time Italy",
        "skip": "You want beaches or a road trip",
        "from": "Our own rail trip through Veneto and Tuscany. Prices checked late 2025.",
        "cta": "Plan my Italy trip",
    },
    {
        "slug": "california-las-vegas",
        "tag": "USA",
        "region": "north-america",
        "title": "California &amp; Las Vegas",
        "meta_title": "California coast & Las Vegas — a 10-day road trip — Bhattacharya – Custom Travel Itineraries",
        "meta_desc": "A 10-day California and Las Vegas itinerary: San Francisco, Monterey, Big Sur, Santa Barbara, Los Angeles and Vegas. Road-trip notes and budgets.",
        "h1": "Coast road, desert lights.",
        "kicker": ["USA", "10 days", "San Francisco to Las Vegas"],
        "lede": "Golden Gate mornings, redwood detours, a night in Santa Barbara, then the full neon of Las Vegas. One road trip, two very different moods.",
        "img": "1501594907352-04cda38ebc29",
        "alt": "The Golden Gate Bridge spanning the water with San Francisco in the distance",
        "stats": [("Duration", "10 days, 9 nights"), ("Best time", "April–June, September–October"), ("Budget", "from ₹2.2L / $2,500 pp"), ("Pace", "Balanced")],
        "intro": [
            "This is the California trip we recommend to friends who have one week and a half and want both the postcard coast and a bit of nonsense. You drive the coast south, then fly or drive to Vegas for the finale.",
            "It works for families and couples. The driving is manageable if you split it into short legs and resist the urge to add Yosemite &mdash; that is a different trip.",
        ],
        "why": "San Francisco first, then the coast road south in short hops: Monterey, Santa Barbara, Los Angeles. Vegas last, because after the coast you are ready for noise and a pool. Drop the car in LA and fly to Vegas, or drive the 4 hours if you enjoy desert highways.",
        "route": [("San Francisco", "2 nights · bridge &amp; bay"), ("Monterey &amp; Carmel", "1 night · coast"), ("Santa Barbara", "1 night · Spanish tiles"), ("Los Angeles", "2 nights · museums &amp; beaches"), ("Las Vegas", "3 nights · neon &amp; desert")],
        "days": [
            ("San Francisco, on arrival", "Check in, walk North Beach and the Embarcadero, and see the bridge from Crissy Field at sunset. Eat seafood in a neighbourhood place, not on Fisherman's Wharf.", "Arrival · walk"),
            ("Alcatraz and the bridge", "Book Alcatraz weeks ahead (the night tour is excellent). Afternoon drive or bus to the Golden Gate, Sausalito for coffee, and back via the Presidio. Cable car if the queue is short.", "Island · icons"),
            ("Down the coast to Monterey", "Pick up the car, drive via Half Moon Bay and Santa Cruz. 17-Mile Drive, then Carmel's beach and cottages. Dinner in Monterey; the aquarium tomorrow is optional but good.", "Drive · 2.5 hours"),
            ("Big Sur to Santa Barbara", "The best drive of the trip: Bixby Bridge, Pfeiffer Beach, a redwood stop. Lunch in Big Sur, then continue to Santa Barbara for the night. Check road conditions &mdash; closures happen.", "Drive · 5–6 hours with stops"),
            ("Santa Barbara to LA", "Morning at the courthouse and the mission, then the beach. Drive into LA in the afternoon, check in around Los Feliz or Santa Monica. Griffith Observatory at sunset if the traffic gods allow.", "Drive · 2 hours"),
            ("Los Angeles", "Pick one: the Getty, LACMA, Venice Beach and the canals, or a studio tour. Do not try to do all of LA in a day. Dinner in Koreatown or Silver Lake.", "City · choose one"),
            ("To Las Vegas", "Fly from LAX/Burbank (fast) or drive through the desert (4 hours). Check in, walk the Strip, and watch the Bellagio fountains after dark. Book a show for tomorrow.", "Flight or drive"),
            ("Vegas, beyond the Strip", "Morning at Red Rock Canyon or Hoover Dam, afternoon by the pool, and a proper dinner. See a show &mdash; Cirque, comedy, whatever suits. Walk the neon museum if you want the old stories.", "Desert · show"),
            ("A slow Vegas day", "Downtown for the vintage signs and a cheaper, better lunch. Spa, pool, or a day trip to the Valley of Fire if you have a car. Last-night steak or tacos, both valid.", "Choose your pace"),
            ("Home", "Breakfast, pack, and the airport. If you have time, the Neon Museum shop has the best souvenirs. Return the car if you drove.", "Departure"),
        ],
        "stays": [
            ("San Francisco &mdash; North Beach or the Marina", "Walkable, good food, and close to the bridge. Parking is painful; use the car only when leaving the city."),
            ("Monterey &mdash; near Cannery Row", "Convenient for the aquarium and an early coast start. Carmel is prettier but pricier."),
            ("Santa Barbara &mdash; downtown", "Walk to the courthouse, the mission and dinner. One night is enough."),
            ("Los Angeles &mdash; Los Feliz or Santa Monica", "Los Feliz for food and Griffith Park; Santa Monica for the beach and a calmer evening."),
            ("Las Vegas &mdash; centre Strip", "Walkable to the fountains and shows. Resort fees are real; factor them in."),
        ],
        "budget": [("9 nights of stays", "₹85,000 – ₹1,15,000"), ("Car rental &amp; fuel", "₹25,000 – ₹35,000"), ("Food &amp; coffee", "₹35,000 – ₹50,000"), ("Alcatraz, parks, shows", "₹20,000 – ₹35,000"), ("Buffer &amp; resort fees", "₹15,000 – ₹25,000"), ("Total (excl. flights)", "₹1.80L – ₹2.60L")],
        "budget_note": "Per person, two sharing. Las Vegas hotel prices swing enormously with events; book midweek if you can. One-way car rental may add a fee.",
        "tips": [
            "Book Alcatraz and any Vegas show ahead; both sell out.",
            "Check Big Sur road conditions the morning you drive. Highway 1 closes after storms.",
            "Parking in San Francisco and LA is expensive; choose hotels with parking or use transit.",
            "Vegas resort fees are added at checkout and can be $30–$50 a night.",
            "Tipping: 18–20% at restaurants, $2–$5 per bag, and a dollar or two for drinks.",
            "The desert is hot even in shoulder season. Carry water and don't hike at midday.",
        ],
        "rainy": "San Francisco: the Exploratorium or a ferry to Sausalito. LA: the Getty or a museum. Vegas: a spa, a show, or the Pinball Hall of Fame.",
        "ideal": "Families, couples, first-time USA road trip",
        "skip": "You want a relaxing beach-only holiday",
        "from": "Our family road trip from the Bay Area to Vegas. Prices checked late 2025.",
        "cta": "Plan my California trip",
    },
    {
        "slug": "east-coast-dc-philly-nyc-boston-niagara",
        "tag": "USA",
        "region": "north-america",
        "title": "US East Coast: DC, Philly, NYC, Boston &amp; Niagara",
        "meta_title": "DC, Philadelphia, NYC, Boston & Niagara — a 12-day itinerary — Bhattacharya – Custom Travel Itineraries",
        "meta_desc": "A 12-day US East Coast itinerary by train: Washington DC, Philadelphia, New York, Boston and Niagara Falls. History, food, theatre and the falls.",
        "h1": "Five stops, one very American train ride.",
        "kicker": ["USA", "12 days", "Washington to Niagara"],
        "lede": "Monuments, cheesesteaks, Broadway, Boston's North End and the roar of Niagara. An East Coast trip built around trains, walking and good meals.",
        "img": "1496588152823-86ff7695e68f",
        "alt": "The New York City skyline glowing at dusk seen across the water",
        "stats": [("Duration", "12 days, 11 nights"), ("Best time", "May–October"), ("Budget", "from ₹2.4L / $2,800 pp"), ("Pace", "Balanced")],
        "intro": [
            "The northeast corridor is made for trains: Washington to Boston in a day, city centres to city centres, no airportsecurity theatre. We add Niagara at the end, because after four cities you need something that makes you quiet.",
            "This is a big trip. It works best for adults and older children who can walk a lot and enjoy museums. If you have younger kids, cut one city and add a rest day.",
        ],
        "why": "Start in DC with the free museums and the Mall, then Philadelphia for a single dense day of history and food. New York gets three nights, Boston two, and Niagara two. The only awkward leg is Boston to Niagara &mdash; fly to Buffalo or take the long train via Albany; we explain both.",
        "route": [("Washington DC", "3 nights · monuments &amp; museums"), ("Philadelphia", "1 night · history &amp; food"), ("New York", "3 nights · theatre &amp; neighbourhoods"), ("Boston", "2 nights · freedom trail"), ("Niagara Falls", "2 nights · the falls"), ("Buffalo", "Departure")],
        "days": [
            ("DC, on the Mall", "Arrive, check in, and walk the National Mall at golden hour. Capitol, Washington Monument, Lincoln Memorial. Everything is free and outside; save the museums for tomorrow.", "Arrival · monuments"),
            ("Smithsonian day", "Pick two museums, not five: Air and Space and the National Museum of American History are the family favourites. Lunch at the Mitsitam Café in the American Indian Museum. Evening in Georgetown.", "Museums · free"),
            ("Arlington and the last DC morning", "Arlington Cemetery and the Changing of the Guard, then brunch in Shaw. Afternoon train to Philadelphia (1h 45m). Check in, walk the old city at dusk.", "Train · 1h 45m"),
            ("Philadelphia, in one day", "Liberty Bell and Independence Hall (timed tickets), then Reading Terminal Market for lunch. A proper cheesesteak debate, the Magic Gardens if you like mosaics, and an evening train to New York.", "History · food"),
            ("New York, first look", "Check in, walk your neighbourhood, and see the skyline from the Brooklyn Bridge at sunset. Dinner in Chinatown or the East Village. Save Times Square for later; it is better at night.", "Arrival · walk"),
            ("Lower Manhattan and the harbour", "Statue of Liberty ferry early (book), then Wall Street and the 9/11 Memorial. Afternoon walk across the Brooklyn Bridge, pizza in Dumbo, and back for a Broadway show if you booked one.", "Ferry · theatre"),
            ("Museums and Central Park", "The Met for three hours, then Central Park down to Bethesda Terrace. Lunch on the Upper West Side, and a slow afternoon in the Village. No agenda for dinner &mdash; pick a place you walked past.", "Art · park"),
            ("Train to Boston", "Morning Amtrak to Boston (4 hours). Check in, walk the Freedom Trail's first half, and eat in the North End. Cannoli is mandatory.", "Train · 4 hours"),
            ("Boston, properly", "Freedom Trail second half, Beacon Hill, and a walk along the Charles. Harvard Yard in the afternoon if you have energy. Dinner in the South End.", "History · walking"),
            ("To Niagara Falls", "Option A: fly Boston to Buffalo (1.5h) and taxi to the falls. Option B: train to Albany and onward &mdash; scenic but long. Check in, see the falls illuminated at night.", "Travel · falls at night"),
            ("Niagara, up close", "Maid of the Mist (seasonal) or Cave of the Winds, then the Canadian side for the best view if you have a passport. Afternoon in Niagara-on-the-Lake or the wine country. Last dinner with a view.", "Falls · full day"),
            ("Home from Buffalo", "Breakfast, one last look at the falls, and the airport. If you are driving, the route through upstate New York is lovely in autumn.", "Departure"),
        ],
        "stays": [
            ("Washington DC &mdash; Dupont Circle or Capitol Hill", "Walkable, near the Metro, with good restaurants. Avoid the convention-centre hotels if you want character."),
            ("Philadelphia &mdash; Old City", "One night, walkable to Independence Hall and Reading Terminal. Parking is not needed."),
            ("New York &mdash; Lower East Side or West Village", "Better value and better food than Midtown, with easy subway access."),
            ("Boston &mdash; Back Bay or North End", "Back Bay is quiet and central; the North End is atmospheric and close to the Freedom Trail."),
            ("Niagara Falls &mdash; the Canadian side if possible", "The views are better and the walk is nicer. Remember your passport."),
        ],
        "budget": [("11 nights of stays", "₹95,000 – ₹1,30,000"), ("Amtrak &amp; local transit", "₹30,000 – ₹45,000"), ("Food &amp; coffee", "₹40,000 – ₹55,000"), ("Museums, shows, falls", "₹25,000 – ₹40,000"), ("Buffer", "₹15,000"), ("Total (excl. flights)", "₹2.05L – ₹2.85L")],
        "budget_note": "Per person, two sharing. Amtrak Northeast Regional is cheaper than Acela; book two to four weeks ahead. Niagara accommodation is expensive in summer.",
        "tips": [
            "Book Amtrak early; Northeast Regional fares rise as the train fills.",
            "DC's Smithsonian museums are free; do not waste the day queuing for paid attractions.",
            "Broadway tickets: lottery or TKTS for discounts, but book ahead if a specific show matters.",
            "Niagara: Maid of the Mist runs roughly April–November. Check the season before planning around it.",
            "Crossing to Canada requires a passport and can add time; the US side is still worth it.",
            "Boston to Niagara is the weak link. Flying to Buffalo saves a whole day.",
        ],
        "rainy": "Every city has a good indoor option: the Smithsonian, the Franklin Institute, the Met, the Museum of Fine Arts, or a long lunch. Niagara in rain is dramatic but slippery.",
        "ideal": "Families with older kids, history lovers, theatre fans",
        "skip": "You have less than ten days or hate big cities",
        "from": "Our family trip on the Northeast Corridor, with a detour to the falls. Prices checked late 2025.",
        "cta": "Plan my East Coast trip",
    },
]

# Cards for the hand-written demo guides already on the site.
EXTRAS = [
    {
        "slug": "japan",
        "region": "asia",
        "title": "Japan, unhurried",
        "meta": "10 days · Tokyo → Osaka · Balanced",
        "desc": "Cities first, then quiet. Markets at dawn, one perfect ryokan, and enough empty hours to get pleasantly lost.",
        "img": "1493976040374-85c8e12f0c0e",
        "alt": "A lantern-lit lane in Kyoto leading to a wooden pagoda at dusk",
        "tag": "Japan",
    },
    {
        "slug": "portugal",
        "region": "europe",
        "title": "Portugal, at train speed",
        "meta": "8 days · Lisbon → Porto · Easy-going",
        "desc": "Two cities, one university town, and the Douro valley sliding past the window. Custard tarts counted as research.",
        "img": "1555881400-74d7acaacd8b",
        "alt": "Colourful riverside houses and boats along the Douro in Porto",
        "tag": "Portugal",
    },
    {
        "slug": "kerala",
        "region": "india",
        "title": "Kerala, in low gear",
        "meta": "8 days · Kochi → Marari · Slow",
        "desc": "Tea hills, a night on the water, and a beach with nothing to do. The kind of trip where the driver becomes a friend.",
        "img": "1602216056096-3b40cc0c9944",
        "alt": "A traditional houseboat on a palm-lined backwater in Kerala",
        "tag": "India",
    },
    {
        "slug": "bali",
        "region": "asia",
        "title": "Bali, beyond the beach club",
        "meta": "8 days · Ubud → Uluwatu · Balanced",
        "desc": "Rice terraces before the coaches, a valley with no traffic, and sunsets that make the phone camera feel inadequate.",
        "img": "1537996194471-e657df975ab4",
        "alt": "The Ulun Danu temple reflected in a still lake in Bali",
        "tag": "Indonesia",
    },
]

CSS = "assets/css/style.css"
JS = "assets/js/site.js"
EMAIL = "mmt.trvl@gmail.com"


def header(active="itineraries", depth=""):
    return f'''<a class="skip-link" href="#main">Skip to content</a>

  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="index.html" aria-label="Bhattacharya – Custom Travel Itineraries home">
        <svg class="brand-mark" viewBox="0 0 40 40" fill="none" aria-hidden="true">
          <circle cx="20" cy="20" r="18.5" stroke="currentColor" stroke-width="1.2"/>
          <path d="M20 8.5 23.2 17 32 20l-8.8 3L20 31.5 16.8 23 8 20l8.8-3L20 8.5Z" fill="currentColor"/>
          <circle cx="20" cy="20" r="1.9" fill="#f6f1e7"/>
        </svg>
        <span class="brand-text">Bhattacharya<em>Custom Travel Itineraries</em></span>
      </a>
      <button class="nav-toggle" aria-expanded="false" aria-controls="site-nav">
        Menu
        <span class="nav-toggle-lines" aria-hidden="true"><span></span><span></span></span>
      </button>
      <nav class="site-nav" id="site-nav" aria-label="Primary">
        <a href="itineraries.html"{' aria-current="page"' if active == 'itineraries' else ''}>Itineraries</a>
        <a href="about.html">About</a>
        <a href="support.html">Pay what you wish</a>
        <a class="btn btn-small" href="request.html">Plan my trip</a>
      </nav>
    </div>
  </header>'''


FOOTER = f'''<footer class="site-footer">
    <div class="wrap">
      <div class="footer-grid">
        <div class="footer-brand">
          <a class="brand" href="index.html" aria-label="Bhattacharya – Custom Travel Itineraries home">
            <svg class="brand-mark" viewBox="0 0 40 40" fill="none" aria-hidden="true">
              <circle cx="20" cy="20" r="18.5" stroke="currentColor" stroke-width="1.2"/>
              <path d="M20 8.5 23.2 17 32 20l-8.8 3L20 31.5 16.8 23 8 20l8.8-3L20 8.5Z" fill="currentColor"/>
              <circle cx="20" cy="20" r="1.9" fill="#20291f"/>
            </svg>
            <span class="brand-text">Bhattacharya<em>Custom Travel Itineraries</em></span>
          </a>
          <p>Custom travel itineraries written by hand, from trips we&rsquo;ve actually taken. Home-based, independent, and happily un-corporate.</p>
        </div>
        <div class="footer-col">
          <h2>Explore</h2>
          <ul>
            <li><a href="itineraries.html">All itineraries</a></li>
            <li><a href="request.html">Custom planning</a></li>
            <li><a href="support.html">Pay what you wish</a></li>
            <li><a href="index.html#how-it-works">How it works</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h2>Studio</h2>
          <ul>
            <li><a href="about.html">About us</a></li>
            <li><a href="about.html#faq">FAQ</a></li>
            <li><a href="privacy.html">Privacy</a></li>
          </ul>
        </div>
        <div class="footer-col">
          <h2>Say hello</h2>
          <address>
            <a href="mailto:{EMAIL}">{EMAIL}</a><br>
            Replies within two working days.<br>
            Home-based in Ladera Ranch, California.
          </address>
        </div>
      </div>
      <div class="footer-bottom">
        <span>&copy; <span data-year>2026</span> Bhattacharya – Custom Travel Itineraries. All itineraries are personal recommendations, not bookings.</span>
        <span>Made slowly, with <span class="heart" aria-hidden="true">&#9829;</span> and too much chai.</span>
      </div>
    </div>
  </footer>

  <script src="{JS}"></script>'''


def head_html(t):
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{t["meta_title"]}</title>
  <meta name="description" content="{t["meta_desc"]}">
  <link rel="canonical" href="https://bhattacharyatravel.com/{t["slug"]}.html">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{t["title"]} — Bhattacharya – Custom Travel Itineraries">
  <meta property="og:description" content="{t["meta_desc"]}">
  <meta property="og:image" content="{img(t["img"], 1200)}">
  <meta name="theme-color" content="#f6f1e7">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400..600;1,9..144,400..600&family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{CSS}">
  <script>document.documentElement.classList.add("js");</script>
  <script type="application/ld+json">
  {json.dumps({"@context": "https://schema.org", "@type": "TouristTrip", "name": t["title"].replace("&amp;", "&"), "description": t["meta_desc"], "url": f"https://bhattacharyatravel.com/{t['slug']}.html", "image": img(t["img"], 1200)})}
  </script>
</head>
<body>'''


def trip_page(t):
    days = []
    for i, (title, text, tag) in enumerate(t["days"], 1):
        days.append(f'''
        <div class="day">
          <div class="day-num">Day <strong>{i:02d}</strong></div>
          <div class="day-content">
            <h3>{title}</h3>
            <p>{text}</p>
            <span class="day-tag">{tag}</span>
          </div>
        </div>''')

    route = "".join(
        f'\n          <li><strong>{place}</strong> <span>{note}</span></li>'
        for place, note in t["route"]
    )

    stays = "".join(
        f'<h3>{name}</h3>\n        <p>{text}</p>\n        ' for name, text in t["stays"]
    )

    budget = "".join(
        f'<tr><td>{item}</td><td>{amount}</td></tr>' for item, amount in t["budget"]
    )

    tips = "".join(f"\n          <li>{tip}</li>" for tip in t["tips"])

    stats = "".join(
        f'<div class="trip-stat"><span>{label}</span><strong>{value}</strong></div>'
        for label, value in t["stats"]
    )

    kicker = "".join(
        f'<span>{k}</span><span class="sep" aria-hidden="true"></span>' for k in t["kicker"][:-1]
    ) + f'<span>{t["kicker"][-1]}</span>'

    return f'''{head_html(t)}
  {header()}

  <main id="main">
    <section class="trip-hero">
      <img src="{img(t["img"], 1800)}" alt="{t["alt"]}" width="1800" height="1200" fetchpriority="high">
      <div class="wrap trip-hero-content">
        <div class="trip-kicker">{kicker}</div>
        <h1>{t["h1"]}</h1>
        <p class="lede">{t["lede"]}</p>
      </div>
    </section>

    <div class="trip-stats">
      <div class="wrap">{stats}</div>
    </div>

    <div class="wrap trip-layout">
      <article class="trip-article">
        <p>{t["intro"][0]}</p>
        <p>{t["intro"][1]}</p>

        <div class="trip-note">
          <p><strong>Why this route:</strong> {t["why"]}</p>
        </div>

        <h2><span class="num">01</span> The route at a glance</h2>
        <ol class="route-line">{route}</ol>

        <h2><span class="num">02</span> Day by day</h2>
        {"".join(days)}

        <h2><span class="num">03</span> Where we&rsquo;d stay</h2>
        {stays}

        <h2><span class="num">04</span> What we&rsquo;d budget</h2>
        <p>Per person, two sharing, excluding long-haul flights.</p>
        <table class="budget-table">
          <thead><tr><th>Item</th><th>Estimate</th></tr></thead>
          <tbody>{budget}</tbody>
        </table>
        <p class="form-note">{t["budget_note"]}</p>

        <h2><span class="num">05</span> Good to know</h2>
        <ul>{tips}</ul>

        <div class="trip-note">
          <p><strong>Rainy day plan B:</strong> {t["rainy"]}</p>
        </div>

        <div class="cta-band" style="margin-top: 2.5rem;">
          <div>
            <h2 style="font-size: clamp(1.7rem, 3vw, 2.4rem);">Want this, bent around you?</h2>
            <p>Different dates, kids in tow, a slower pace or one more stop? Tell us and we&rsquo;ll rewrite the days.</p>
          </div>
          <div class="cta-actions">
            <a class="btn" href="request.html">{t["cta"]} <span class="arrow" aria-hidden="true">&rarr;</span></a>
          </div>
        </div>
      </article>

      <aside class="trip-aside">
        <div class="aside-card">
          <h3>At a glance</h3>
          <dl class="aside-facts">
            <div><dt>Route</dt><dd>{t["kicker"][2]}</dd></div>
            <div><dt>Duration</dt><dd>{t["stats"][0][1]}</dd></div>
            <div><dt>Best time</dt><dd>{t["stats"][1][1]}</dd></div>
            <div><dt>Budget</dt><dd>{t["stats"][2][1]}</dd></div>
            <div><dt>Ideal for</dt><dd>{t["ideal"]}</dd></div>
            <div><dt>Skip if</dt><dd>{t["skip"]}</dd></div>
          </dl>
          <a class="btn" href="request.html">Make it yours <span class="arrow" aria-hidden="true">&rarr;</span></a>
          <a class="btn btn-ghost" href="support.html">Pay what you wish</a>
        </div>
        <div class="aside-card">
          <h3>Written from</h3>
          <p class="aside-lede">{t["from"]}</p>
          <a class="link-arrow" href="itineraries.html">All itineraries <span class="arrow" aria-hidden="true">&rarr;</span></a>
        </div>
      </aside>
    </div>
  </main>

  {FOOTER}
</body>
</html>
'''


def card(t):
    if "stats" in t:
        tag = t.get("tag", t["kicker"][0].split(" · ")[0])
        meta_html = f'<span>{t["stats"][0][1]}</span><span class="sep" aria-hidden="true"></span><span>{t["kicker"][2]}</span>'
        url = f'{t["slug"]}.html'
        desc = t["lede"]
    else:
        tag = t["tag"]
        meta = t["meta"].split(" · ")
        meta_html = f'<span>{meta[0]}</span><span class="sep" aria-hidden="true"></span><span>{meta[1]}</span><span class="sep" aria-hidden="true"></span><span>{meta[2]}</span>'
        url = f'{t["slug"]}.html'
        desc = t["desc"]
    return f'''
          <article class="trip-card reveal" data-region="{t["region"]}">
            <a class="trip-media" href="{url}">
              <span class="trip-tag">{tag}</span>
              <img src="{img(t["img"])}" alt="{t["alt"]}" width="900" height="675" loading="lazy">
            </a>
            <div class="trip-body">
              <div class="trip-meta">{meta_html}</div>
              <h3><a href="{url}">{t["title"]}</a></h3>
              <p>{desc}</p>
              <a class="link-arrow" href="{url}">Read the itinerary <span class="arrow" aria-hidden="true">&rarr;</span></a>
            </div>
          </article>'''

    # unreachable


def itineraries_page():
    all_cards = [card(t) for t in TRIPS] + [card(t) for t in EXTRAS]
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Itineraries — Bhattacharya – Custom Travel Itineraries</title>
  <meta name="description" content="Hand-written travel itineraries from trips we've actually taken: Europe, the USA, Mexico, Canada, Japan, India and Bali. Read every day for free.">
  <link rel="canonical" href="https://bhattacharyatravel.com/itineraries.html">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Itineraries — Bhattacharya – Custom Travel Itineraries">
  <meta property="og:description" content="Routes we know house by house. Read the full day-by-day, free.">
  <meta property="og:image" content="{img("1488646953014-85cb44e25828", 1200)}">
  <meta name="theme-color" content="#f6f1e7">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400..600;1,9..144,400..600&family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{CSS}">
  <script>document.documentElement.classList.add("js");</script>
</head>
<body>
  {header()}

  <main id="main">
    <section class="page-hero">
      <div class="wrap">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="index.html">Home</a><span>/</span><span>Itineraries</span>
        </nav>
        <span class="eyebrow">The notebook, opened</span>
        <h1>Routes we know <em>house by house.</em></h1>
        <p class="lede">
          These are the trips we&rsquo;ve taken ourselves &mdash; not scraped itineraries.
          Read every day for free, borrow what you like, or ask us to bend one around
          your dates and people.
        </p>
      </div>
    </section>

    <section class="section-tight">
      <div class="wrap">
        <div class="filter-bar" role="group" aria-label="Filter itineraries by region">
          <button class="chip" data-filter="all" aria-pressed="true">All trips</button>
          <button class="chip" data-filter="europe" aria-pressed="false">Europe</button>
          <button class="chip" data-filter="north-america" aria-pressed="false">North America</button>
          <button class="chip" data-filter="cruise" aria-pressed="false">Cruises</button>
          <button class="chip" data-filter="asia" aria-pressed="false">Asia</button>
          <button class="chip" data-filter="india" aria-pressed="false">India</button>
        </div>

        <div class="trip-grid">{"".join(all_cards)}
        </div>

        <div class="support-note reveal" style="margin-top: 3rem;">
          <strong>Don&rsquo;t see your trip?</strong> That&rsquo;s the fun part. We write custom plans for
          anywhere we&rsquo;ve travelled &mdash; and say honestly when we haven&rsquo;t. <a href="request.html">Tell us where you&rsquo;re headed &rarr;</a>
        </div>
      </div>
    </section>
  </main>

  {FOOTER}
</body>
</html>
'''


def main():
    for t in TRIPS:
        (ROOT / f'{t["slug"]}.html').write_text(trip_page(t), encoding="utf-8")
        print("wrote", t["slug"] + ".html")
    (ROOT / "itineraries.html").write_text(itineraries_page(), encoding="utf-8")
    print("wrote itineraries.html")


if __name__ == "__main__":
    main()
