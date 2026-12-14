#!/usr/bin/env python3
"""Build the two public sample itineraries as PDF and DOCX.

Run from the repository root with a Python environment that has reportlab
and python-docx installed:

    python3 tools/build_samples.py

The generated files are written to samples/.
"""

from __future__ import annotations

import os
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
IMAGES = ROOT / "tools" / "sample-images"
OUT = ROOT / "samples"
OUT.mkdir(parents=True, exist_ok=True)

PAPER = HexColor("#f6f1e7")
PAPER_DEEP = HexColor("#ede4d3")
WHITE = HexColor("#fffdf7")
INK = HexColor("#20291f")
INK_SOFT = HexColor("#55604f")
INK_FAINT = HexColor("#7b8474")
TERRACOTTA = HexColor("#a8441f")
LINE = HexColor("#dcd2c0")

FONT_DIR = Path("/System/Library/Fonts/Supplemental")
pdfmetrics.registerFont(TTFont("Georgia", str(FONT_DIR / "Georgia.ttf")))
pdfmetrics.registerFont(TTFont("Georgia-Bold", str(FONT_DIR / "Georgia Bold.ttf")))
pdfmetrics.registerFont(TTFont("Georgia-Italic", str(FONT_DIR / "Georgia Italic.ttf")))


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
        "Subway: tap a contactless card or phone per person; children under 44 inches ride free with an adult.",
        "Museums: the Met and Natural History offer pay-what-you-wish for New York residents; check current rules before relying on it.",
        "Rain plan: swap the High Line for the Museum of Modern Art or the Intrepid Museum.",
        "Accessibility: major sights have step-free routes; verify elevator status at subway stations on the MTA app.",
        "Pace: this plan uses two big anchors most days, not five. That is deliberate.",
    ],
    "booking": {
        "hotels": [
            ("Google Hotels — New York (Dec 15–20, 4 guests)",
             "https://www.google.com/travel/search?q=New+York+hotels+Dec+15-20+4+guests"),
        ],
        "flights": [
            ("Google Flights — LAX ↔ NYC (Dec 15–20, price-sorted)",
             "https://www.google.com/flights?hl=en#flt=LAX.NYC.2026-12-15*NYC.LAX.2026-12-20;c:USD;e:1;sd:1;stops:0,1"),
        ],
    },
    "transport": {
        "metro": [
            ("MTA Subway & Bus — New York City transit",
             "https://new.mta.info/"),
        ],
        "trains": [
            ("Amtrak — Regional rail to/from NYC",
             "https://www.amtrak.com/"),
        ],
    },
    "transport": {
        "metro": [
            ("MTA Subway & Bus — New York City transit",
             "https://new.mta.info/"),
        ],
        "trains": [
            ("Amtrak — Regional rail to/from NYC",
             "https://www.amtrak.com/"),
        ],
    },

    "cover": "nyc-cover.jpg",
}

EUROPE = {
    "slug": "paris-swiss-alps-dublin-9-nights",
    "kicker": "Sample itinerary  ·  France  ·  Switzerland  ·  Ireland",
    "title": "Paris, the Swiss Alps & Dublin",
    "subtitle": "Nine nights from Los Angeles, with three bases and one big loop",
    "prepared_for": "The Sample Family (illustrative)",
    "facts": [
        ("Route", "LAX → CDG → ZRH → DUB → LAX"),
        ("Duration", "9 nights / 10 days"),
        ("Season", "Peak summer"),
        ("Party", "Family of four"),
        ("Pace", "Balanced, 3 day trips"),
        ("Budget", "$11,850 including airfare"),
    ],
    "intro": (
        "A worked example of a multi-city family itinerary built around three very different "
        "landscapes: Paris on foot, the Swiss Alps by rail, and Dublin at an easy pace. The "
        "routing is deliberately linear — Los Angeles to Paris, a short hop to Zurich, a short "
        "hop to Dublin, then home — so no day is wasted doubling back."
    ),
    "assumptions": [
        "Peak summer travel, when both airfare and hotel rates are at their highest.",
        "Average $200 per night for accommodation: 9 nights = $1,800.",
        "A/C family rooms or suites with a kitchen, sleeping four, near each city centre.",
        "Paris metro day pass that includes the Versailles RER trip.",
        "Swiss Family Pass for trains, boats and mountain railways.",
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
                "Eiffel Tower timed entry in the morning, then a Seine walk to the Tuileries. "
                "Afternoon: Louvre highlights, Place de la Concorde and the Champs-Élysées. "
                "Sunset at the Arc de Triomphe; Montmartre is the alternative if the family wants "
                "a neighbourhood instead."
            ),
            "plan": [
                "Eiffel Tower: book the summit or second floor 60 days ahead; allow 2 hours.",
                "Louvre: pick three highlights; do not attempt the whole museum.",
                "Walk: Tuileries → Concorde → Champs-Élysées → Arc de Triomphe.",
                "Sunset: Arc de Triomphe or Sacré-Cœur, not both.",
            ],
            "tip": (
                "The Louvre is closed on some weekdays and busiest mid-morning. Check the current "
                "schedule and book the first slot."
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
                "This is the gentlest of the three mountain days and a good first Alpine outing. "
                "Check the summit webcam before leaving Zurich."
            ),
        },
        {
            "n": "06",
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
            "n": "07",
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
            "n": "08",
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
            "n": "09",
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
            "n": "10",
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
        ("Accommodation, 9 nights at avg $200", 1800),
        ("Airfare for four (LAX–CDG, CDG–ZRH, ZRH–DUB, DUB–LAX)", 6200),
        ("Trains, metro passes, Swiss Family Pass, transfers", 950),
        ("Food and groceries for four", 1600),
        ("Attractions and excursions", 900),
        ("Buffer and incidentals", 400),
    ],
    "budget_note": (
        "Peak-summer airfare is the biggest variable. Booking 4–6 months ahead and being flexible "
        "by a day or two can move the total by more than $1,000."
    ),
    "book": [
        "International flights and intra-Europe hops (4–6 months ahead).",
        "Paris: Eiffel Tower summit, Louvre timed entry, Versailles palace and gardens.",
        "Zurich: Swiss Family Pass; no seat reservations needed on most regional trains.",
        "Dublin: Book of Kells and Kilmainham Gaol.",
        "Family rooms or suites with A/C and a kitchen (especially Paris and Zurich in summer).",
    ],
    "route_logic": [
        "Los Angeles to Paris first: take the longest flight while everyone is fresh, then recover in one place for three nights.",
        "Paris to Zurich by air: 1h 15m instead of a six-hour rail day with bags and children.",
        "Zurich to Dublin by air: 2h 15m, then a short ride home from Los Angeles.",
        "No city is visited twice. Every transfer moves the trip forward, and the final flight is the only long one.",
    ],
    "notes": [
        "Luggage: one carry-on each plus one shared checked bag keeps the three-city move manageable.",
        "Heat: Paris and Zurich can both reach the 90s°F in summer. Book A/C explicitly; it is not universal in Europe.",
        "Swiss Family Pass: covers children under 16 travelling with parents on most trains, boats and mountain railways; check current inclusions.",
        "Food budget: breakfast at the apartment, a picnic lunch and one restaurant meal a day is realistic at this budget.",
        "Pacing: three full-day excursions in four Zurich nights is the maximum we would recommend for a family. If the weather turns, swap the order rather than cramming.",
    ],
    "booking": {
        "hotels": [
            ("Google Hotels — Paris (3 nights)",
             "https://www.google.com/travel/search?q=Paris+hotels+July+10-13+4+guests"),
            ("Google Hotels — Zurich (4 nights)",
             "https://www.google.com/travel/search?q=Zurich+hotels+July+13-17+4+guests"),
            ("Google Hotels — Dublin (2 nights)",
             "https://www.google.com/travel/search?q=Dublin+hotels+July+17-19+4+guests"),
        ],
        "flights": [
            ("Google Flights — LAX → CDG → ZRH → DUB → LAX (price-sorted, stops filtered)",
             "https://www.google.com/flights?hl=en#flt=LAX.CDG.2026-07-10*CDG.ZRH.2026-07-13*ZRH.DUB.2026-07-17*DUB.LAX.2026-07-19;c:USD;e:1;sd:1;stops:0,1"),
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
    },

    "cover": "alps-cover.jpg",
}

DOCS = [NYC, EUROPE]


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------

def usd(value: int) -> str:
    return f"${value:,}"


def pdf_styles():
    return {
        "kicker": ParagraphStyle(
            "kicker", fontName="Helvetica-Bold", fontSize=8.5, leading=11,
            textColor=TERRACOTTA, spaceAfter=8,
        ),
        "h1": ParagraphStyle(
            "h1", fontName="Georgia-Bold", fontSize=21, leading=25,
            textColor=INK, spaceBefore=2, spaceAfter=10,
        ),
        "h2": ParagraphStyle(
            "h2", fontName="Georgia-Bold", fontSize=15, leading=19,
            textColor=INK, spaceBefore=18, spaceAfter=7,
        ),
        "h3": ParagraphStyle(
            "h3", fontName="Georgia-Bold", fontSize=12.5, leading=16,
            textColor=INK, spaceBefore=10, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body", fontName="Helvetica", fontSize=10.2, leading=15.2,
            textColor=INK_SOFT, spaceAfter=7,
        ),
        "body_dark": ParagraphStyle(
            "body_dark", fontName="Helvetica", fontSize=10.2, leading=15.2,
            textColor=INK, spaceAfter=7,
        ),
        "small": ParagraphStyle(
            "small", fontName="Helvetica", fontSize=8.7, leading=12.2,
            textColor=INK_FAINT,
        ),
        "small_dark": ParagraphStyle(
            "small_dark", fontName="Helvetica", fontSize=8.7, leading=12.2,
            textColor=INK,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName="Helvetica", fontSize=9.7, leading=13.6,
            textColor=INK_SOFT, leftIndent=12, bulletIndent=2, spaceAfter=3,
        ),
        "tip": ParagraphStyle(
            "tip", fontName="Helvetica-Oblique", fontSize=9.3, leading=13.2,
            textColor=INK, spaceAfter=0,
        ),
        "daynum": ParagraphStyle(
            "daynum", fontName="Helvetica-Bold", fontSize=8, leading=10,
            textColor=TERRACOTTA,
        ),
        "daytitle": ParagraphStyle(
            "daytitle", fontName="Georgia-Bold", fontSize=12.8, leading=15.5,
            textColor=INK,
        ),
        "base": ParagraphStyle(
            "base", fontName="Helvetica-Oblique", fontSize=8.8, leading=12,
            textColor=INK_FAINT, spaceBefore=3, spaceAfter=4,
        ),
        "table_label": ParagraphStyle(
            "table_label", fontName="Helvetica", fontSize=9.5, leading=12.5,
            textColor=INK_SOFT,
        ),
        "table_value": ParagraphStyle(
            "table_value", fontName="Helvetica-Bold", fontSize=9.5, leading=12.5,
            textColor=INK,
        ),
        "caption": ParagraphStyle(
            "caption", fontName="Helvetica-Oblique", fontSize=8.2, leading=11,
            textColor=INK_FAINT, spaceBefore=4,
        ),
    }


def draw_cover(canvas, doc, data):
    width, height = LETTER
    canvas.saveState()
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)

    cover_path = IMAGES / data["cover"]
    img = ImageReader(str(cover_path))
    img_w, img_h = img.getSize()
    box_w, box_h = width, 340
    scale = max(box_w / img_w, box_h / img_h)
    draw_w, draw_h = img_w * scale, img_h * scale
    canvas.drawImage(
        str(cover_path), (box_w - draw_w) / 2, height - box_h + (box_h - draw_h) / 2,
        width=draw_w, height=draw_h, mask="auto",
    )
    # A warm wash at the bottom of the photograph.
    canvas.setFillColor(PAPER)
    canvas.rect(0, height - box_h - 1, width, 1, stroke=0, fill=1)

    x = 54
    canvas.setFillColor(TERRACOTTA)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.drawString(x, height - box_h - 32, data["kicker"].upper())

    canvas.setFillColor(INK)
    canvas.setFont("Georgia-Bold", 31)
    canvas.drawString(x, height - box_h - 76, data["title"])

    canvas.setFillColor(INK_SOFT)
    canvas.setFont("Georgia-Italic", 13.5)
    subtitle_lines = simpleSplit(data["subtitle"], "Georgia-Italic", 13.5, width - 108)
    y = height - box_h - 100
    for line in subtitle_lines[:2]:
        canvas.drawString(x, y, line)
        y -= 17

    # Facts in three columns and two rows.
    col_x = [54, 236, 418]
    row_y = [height - box_h - 166, height - box_h - 226]
    for i, (label, value) in enumerate(data["facts"]):
        cx = col_x[i % 3]
        cy = row_y[i // 3]
        canvas.setFillColor(INK_FAINT)
        canvas.setFont("Helvetica-Bold", 7.4)
        canvas.drawString(cx, cy, label.upper())
        canvas.setFillColor(INK)
        canvas.setFont("Helvetica", 9.4)
        for line in simpleSplit(value, "Helvetica", 9.4, 160)[:2]:
            canvas.drawString(cx, cy - 13, line)
            cy -= 11

    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.8)
    canvas.line(54, 104, width - 54, 104)

    canvas.setFillColor(INK)
    canvas.setFont("Georgia-Bold", 11)
    canvas.drawString(54, 82, "Bhattacharya – Custom Travel Itineraries")
    canvas.setFillColor(INK_FAINT)
    canvas.setFont("Helvetica", 7.8)
    canvas.drawString(54, 66, "Prepared with AI assistance  ·  Reviewed by a human travel planner")
    canvas.drawRightString(width - 54, 82, "mmt.trvl@gmail.com")
    canvas.drawRightString(width - 54, 66, "SAMPLE DOCUMENT  ·  PDF + DOCX")
    canvas.restoreState()


def draw_body(canvas, doc, data):
    width, height = LETTER
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.7)
    canvas.line(54, height - 42, width - 54, height - 42)
    canvas.line(54, 42, width - 54, 42)

    canvas.setFillColor(INK)
    canvas.setFont("Georgia-Bold", 8.5)
    canvas.drawString(54, height - 33, "Bhattacharya – Custom Travel Itineraries")
    canvas.setFillColor(INK_FAINT)
    canvas.setFont("Helvetica", 7.6)
    canvas.drawRightString(width - 54, height - 33, "SAMPLE ITINERARY  ·  " + data["title"].upper())

    canvas.setFillColor(INK_FAINT)
    canvas.setFont("Helvetica", 7.6)
    canvas.drawString(54, 29, "mmt.trvl@gmail.com")
    canvas.drawCentredString(width / 2, 29, "AI-assisted draft  ·  human-reviewed")
    canvas.drawRightString(width - 54, 29, f"Page {doc.page}")
    canvas.restoreState()


def add_pdf_paragraph(story, text, style, bullet=False):
    story.append(Paragraph(escape(text), style, bulletText="•" if bullet else None))


def build_pdf(data):
    styles = pdf_styles()
    path = OUT / f"{data['slug']}.pdf"

    doc = BaseDocTemplate(
        str(path), pagesize=LETTER,
        leftMargin=54, rightMargin=54, topMargin=58, bottomMargin=54,
        title=data["title"], author="Bhattacharya – Custom Travel Itineraries",
        subject="Sample custom travel itinerary",
        creator="Bhattacharya – Custom Travel Itineraries",
    )

    cover_frame = Frame(0, 0, LETTER[0], LETTER[1], id="cover",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    body_frame = Frame(54, 54, LETTER[0] - 108, LETTER[1] - 112, id="body",
                       leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame],
                     onPage=lambda c, d: draw_cover(c, d, data)),
        PageTemplate(id="body", frames=[body_frame],
                     onPage=lambda c, d: draw_body(c, d, data)),
    ])

    story = [NextPageTemplate("body"), PageBreak()]

    story.append(Paragraph("THE BRIEF", styles["kicker"]))
    story.append(Paragraph(escape("What this trip is for"), styles["h1"]))
    add_pdf_paragraph(story, data["intro"], styles["body"])

    # Trip at a glance
    glance_rows = [[Paragraph(escape("Prepared for"), styles["table_label"]),
                    Paragraph(escape(data["prepared_for"]), styles["table_value"])]]
    for label, value in data["facts"]:
        glance_rows.append([Paragraph(escape(label), styles["table_label"]),
                            Paragraph(escape(value), styles["table_value"])])
    glance = Table(glance_rows, colWidths=[88, 416])
    glance.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, PAPER]),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(Spacer(1, 4))
    story.append(glance)
    story.append(Spacer(1, 6))

    # Assumptions
    story.append(Paragraph("Planning assumptions", styles["h2"]))
    for item in data["assumptions"]:
        add_pdf_paragraph(story, item, styles["bullet"], bullet=True)

    # Images on the overview page if there is room; otherwise they flow.
    story.append(Spacer(1, 10))
    img_cells = []
    for filename, caption in data["images"][:2]:
        img_path = IMAGES / filename
        iw, ih = ImageReader(str(img_path)).getSize()
        w = 246
        h = w * ih / iw
        img_cells.append([
            Image(str(img_path), width=w, height=h),
            Paragraph(escape(caption), styles["caption"]),
        ])
    if len(img_cells) == 2:
        img_table = Table([[img_cells[0][0], img_cells[1][0]],
                           [img_cells[0][1], img_cells[1][1]]],
                          colWidths=[252, 252])
        img_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(img_table)

    # Days
    story.append(PageBreak())
    story.append(Paragraph("DAY BY DAY", styles["kicker"]))
    story.append(Paragraph(escape("The plan, in order"), styles["h1"]))
    add_pdf_paragraph(
        story,
        "Each day lists the route, the practical sequence and one honest note. Times are "
        "deliberately loose: this is a plan to follow, not a schedule to survive.",
        styles["body"],
    )
    story.append(Spacer(1, 6))

    for day in data["days"]:
        header = Table(
            [[Paragraph("DAY " + day["n"], styles["daynum"]),
              Paragraph(escape(day["title"]), styles["daytitle"])]],
            colWidths=[54, 450],
        )
        header.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PAPER_DEEP),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        block = [header,
                 Paragraph("Base: " + escape(day["base"]), styles["base"]),
                 Paragraph(escape(day["body"]), styles["body"])]
        for item in day["plan"]:
            block.append(Paragraph(escape(item), styles["bullet"], bulletText="•"))
        tip_para = Paragraph(
            "<b>Good to know.</b> " + escape(day["tip"]), styles["tip"]
        )
        tip = Table([[tip_para]], colWidths=[504])
        tip.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), WHITE),
            ("BOX", (0, 0), (-1, -1), 0.5, LINE),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        block.append(Spacer(1, 2))
        block.append(tip)
        block.append(Spacer(1, 12))
        story.append(KeepTogether(block))

    # More images
    if len(data["images"]) > 2:
        story.append(PageBreak())
        story.append(Paragraph("ROUTE LOGIC", styles["kicker"]))
        story.append(Paragraph(escape("Why the trip runs in this order"), styles["h1"]))
        for item in data.get("route_logic", []):
            add_pdf_paragraph(story, item, styles["bullet"], bullet=True)
        story.append(Spacer(1, 14))
        story.append(Paragraph("PLACES IN THIS PLAN", styles["kicker"]))
        story.append(Paragraph(escape("A visual index"), styles["h1"]))
        story.append(Spacer(1, 4))
        rows = []
        for i in range(2, len(data["images"]), 2):
            pair = data["images"][i:i + 2]
            cells = []
            for filename, caption in pair:
                img_path = IMAGES / filename
                iw, ih = ImageReader(str(img_path)).getSize()
                w = 246
                h = w * ih / iw
                cells.append([Image(str(img_path), width=w, height=h),
                               Paragraph(escape(caption), styles["caption"])])
            if len(cells) == 1:
                cells.append([Spacer(1, 1), Paragraph("", styles["caption"])])
            rows.append([cells[0][0], cells[1][0]])
            rows.append([cells[0][1], cells[1][1]])
        visual = Table(rows, colWidths=[252, 252])
        visual.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(visual)
        story.append(PageBreak())
    else:
        story.append(PageBreak())

    # Budget
    story.append(Paragraph("THE BUDGET", styles["kicker"]))
    story.append(Paragraph(escape("What it costs, in US dollars"), styles["h1"]))
    budget_rows = [[Paragraph("Estimated cost", styles["table_value"]),
                    Paragraph("USD", styles["table_value"])]]
    for label, amount in data["budget"]:
        budget_rows.append([Paragraph(escape(label), styles["table_label"]),
                            Paragraph(usd(amount), styles["table_value"])])
    total = sum(amount for _, amount in data["budget"])
    budget_rows.append([Paragraph("Total", styles["table_value"]),
                        Paragraph(usd(total), styles["table_value"])])
    budget = Table(budget_rows, colWidths=[380, 124], repeatRows=1)
    budget.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PAPER_DEEP),
        ("ROWBACKGROUNDS", (0, 1), (-1, -2), [WHITE, PAPER]),
        ("BACKGROUND", (0, -1), (-1, -1), PAPER_DEEP),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(budget)
    story.append(Spacer(1, 8))
    add_pdf_paragraph(story, data["budget_note"], styles["small"])

    # Book ahead + notes
    story.append(Paragraph("Book first", styles["h2"]))
    for item in data["book"]:
        add_pdf_paragraph(story, item, styles["bullet"], bullet=True)

    # How to book travel
    booking = data.get("booking")
    if booking:
        story.append(Paragraph("How to book travel", styles["h2"]))
        if booking.get("hotels"):
            story.append(Paragraph("Hotels", styles["h3"]))
            for label, url in booking["hotels"]:
                story.append(Paragraph(
                    f'<a href="{url}" color="#20291f">{label}</a>',
                    styles["bullet"], bulletText="•"
                ))
        if booking.get("flights"):
            story.append(Paragraph("Flights", styles["h3"]))
            for label, url in booking["flights"]:
                story.append(Paragraph(
                    f'<a href="{url}" color="#20291f">{label}</a>',
                    styles["bullet"], bulletText="•"
                ))
        if booking.get("transport"):
            transport = booking["transport"]
            if transport.get("metro"):
                story.append(Paragraph("Metro & buses", styles["h3"]))
                for label, url in transport["metro"]:
                    story.append(Paragraph(
                        f'<a href="{url}" color="#20291f">{label}</a>',
                        styles["bullet"], bulletText="•"
                    ))
            if transport.get("trains"):
                story.append(Paragraph("Trains", styles["h3"]))
                for label, url in transport["trains"]:
                    story.append(Paragraph(
                        f'<a href="{url}" color="#20291f">{label}</a>',
                        styles["bullet"], bulletText="•"
                    ))

    story.append(Paragraph("Good to know", styles["h2"]))
    for item in data["notes"]:
        add_pdf_paragraph(story, item, styles["bullet"], bullet=True)

    story.append(Spacer(1, 12))
    made = Table([[Paragraph(
        "<b>How this document was made.</b> Drafted with AI assistance from the request "
        "brief, then reviewed line by line by a human travel planner with firsthand travel "
        "experience. Prices and opening hours are planning estimates; confirm them before "
        "booking.",
        styles["small_dark"],
    )]], colWidths=[504])
    made.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PAPER_DEEP),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(made)

    doc.build(story)
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")


# ---------------------------------------------------------------------------

def main():
    for data in DOCS:
        build_pdf(data)


if __name__ == "__main__":
    main()