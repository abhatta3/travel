"""Shared PDF renderer for sample and client itineraries.

Both `build_samples.py` (public examples) and `build_itinerary.py` (real
requests) use this module so every document has the same layout and typography.
"""

from __future__ import annotations

from datetime import date
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image as PILImage, ImageOps
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    CondPageBreak,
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

VENMO_URL = (
    "https://venmo.com/code?user_id=4754314761340858405"
    "&created=1797526530.517099&printed=1"
)
VENMO_QR = Path(__file__).resolve().parent.parent / "assets" / "img" / "qr-venmo-business.png"


def usd(value: int) -> str:
    return f"${value:,}"


# Request fields exactly as the client submitted them (keys match
# build_itinerary.parse_request). Every non-empty field is printed so the
# document shows the brief it was built from.
REQUEST_FIELDS = [
    ("name", "Name"),
    ("email", "Email"),
    ("destination", "Destination(s)"),
    ("travellers", "Travellers"),
    ("traveller_ages", "Traveller ages"),
    ("pace", "Pace"),
    ("budget", "Budget (USD)"),
    ("interests", "Interests"),
    ("must_see", "Must-see"),
    ("dietary", "Dietary preferences"),
    ("avoid", "Anything to avoid"),
    ("notes", "Anything else"),
]


def _display_date(value: str) -> str:
    value = (value or "").strip()
    try:
        d = date.fromisoformat(value)
    except ValueError:
        return value
    return f"{d.strftime('%b')} {d.day}, {d.year}"


def _display_value(value) -> str:
    if isinstance(value, (list, tuple)):
        value = ", ".join(str(v) for v in value)
    return " ".join(str(value or "").split())


def request_rows(request: dict) -> list[tuple[str, str]]:
    """Turn a parsed request (or sample request) into display table rows."""
    rows: list[tuple[str, str]] = []
    start = _display_date(str(request.get("travel_start") or ""))
    end = _display_date(str(request.get("travel_end") or ""))
    if start or end:
        rows.append(("Travel dates", " – ".join(x for x in (start, end) if x)))
    for key, label in REQUEST_FIELDS:
        value = _display_value(request.get(key))
        if value:
            rows.append((label, value))
    return rows


def add_request_details(story, request: dict, styles, sample: bool = False):
    """Front-of-document table with every detail the traveller submitted."""
    rows = request_rows(request)
    if not rows:
        return
    story.append(Spacer(1, 6))
    story.append(Paragraph("SAMPLE REQUEST" if sample else "YOUR REQUEST", styles["kicker"]))
    request_h2 = ParagraphStyle(
        "request_h2", parent=styles["h2"], spaceBefore=6, spaceAfter=3,
    )
    story.append(Paragraph(
        "The brief behind this sample" if sample else "The details you sent us",
        request_h2,
    ))
    note = (
        "Illustrative sample request. Every client itinerary starts with the details "
        "submitted in the request form; those details appear here."
        if sample else
        "These are the details you submitted with your request."
    )
    story.append(Paragraph(escape(note), styles["small"]))
    story.append(Spacer(1, 2))
    request_label = ParagraphStyle(
        "request_label", parent=styles["table_label"], fontSize=9, leading=11.8,
    )
    request_value = ParagraphStyle(
        "request_value", parent=styles["table_text"], fontSize=9, leading=11.8,
    )
    table = Table(
        [[Paragraph(escape(label), request_label),
          Paragraph(escape(value), request_value)] for label, value in rows],
        colWidths=[120, 384],
    )
    table.setStyle(TableStyle([
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [WHITE, PAPER]),
        ("BOX", (0, 0), (-1, -1), 0.6, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 9),
        ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(table)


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
        "table_text": ParagraphStyle(
            "table_text", fontName="Helvetica", fontSize=9.5, leading=12.5,
            textColor=INK,
        ),
        "caption": ParagraphStyle(
            "caption", fontName="Helvetica-Oblique", fontSize=8.2, leading=11,
            textColor=INK_FAINT, spaceBefore=4,
        ),
    }


def draw_cover(canvas, doc, data, images_dir: Path, sample: bool):
    width, height = LETTER
    canvas.saveState()
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, width, height, stroke=0, fill=1)

    cover_path = images_dir / data["cover"]
    img = ImageReader(str(cover_path))
    img_w, img_h = img.getSize()
    box_w, box_h = width, 340
    scale = max(box_w / img_w, box_h / img_h)
    draw_w, draw_h = img_w * scale, img_h * scale
    # Clip to the cover band: photos whose aspect ratio differs from the band
    # are scaled to cover it, and the overflow must be cropped — otherwise it
    # spills over the kicker/title below (seen with a 4:3 Dubai cover photo).
    canvas.saveState()
    clip = canvas.beginPath()
    clip.rect(0, height - box_h, box_w, box_h)
    canvas.clipPath(clip, stroke=0, fill=0)
    canvas.drawImage(
        str(cover_path), (box_w - draw_w) / 2, height - box_h + (box_h - draw_h) / 2,
        width=draw_w, height=draw_h, mask="auto",
    )
    canvas.restoreState()

    x = 54
    canvas.setFillColor(TERRACOTTA)
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.drawString(x, height - box_h - 32, data["kicker"].upper())

    canvas.setFillColor(INK)
    # Shrink long titles to fit the page instead of clipping at the edge.
    title_size = 31
    while title_size > 18 and pdfmetrics.stringWidth(
        data["title"], "Georgia-Bold", title_size
    ) > width - 108:
        title_size -= 1
    canvas.setFont("Georgia-Bold", title_size)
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
        for line in simpleSplit(value, "Helvetica", 9.4, 160)[:3]:
            canvas.drawString(cx, cy - 13, line)
            cy -= 11

    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.8)
    canvas.line(54, 104, width - 54, 104)

    right_note = "SAMPLE DOCUMENT  ·  PDF" if sample else data.get(
        "cover_note", "CUSTOM ITINERARY  ·  PDF"
    )
    canvas.setFillColor(INK)
    canvas.setFont("Georgia-Bold", 11)
    canvas.drawString(54, 82, "Bhattacharya – Custom Travel Itineraries")
    canvas.setFillColor(INK_FAINT)
    canvas.setFont("Helvetica-Bold", 7.2)
    canvas.drawString(54, 66, "AI-ASSISTED DRAFT  ·  REVIEWED BY A HUMAN TRAVEL PLANNER")
    canvas.drawRightString(width - 54, 82, data.get("email", "mmt@bhattacharyatravel.com"))
    canvas.drawRightString(width - 54, 66, right_note)
    canvas.restoreState()


def draw_body(canvas, doc, data, sample: bool):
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
    label = "SAMPLE ITINERARY" if sample else "CUSTOM ITINERARY"
    canvas.drawRightString(width - 54, height - 33, label + "  ·  " + data["title"].upper())

    canvas.setFillColor(INK_FAINT)
    canvas.setFont("Helvetica", 7.6)
    canvas.drawString(54, 29, data.get("email", "mmt@bhattacharyatravel.com"))
    canvas.setFont("Helvetica-Bold", 7.2)
    canvas.drawCentredString(width / 2, 29, "AI-ASSISTED DRAFT  ·  HUMAN-REVIEWED")
    canvas.setFont("Helvetica", 7.6)
    canvas.drawRightString(width - 54, 29, f"Page {doc.page}")
    canvas.restoreState()


def add_pdf_paragraph(story, text, style, bullet=False):
    story.append(Paragraph(escape(text), style, bulletText="•" if bullet else None))


def add_tip_invitation(story, styles):
    """Closing, optional Venmo tip invitation with a scannable QR code.

    Client itineraries only — public sample documents stay sales collateral.
    """
    story.append(Paragraph("SUPPORT THIS WORK", styles["kicker"]))
    story.append(Paragraph("If this plan helped, you can leave a tip", styles["h2"]))
    body = [
        Paragraph(
            "Custom itinerary planning is promotional free during launch. If this "
            "document made your trip easier, an optional tip via Venmo supports "
            "ongoing destination research and planning tools. It is never required, "
            "and nothing about your itinerary depends on it.",
            styles["body"],
        ),
        Spacer(1, 4),
        Paragraph(
            f'<a href="{escape(VENMO_URL)}" color="#a8441f"><b>Tip via Venmo — '
            "Bhattacharya – Custom Travel Itineraries</b></a>",
            styles["body_dark"],
        ),
    ]
    if VENMO_QR.exists():
        iw, ih = ImageReader(str(VENMO_QR)).getSize()
        qr_w = 96
        qr_h = qr_w * ih / iw
        qr_cell = [
            Image(str(VENMO_QR), width=qr_w, height=qr_h),
            Paragraph("Scan with your phone camera", styles["caption"]),
        ]
        content = Table([[body, qr_cell]], colWidths=[362, 132])
        content.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
    else:
        content = body
    box = Table([[content]], colWidths=[504])
    box.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PAPER_DEEP),
        ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    story.append(box)


def build_pdf(data, out_dir, images_dir, sample=False, request=None):
    """Render one itinerary dict to `<out_dir>/<slug>.pdf`.

    `request` is the parsed form submission (see build_itinerary.parse_request)
    or, for samples, an illustrative request stored in data["request"].
    """
    out_dir = Path(out_dir)
    images_dir = Path(images_dir)
    if request is None:
        request = data.get("request") or {}
    out_dir.mkdir(parents=True, exist_ok=True)

    styles = pdf_styles()
    path = out_dir / f"{data['slug']}.pdf"

    doc = BaseDocTemplate(
        str(path), pagesize=LETTER,
        leftMargin=54, rightMargin=54, topMargin=58, bottomMargin=54,
        title=data["title"], author="Bhattacharya – Custom Travel Itineraries",
        subject=("Sample custom travel itinerary" if sample else "Custom travel itinerary"),
        creator="Bhattacharya – Custom Travel Itineraries",
    )

    cover_frame = Frame(0, 0, LETTER[0], LETTER[1], id="cover",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    body_frame = Frame(54, 54, LETTER[0] - 108, LETTER[1] - 112, id="body",
                       leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame],
                     onPage=lambda c, d: draw_cover(c, d, data, images_dir, sample)),
        PageTemplate(id="body", frames=[body_frame],
                     onPage=lambda c, d: draw_body(c, d, data, sample)),
    ])

    story = [NextPageTemplate("body"), PageBreak()]

    story.append(Paragraph("THE BRIEF", styles["kicker"]))
    story.append(Paragraph(escape("What this trip is for"), styles["h1"]))
    add_pdf_paragraph(story, data["intro"], styles["body"])

    # Every detail the traveller submitted, up front before the plan.
    add_request_details(story, request, styles, sample=sample)

    # Assumptions. Keep the block together so one stray bullet never lands
    # alone on an otherwise empty page when a request has long free-text notes.
    assumptions_h2 = ParagraphStyle(
        "assumptions_h2", parent=styles["h2"], spaceBefore=10, spaceAfter=5,
    )
    assumption_bullet = ParagraphStyle(
        "assumption_bullet", parent=styles["bullet"], spaceAfter=2,
    )
    assumptions = [Paragraph("Planning assumptions", assumptions_h2)]
    for item in data["assumptions"]:
        assumptions.append(
            Paragraph(escape(item), assumption_bullet, bulletText="•")
        )
    story.append(KeepTogether(assumptions))

    # Days. Photos live in the visual index after the day-by-day plan so the
    # brief page never strands a photo-only page between the table and Day 1.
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

    # Route logic and visual index of every photo in the plan. With route
    # logic this starts a fresh page; without it, the gallery follows the last
    # day when there is room (or moves to a new page if there is not).
    if data.get("route_logic"):
        story.append(PageBreak())
    else:
        story.append(CondPageBreak(190))
    if data.get("route_logic"):
        story.append(Paragraph("ROUTE LOGIC", styles["kicker"]))
        story.append(Paragraph(escape("Why the trip runs in this order"), styles["h1"]))
        for item in data["route_logic"]:
            add_pdf_paragraph(story, item, styles["bullet"], bullet=True)
        story.append(Spacer(1, 14))
    if data.get("images"):
        story.append(Paragraph("PLACES IN THIS PLAN", styles["kicker"]))
        story.append(Paragraph(escape("A visual index"), styles["h1"]))
        story.append(Spacer(1, 4))
        # Uniform 3:2 thumbnails in a three-column grid. Cropping to a common
        # shape keeps rows aligned (a tall market photo no longer pushes one
        # lonely image onto a nearly empty final page).
        cols = 3
        cell_w, cell_h, gutter = 168, 107, 8
        rows = []
        images = data["images"]
        for i in range(0, len(images), cols):
            pair = images[i:i + cols]
            row = []
            for filename, caption in pair:
                img_path = images_dir / filename
                with PILImage.open(img_path) as src:
                    src = ImageOps.exif_transpose(src).convert("RGB")
                    fitted = ImageOps.fit(
                        src, (cell_w * 4, cell_h * 4), method=PILImage.LANCZOS
                    )
                buf = BytesIO()
                fitted.save(buf, format="JPEG", quality=88)
                buf.seek(0)
                row.append([
                    Image(buf, width=cell_w, height=cell_h),
                    Paragraph(escape(caption), styles["caption"]),
                ])
            while len(row) < cols:
                row.append([Spacer(1, 1), Paragraph("", styles["caption"])])
            rows.append(row)
        visual = Table(rows, colWidths=[cell_w + gutter] * cols)
        visual.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), gutter),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ]))
        story.append(visual)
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

        def add_links(heading, links):
            story.append(Paragraph(heading, styles["h3"]))
            for label, url in links:
                story.append(Paragraph(
                    f'<a href="{url}" color="#20291f">{label}</a>',
                    styles["bullet"], bulletText="•"
                ))

        if booking.get("hotels"):
            add_links("Hotels", booking["hotels"])
        if booking.get("flights"):
            add_links("Flights", booking["flights"])
        if booking.get("attractions"):
            add_links("Attractions & tickets", booking["attractions"])
        # Transport links live under booking.transport in client drafts, but
        # the original samples keep them at the top level — support both.
        transport = booking.get("transport") or data.get("transport") or {}
        if transport:
            if transport.get("metro"):
                add_links("Metro & buses", transport["metro"])
            if transport.get("trains"):
                add_links("Trains", transport["trains"])
            # Any extra transport groups (e.g. "passes") render the same way.
            for key, links in transport.items():
                if key in ("metro", "trains") or not links:
                    continue
                add_links(key.replace("_", " ").title(), links)

    story.append(Paragraph("Good to know", styles["h2"]))
    for item in data["notes"]:
        add_pdf_paragraph(story, item, styles["bullet"], bullet=True)

    credits = data.get("image_credits") or []
    if credits:
        story.append(Paragraph("Image credits", styles["h2"]))
        for credit in credits:
            title = str(credit.get("title", "")).replace("File:", "").replace("_", " ")
            artist = credit.get("artist") or "Wikimedia Commons contributor"
            licence = credit.get("license") or "see source"
            add_pdf_paragraph(
                story,
                f"{title} — {artist} ({licence}), via Wikimedia Commons.",
                styles["small"],
            )

    story.append(Spacer(1, 12))
    made = Table([[Paragraph(
        "<b>How this document was made.</b> Drafted with <font name=\"Georgia-Bold\">AI</font> assistance from the request "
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
    if not sample:
        story.append(Spacer(1, 12))
        add_tip_invitation(story, styles)

    doc.build(story)
    print(f"wrote {path} ({path.stat().st_size // 1024} KB)")
    return path
