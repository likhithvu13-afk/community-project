"""Build the Sustainable Energy Digital Twin deck in the DSCE 2nd-semester
Interdisciplinary Project presentation format.

Run: .venv\\Scripts\\python.exe presentation_assets\\build_college_deck.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "presentation_assets"
OUT = ROOT / "Sustainable_Energy_Digital_Twin_Presentation.pptx"

# ---------------------------------------------------------------- design tokens
NAVY = RGBColor(0x0F, 0x2B, 0x46)
NAVY_SOFT = RGBColor(0x1B, 0x3F, 0x63)
BLUE = RGBColor(0x15, 0x65, 0xC0)
BLUE_DARK = RGBColor(0x0B, 0x4F, 0x9E)
BLUE_PALE = RGBColor(0xE8, 0xF1, 0xFB)
TEAL = RGBColor(0x0E, 0x9F, 0x6E)
TEAL_PALE = RGBColor(0xE6, 0xF6, 0xF0)
AMBER = RGBColor(0xD9, 0x8A, 0x0B)
AMBER_PALE = RGBColor(0xFD, 0xF3, 0xDE)
RED = RGBColor(0xC0, 0x39, 0x2B)
RED_PALE = RGBColor(0xFB, 0xEA, 0xE8)
TEXT = RGBColor(0x1A, 0x2A, 0x3A)
MUTED = RGBColor(0x5B, 0x6B, 0x7C)
BORDER = RGBColor(0xD6, 0xE0, 0xEA)
BG = RGBColor(0xFF, 0xFF, 0xFF)
SOFT = RGBColor(0xF5, 0xF8, 0xFC)

FONT = "Segoe UI"
FONT_LIGHT = "Segoe UI Light"
MONO = "Consolas"

SW, SH = 13.333, 7.5
TOTAL = 12


# ---------------------------------------------------------------- primitives
def add_rect(slide, x, y, w, h, fill, line=None, radius=None, line_width=0.75):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(x), Inches(y), Inches(w), Inches(h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_width)
    if radius:
        shp.adjustments[0] = radius
    shp.shadow.inherit = False
    return shp


def add_text(
    slide,
    x,
    y,
    w,
    h,
    text,
    size=14,
    color=TEXT,
    bold=False,
    font=FONT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    line_spacing=1.0,
    italic=False,
    spacing_after=0,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    p.space_after = Pt(spacing_after)
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    return box


def add_bullets(
    slide,
    x,
    y,
    w,
    h,
    items,
    size=11.5,
    color=TEXT,
    gap=7,
    bullet_color=BLUE,
    line_spacing=1.12,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = line_spacing
        lead, rest = item if isinstance(item, tuple) else (None, item)
        r0 = p.add_run()
        r0.text = "▪  "
        r0.font.size = Pt(size)
        r0.font.color.rgb = bullet_color
        r0.font.name = FONT
        r0.font.bold = True
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = color
            r1.font.name = FONT
        r2 = p.add_run()
        r2.text = rest
        r2.font.size = Pt(size)
        r2.font.color.rgb = color
        r2.font.name = FONT
    return box


def add_picture_fit(slide, path, x, y, w, h, border=True):
    """Insert image scaled to fill the box, cropped centrally."""
    with Image.open(path) as im:
        iw, ih = im.size
    target = w / h
    source = iw / ih
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if source > target:  # crop left/right
        frac = (1 - target / source) / 2
        pic.crop_left = frac
        pic.crop_right = frac
    elif source < target:  # crop top/bottom
        frac = (1 - source / target) / 2
        pic.crop_top = frac
        pic.crop_bottom = frac
    if border:
        pic.line.color.rgb = BORDER
        pic.line.width = Pt(0.75)
    return pic


def add_logo(slide, x, y, w):
    path = ASSETS / "dsce_logo.jpeg"
    with Image.open(path) as im:
        iw, ih = im.size
    h = w * ih / iw
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    return h


# ---------------------------------------------------------------- page chrome
def add_header(slide, eyebrow, title, subtitle=None, number=1):
    add_rect(slide, 0, 0, SW, SH, BG)
    add_rect(slide, 0, 0, SW, 0.09, NAVY)
    add_rect(slide, 0.62, 0.52, 0.055, 0.9, BLUE)
    add_text(slide, 0.82, 0.46, 9.4, 0.24, eyebrow.upper(), size=9.5, color=BLUE, bold=True)
    add_text(slide, 0.82, 0.70, 10.3, 0.48, title, size=25, color=NAVY, bold=True)
    if subtitle:
        add_text(slide, 0.82, 1.22, 10.6, 0.3, subtitle, size=11, color=MUTED)
    add_logo(slide, 11.35, 0.42, 1.45)
    add_rect(slide, 0.62, 1.66, 12.09, 0.012, BORDER)
    add_rect(slide, 0.62, 7.03, 12.09, 0.012, BORDER)
    add_text(slide, 0.62, 7.12, 8.5, 0.2, "Sustainable Energy Digital Twin  ·  Interdisciplinary Project", size=8, color=MUTED)
    add_text(slide, 11.0, 7.12, 1.7, 0.2, f"{number:02d} / {TOTAL:02d}", size=8, color=MUTED, align=PP_ALIGN.RIGHT)


def add_kpi(slide, x, y, w, label, value, note, accent):
    add_rect(slide, x, y, w, 1.16, SOFT, BORDER, radius=0.07)
    add_rect(slide, x, y, 0.06, 1.16, accent, radius=0.5)
    add_text(slide, x + 0.2, y + 0.14, w - 0.3, 0.2, label.upper(), size=8, color=MUTED, bold=True)
    add_text(slide, x + 0.2, y + 0.4, w - 0.3, 0.4, value, size=20, color=accent, bold=True)
    add_text(slide, x + 0.2, y + 0.85, w - 0.3, 0.2, note, size=8, color=MUTED)


# ================================================================ slide 1
def slide_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(slide, 0, 0, SW, SH, BG)
    add_rect(slide, 0, 0, SW, 0.16, NAVY)
    add_rect(slide, 0, 7.34, SW, 0.16, NAVY)

    logo_w = 2.15
    with Image.open(ASSETS / "dsce_logo.jpeg") as im:
        logo_h = logo_w * im.size[1] / im.size[0]
    add_logo(slide, (SW - logo_w) / 2, 0.42, logo_w)

    add_text(
        slide, 0.8, 0.42 + logo_h + 0.16, SW - 1.6, 0.4,
        "DAYANANDA SAGAR COLLEGE OF ENGINEERING", size=19, color=NAVY, bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide, 0.8, 0.42 + logo_h + 0.54, SW - 1.6, 0.24,
        "(An Autonomous Institute affiliated to VTU)", size=10, color=MUTED,
        align=PP_ALIGN.CENTER, italic=True,
    )
    add_text(
        slide, 0.8, 0.42 + logo_h + 0.80, SW - 1.6, 0.26,
        "Department of Computer Science and Engineering", size=11.5, color=NAVY, bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide, 0.8, 0.42 + logo_h + 1.05, SW - 1.6, 0.24,
        "and Allied Departments", size=9.5, color=MUTED, align=PP_ALIGN.CENTER,
    )

    # Banner
    band_y = 2.62
    add_rect(slide, 2.35, band_y, SW - 4.7, 0.4, BLUE_PALE, radius=0.5)
    add_text(
        slide, 2.35, band_y, SW - 4.7, 0.4,
        "INTERDISCIPLINARY PROJECT BASED LEARNING PRESENTATION ON",
        size=9.5, color=BLUE_DARK, bold=True, align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )

    add_text(
        slide, 0.8, band_y + 0.55, SW - 1.6, 0.6,
        "Sustainable Energy Digital Twin", size=36, color=NAVY, bold=True,
        align=PP_ALIGN.CENTER,
    )
    add_text(
        slide, 1.6, band_y + 1.16, SW - 3.2, 0.55,
        "An AI-Powered Energy Monitoring and Optimisation System for Campus Buildings",
        size=13.5, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.1,
    )

    # By + guide
    y = 4.72
    add_rect(slide, 0.95, y, 5.45, 1.62, SOFT, BORDER, radius=0.06)
    add_text(slide, 1.2, y + 0.14, 4.9, 0.22, "BY", size=8.5, color=BLUE, bold=True)
    students = ["Likhith V U", "Keerthana S", "Deepika S M"]
    for i, name in enumerate(students):
        yy = y + 0.4 + i * 0.33
        add_text(slide, 1.2, yy, 2.55, 0.26, name, size=11.5, color=TEXT, bold=True)
        add_text(slide, 3.7, yy, 2.4, 0.26, "USN: ____________", size=8.5, color=MUTED)
    add_text(slide, 1.2, y + 1.4, 4.9, 0.18, "3rd Semester  ·  B.E. Computer Science and Engineering", size=8, color=MUTED)

    add_rect(slide, 6.85, y, 5.45, 1.62, SOFT, BORDER, radius=0.06)
    add_text(slide, 7.1, y + 0.14, 4.9, 0.22, "UNDER THE GUIDANCE OF", size=8.5, color=BLUE, bold=True)
    add_text(slide, 7.1, y + 0.44, 4.9, 0.3, "Prof. ____________________", size=13, color=TEXT, bold=True)
    add_text(slide, 7.1, y + 0.78, 4.9, 0.26, "Designation: ____________________", size=10, color=MUTED)
    add_text(slide, 7.1, y + 1.08, 4.9, 0.26, "Department of Computer Science and Engineering", size=9, color=MUTED)
    add_text(slide, 7.1, y + 1.38, 4.9, 0.18, "Dayananda Sagar College of Engineering, Bengaluru", size=8, color=MUTED)

    add_text(
        slide, 0.8, 6.62, SW - 1.6, 0.24,
        "Academic Year 2026–27   ·   Bengaluru", size=8.5, color=MUTED, align=PP_ALIGN.CENTER,
    )
    return slide


# ================================================================ slide 2
def slide_agenda(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Contents", "Agenda", "Five sections — from the campus energy problem to a validated prototype.", 2)

    items = [
        ("01", "Introduction", "Context, motivation and project objectives", BLUE),
        ("02", "Problem Identification", "Where campus energy data and decisions break down", AMBER),
        ("03", "Methodology & Proposed System", "Pipeline, flow diagram and system architecture", TEAL),
        ("04", "Results & Impact", "Sample-day findings, savings and future scope", NAVY_SOFT),
        ("05", "References", "Standards, literature and technical documentation", MUTED),
    ]
    for i, (num, title, desc, accent) in enumerate(items):
        wide = i == 4
        x = 0.62 if wide else 0.62 + (i % 2) * 6.18
        y = 1.92 + (i // 2) * 1.55
        w = 12.09 if wide else 5.9
        add_rect(slide, x, y, w, 1.3, SOFT, BORDER, radius=0.06)
        add_rect(slide, x, y, 0.07, 1.3, accent, radius=0.5)
        add_text(slide, x + 0.28, y + 0.22, 0.75, 0.5, num, size=24, color=accent, bold=True, font=FONT_LIGHT)
        add_text(slide, x + 1.1, y + 0.24, w - 1.4, 0.32, title, size=14.5, color=NAVY, bold=True)
        add_text(slide, x + 1.1, y + 0.63, w - 1.4, 0.45, desc, size=9.5, color=MUTED, line_spacing=1.1)
    return slide


# ================================================================ slide 3
def slide_intro(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "01  ·  Introduction",
        "Making campus energy use visible, explainable and actionable",
        "A digital twin turns raw meter exports into a live, simulated picture of each building zone.",
        3,
    )

    add_rect(slide, 0.62, 1.86, 12.09, 0.86, BLUE_PALE, radius=0.05)
    add_text(
        slide, 0.9, 1.98, 11.55, 0.62,
        "Campus buildings generate continuous energy data, yet most of it is reviewed only when the bill arrives. "
        "The project closes that gap with a single application that ingests telemetry, maintains a stateful twin of every zone, "
        "detects avoidable waste, and recommends safe, human-approved actions.",
        size=11, color=NAVY, line_spacing=1.18,
    )

    add_text(slide, 0.62, 2.98, 5.6, 0.26, "WHAT THE SYSTEM DELIVERS", size=9, color=BLUE, bold=True)
    add_bullets(
        slide, 0.62, 3.3, 5.85, 2.3,
        [
            ("Unified ingestion", "— CSV, Excel and JSON exports in one upload."),
            ("Zone-level twin", "— OFF / IDLE / ACTIVE state for every asset."),
            ("Waste detection", "— excess kWh during zero-occupancy intervals."),
            ("Carbon and cost", "— every reading converted into kg CO₂e and ₹."),
            ("Decision support", "— what-if simulation and an audit-ready report."),
        ],
        size=10.5, gap=8,
    )

    add_text(slide, 6.85, 2.98, 5.6, 0.26, "PROJECT OBJECTIVES", size=9, color=TEAL, bold=True)
    objectives = [
        ("01", "Build a deterministic energy twin", "Reproducible baselines, thresholds and waste logic."),
        ("02", "Automate analysis", "Remove manual spreadsheet mapping and reporting."),
        ("03", "Keep AI safe", "Whitelisted actions, schema validation, human approval."),
        ("04", "Quantify impact", "Express waste in kWh, CO₂e and avoidable cost."),
    ]
    for i, (num, title, body) in enumerate(objectives):
        y = 3.3 + i * 0.63
        add_rect(slide, 6.85, y, 5.86, 0.56, SOFT, BORDER, radius=0.06)
        add_text(slide, 7.02, y + 0.13, 0.4, 0.3, num, size=10.5, color=TEAL, bold=True)
        add_text(slide, 7.45, y + 0.06, 5.05, 0.22, title, size=9.8, color=TEXT, bold=True)
        add_text(slide, 7.45, y + 0.29, 5.05, 0.22, body, size=8, color=MUTED)

    add_rect(slide, 0.62, 5.92, 12.09, 0.82, NAVY, radius=0.05)
    stats = [("1,149", "valid readings"), ("4", "instrumented assets"), ("24 h", "at 5-min intervals"), ("4", "operating zones")]
    for i, (value, label) in enumerate(stats):
        x = 0.95 + i * 3.0
        add_text(slide, x, 6.05, 1.35, 0.34, value, size=17, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
        add_text(slide, x, 6.42, 2.4, 0.2, label, size=8.5, color=RGBColor(0xB8, 0xC9, 0xDB))
    return slide


# ================================================================ slide 4
def slide_problem(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "02  ·  Problem Identification",
        "Energy waste is invisible until it is measured",
        "Buildings produce plenty of telemetry. Turning it into timely, trustworthy action is the hard part.",
        4,
    )

    cards = [
        ("01", "After-hours waste", "Equipment stays powered while occupancy is zero. The waste is real, but nobody sees it until the bill arrives.", AMBER, AMBER_PALE),
        ("02", "Fragmented telemetry", "CSV, Excel and JSON exports arrive with different columns, asset names and zone labels. Manual mapping does not scale.", BLUE, BLUE_PALE),
        ("03", "Manual carbon reporting", "Sustainability metrics are rebuilt by hand, late, and without an audit trail from reading to recommendation.", TEAL, TEAL_PALE),
    ]
    for i, (num, title, body, accent, pale) in enumerate(cards):
        x = 0.62 + i * 4.11
        add_rect(slide, x, 1.9, 3.85, 2.42, BG, BORDER, radius=0.06)
        add_rect(slide, x, 1.9, 3.85, 0.07, accent, radius=0.5)
        add_rect(slide, x + 0.26, 2.14, 0.46, 0.46, pale, radius=0.5)
        add_text(slide, x + 0.26, 2.14, 0.46, 0.46, num, size=10, color=accent, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 0.26, 2.74, 3.35, 0.3, title, size=14, color=NAVY, bold=True)
        add_text(slide, x + 0.26, 3.1, 3.32, 1.05, body, size=9.6, color=MUTED, line_spacing=1.18)

    add_text(slide, 0.62, 4.5, 5.5, 0.24, "PROBLEM STATEMENT", size=9, color=BLUE, bold=True)
    add_rect(slide, 0.62, 4.8, 12.09, 0.76, SOFT, BORDER, radius=0.05)
    add_rect(slide, 0.62, 4.8, 0.07, 0.76, RED, radius=0.5)
    add_text(
        slide, 0.9, 4.93, 11.6, 0.52,
        "How can a campus continuously convert heterogeneous energy telemetry into a trustworthy, zone-level view of waste — "
        "and recommend actions that are safe, explainable and approved by a human?",
        size=11, color=NAVY, line_spacing=1.14,
    )

    add_text(slide, 0.62, 5.78, 5.5, 0.24, "SIGNALS FROM THE SAMPLE DAY", size=9, color=AMBER, bold=True)
    evidence = [
        ("9.05 kWh", "excess energy while unoccupied", AMBER),
        ("₹72.37", "avoidable cost in one day", RED),
        ("33.59 kg", "CO₂e for a single building day", TEAL),
    ]
    for i, (value, label, accent) in enumerate(evidence):
        x = 0.62 + i * 4.11
        add_rect(slide, x, 6.08, 3.85, 0.66, BG, BORDER, radius=0.06)
        add_text(slide, x + 0.2, 6.18, 1.5, 0.3, value, size=14, color=accent, bold=True)
        add_text(slide, x + 1.75, 6.2, 1.95, 0.4, label, size=8.2, color=MUTED, line_spacing=1.05)
    return slide


# ================================================================ slide 6
def slide_flow(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "03  ·  Methodology & Proposed System",
        "One upload. Four zones. Actionable intelligence.",
        "A five-stage pipeline keeps the energy logic deterministic, auditable and independent of the interface.",
        5,
    )

    steps = [
        ("01", "Ingest", ["CSV / Excel / JSON", "Auto delimiter + encoding", "No manual mapping"], BLUE),
        ("02", "Standardise", ["Column aliasing", "Timestamp parsing", "Zone resolution + cleaning"], TEAL),
        ("03", "Simulate", ["OFF / IDLE / ACTIVE twin", "Median baseline + 3× guard", "kWh integration"], NAVY_SOFT),
        ("04", "Analyse", ["P95 / P99 thresholds", "Zero-occupancy excess", "CO₂e + cost models"], AMBER),
        ("05", "Act", ["Whitelisted actions", "What-if simulation", "Human approval + report"], BLUE_DARK),
    ]
    card_w = 2.28
    gap = 0.2
    start_x = 0.62
    y = 1.9
    for i, (num, title, bullets, accent) in enumerate(steps):
        x = start_x + i * (card_w + gap)
        add_rect(slide, x, y, card_w, 2.5, BG, BORDER, radius=0.06)
        add_rect(slide, x, y, card_w, 0.07, accent, radius=0.5)
        add_rect(slide, x + 0.18, y + 0.22, 0.4, 0.4, accent, radius=0.5)
        add_text(slide, x + 0.18, y + 0.22, 0.4, 0.4, num, size=8.5, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 0.18, y + 0.74, card_w - 0.36, 0.28, title, size=13, color=NAVY, bold=True)
        for j, b in enumerate(bullets):
            add_text(slide, x + 0.18, y + 1.12 + j * 0.4, card_w - 0.32, 0.36, b, size=8.1, color=MUTED, line_spacing=1.05)
        if i < len(steps) - 1:
            arrow = slide.shapes.add_shape(
                MSO_SHAPE.RIGHT_ARROW, Inches(x + card_w + 0.02), Inches(y + 1.05), Inches(0.16), Inches(0.28)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = RGBColor(0xB8, 0xC9, 0xDB)
            arrow.line.fill.background()
            arrow.shadow.inherit = False

    # Feedback loop
    add_rect(slide, 0.62, 4.62, 12.09, 0.42, BLUE_PALE, radius=0.5)
    add_text(
        slide, 0.9, 4.62, 11.5, 0.42,
        "Every approved action is logged and fed back into the twin → the next analysis starts from a verified state.",
        size=9, color=BLUE_DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE,
    )

    add_text(slide, 0.62, 5.2, 6.0, 0.24, "DESIGN PRINCIPLES", size=9, color=TEAL, bold=True)
    pillars = [
        ("Deterministic core", "Same input always produces the same kWh, baseline and alert."),
        ("Thin interface", "Streamlit only renders results; business logic stays in core/."),
        ("Explainable AI", "The model ranks pre-approved actions — it cannot invent one."),
    ]
    for i, (title, body) in enumerate(pillars):
        x = 0.62 + i * 4.11
        add_rect(slide, x, 5.5, 3.85, 1.16, SOFT, BORDER, radius=0.06)
        add_text(slide, x + 0.2, 5.64, 3.45, 0.26, title, size=10.5, color=NAVY, bold=True)
        add_text(slide, x + 0.2, 5.94, 3.45, 0.6, body, size=8.5, color=MUTED, line_spacing=1.12)
    return slide


# ================================================================ slide 7
def slide_architecture(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "03  ·  System Architecture",
        "From raw telemetry to an approved action",
        "A small, layered Python codebase keeps the UI thin and the energy logic auditable.",
        6,
    )

    layers = [
        ("EXPERIENCE", BLUE, [("Streamlit UI", "Dashboard + tabs"), ("Upload & analysis", "One-file workflow"), ("AI insights", "Alert → action"), ("What-if", "Scenario sandbox"), ("Reporting", "Executive audit")]),
        ("CORE LOGIC", TEAL, [("core/ingest.py", "Format + mapping"), ("core/energy.py", "Baselines + kWh"), ("core/twin.py", "State + waste alerts"), ("core/actions.py", "Candidate actions"), ("core/config.py", "Zone thresholds")]),
        ("AI + SAFETY", AMBER, [("Gemini 2.5 Flash", "Optional reasoning"), ("Pydantic schema", "Strict validation"), ("Action whitelist", "No invented actions"), ("Deterministic fallback", "Always available"), ("Human approval", "Mandatory gate")]),
        ("DATA", MUTED, [("CSV", "Auto-detected"), ("Excel", "XLSX / XLSM"), ("JSON", "Records / columns"), ("Sample export", "1,149 readings"), ("Export", "CSV + report")]),
    ]

    y = 1.88
    for label, accent, boxes in layers:
        add_text(slide, 0.62, y + 0.36, 1.0, 0.22, label, size=7.5, color=accent, bold=True)
        add_rect(slide, 0.62, y + 0.6, 0.9, 0.03, accent)
        n = len(boxes)
        available = 10.95
        gap = 0.13
        bw = (available - gap * (n - 1)) / n
        for i, (title, detail) in enumerate(boxes):
            x = 1.78 + i * (bw + gap)
            add_rect(slide, x, y, bw, 1.0, SOFT, BORDER, radius=0.06)
            add_text(slide, x + 0.13, y + 0.15, bw - 0.26, 0.3, title, size=8.9, color=NAVY, bold=True, line_spacing=0.95)
            add_text(slide, x + 0.13, y + 0.48, bw - 0.26, 0.42, detail, size=7.5, color=MUTED, line_spacing=1.05)
        y += 1.16

    add_rect(slide, 0.62, 6.5, 12.09, 0.36, BLUE_PALE, radius=0.5)
    add_text(
        slide, 0.9, 6.5, 11.5, 0.36,
        "Data flows upward; approvals flow downward. No layer bypasses the deterministic twin.",
        size=8.8, color=BLUE_DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


# ================================================================ slide 8
def slide_zones(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "03  ·  Digital Twin Logic",
        "Four zones, four different operating envelopes",
        "A single threshold for every asset would either miss real waste or flood operators with false alerts.",
        7,
    )

    rows = [
        ("HVAC Unit 01", "Continuous", "4,300 W", "5,000 W", "3.84 kWh", BLUE),
        ("Lighting Zone 3B", "Stable", "820 W", "835 W", "0.88 kWh", TEAL),
        ("Computer Cluster 1", "Bursty", "1,245 W", "1,260 W", "1.32 kWh", AMBER),
        ("Printer Zone 1", "Spiky", "150 W", "400 W", "0.094 kWh", RED),
    ]
    headers = ["ZONE / ASSET", "LOAD PROFILE", "WARNING", "CRITICAL", "HOURLY LIMIT"]
    widths = [2.55, 1.6, 1.35, 1.35, 1.55]
    x0, y0 = 0.62, 1.88
    total_w = sum(widths)

    add_rect(slide, x0, y0, total_w, 0.44, NAVY, radius=0.05)
    x = x0
    for header, w in zip(headers, widths):
        add_text(slide, x + 0.16, y0 + 0.12, w - 0.22, 0.22, header, size=7.5, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
        x += w

    for r, (zone, profile, warning, critical, limit, accent) in enumerate(rows):
        y = y0 + 0.44 + r * 0.72
        add_rect(slide, x0, y, total_w, 0.66, BG if r % 2 == 0 else SOFT, BORDER, radius=0.03)
        add_rect(slide, x0, y, 0.06, 0.66, accent, radius=0.5)
        x = x0
        values = [zone, profile, warning, critical, limit]
        for i, (value, w) in enumerate(zip(values, widths)):
            if i == 0:
                add_text(slide, x + 0.2, y + 0.2, w - 0.25, 0.26, value, size=9.8, color=NAVY, bold=True)
            else:
                add_text(slide, x + 0.16, y + 0.21, w - 0.22, 0.24, value, size=8.8, color=MUTED, bold=(i == 4), font=MONO if i >= 2 else FONT)
            x += w

    add_rect(slide, 9.05, 1.88, 3.66, 3.54, SOFT, BORDER, radius=0.05)
    add_text(slide, 9.28, 2.04, 3.2, 0.24, "TWIN STATES", size=8.5, color=BLUE, bold=True)
    states = [
        ("OFF", "No power draw, or unoccupied with zero load", MUTED),
        ("IDLE", "Within the learned baseline band", TEAL),
        ("ACTIVE", "Above baseline — candidate for waste review", AMBER),
    ]
    for i, (state, desc, accent) in enumerate(states):
        y = 2.38 + i * 0.72
        add_rect(slide, 9.28, y, 0.9, 0.28, accent, radius=0.5)
        add_text(slide, 9.28, y, 0.9, 0.28, state, size=7.5, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, 10.3, y - 0.02, 2.2, 0.5, desc, size=8.2, color=MUTED, line_spacing=1.08)
    add_rect(slide, 9.28, 4.62, 3.18, 0.56, BLUE_PALE, radius=0.08)
    add_text(slide, 9.44, 4.66, 2.9, 0.48, "Uploaded files derive P95 / P99 thresholds per zone.", size=8, color=BLUE_DARK, line_spacing=1.06, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, 0.62, 5.7, 12.09, 1.04, SOFT, BORDER, radius=0.05)
    add_text(slide, 0.9, 5.84, 3.0, 0.24, "BASELINE & WASTE LOGIC", size=8.5, color=TEAL, bold=True)
    add_text(
        slide, 0.9, 6.12, 11.5, 0.5,
        "Baseline = median of 08:00–18:00 readings, protected by a 3× outlier guard. Excess energy = consumption during zero-occupancy "
        "intervals. Cost and carbon are derived from ₹8.00/kWh and 0.42 kg CO₂e/kWh, so every alert carries a rupee and emission value.",
        size=8.8, color=MUTED, line_spacing=1.16,
    )
    return slide


# ================================================================ slide 9
def slide_ai(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "03  ·  Guardrailed AI",
        "AI recommends. The rules decide. A human approves.",
        "The language model adds explanation and ranking — never unchecked control.",
        8,
    )

    steps = [
        ("01", "Detect alert", "Rule-based twin flags excess or threshold breach."),
        ("02", "Build candidates", "Deterministic, pre-approved actions for the zone type."),
        ("03", "Rank & explain", "Gemini selects and justifies from the shortlist only."),
        ("04", "Validate schema", "Pydantic rejects malformed or unknown actions."),
        ("05", "Human approve", "Operator accepts, edits or rejects; decision is logged."),
    ]
    for i, (num, title, body) in enumerate(steps):
        x = 0.62 + i * 2.47
        add_rect(slide, x, 1.9, 2.28, 1.86, BG, BORDER, radius=0.06)
        add_rect(slide, x + 0.2, 2.06, 0.42, 0.42, BLUE_PALE, radius=0.5)
        add_text(slide, x + 0.2, 2.06, 0.42, 0.42, num, size=8.5, color=BLUE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 0.2, 2.58, 1.9, 0.26, title, size=10.5, color=NAVY, bold=True)
        add_text(slide, x + 0.2, 2.9, 1.9, 0.72, body, size=8.2, color=MUTED, line_spacing=1.1)
        if i < len(steps) - 1:
            add_text(slide, x + 2.28, 2.62, 0.19, 0.3, "›", size=20, color=RGBColor(0xB8, 0xC9, 0xDB), bold=True, align=PP_ALIGN.CENTER)

    add_text(slide, 0.62, 4.06, 6.0, 0.24, "HARD SAFETY GUARDRAILS", size=9, color=RED, bold=True)
    guards = [
        ("HVAC shutdown is forbidden", "Minimum ventilation is a safety policy, not a model preference."),
        ("No invented actions", "Only whitelisted actions in core/actions.py can be returned."),
        ("Deterministic fallback", "If the model is unavailable, rules still produce a valid plan."),
        ("Full audit trail", "Every recommendation, approval and outcome is recorded."),
    ]
    for i, (title, body) in enumerate(guards):
        col = i % 2
        row = i // 2
        x = 0.62 + col * 6.11
        y = 4.36 + row * 0.82
        add_rect(slide, x, y, 5.95, 0.72, RED_PALE if i == 0 else SOFT, BORDER, radius=0.06)
        add_text(slide, x + 0.2, y + 0.1, 5.55, 0.24, title, size=9.5, color=NAVY, bold=True)
        add_text(slide, x + 0.2, y + 0.36, 5.55, 0.3, body, size=8.2, color=MUTED)

    add_rect(slide, 0.62, 6.24, 12.09, 0.5, NAVY, radius=0.05)
    add_text(
        slide, 0.9, 6.24, 11.5, 0.5,
        "Automation is earned, not assumed: low-risk actions can be auto-approved later; HVAC and safety-critical loads stay human-gated.",
        size=8.8, color=RGBColor(0xFF, 0xFF, 0xFF), anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


# ================================================================ slide 10
def slide_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "04  ·  Results & Impact",
        "What the sample day reveals",
        "One day of five-minute telemetry across four zones — enough to expose a clear, actionable waste pattern.",
        9,
    )

    kpis = [
        ("Total consumption", "79.97 kWh", "4 zones · 24 hours", BLUE),
        ("Excess energy", "9.05 kWh", "zero-occupancy intervals", AMBER),
        ("Carbon footprint", "33.59 kg CO₂e", "at 0.42 kg/kWh", TEAL),
        ("Avoidable cost", "₹72.37", "at ₹8.00/kWh", RED),
    ]
    for i, (label, value, note, accent) in enumerate(kpis):
        add_kpi(slide, 0.62 + i * 3.06, 1.86, 2.92, label, value, note, accent)

    # Screenshot
    add_rect(slide, 0.62, 3.24, 6.0, 3.62, SOFT, BORDER, radius=0.05)
    add_picture_fit(slide, ASSETS / "dashboard.png", 0.76, 3.38, 5.72, 3.2, border=False)
    add_text(slide, 0.78, 6.63, 5.7, 0.16, "Streamlit dashboard — live twin states, alerts and zone KPIs.", size=6.8, color=MUTED, italic=True)

    # Insights
    add_rect(slide, 6.8, 3.24, 5.91, 3.62, SOFT, BORDER, radius=0.05)
    add_text(slide, 7.02, 3.4, 5.4, 0.24, "WHAT STANDS OUT", size=8.5, color=AMBER, bold=True)
    insights = [
        ("HVAC", "57% of consumption", "45.5 of 79.97 kWh", BLUE),
        ("Lighting", "88% of excess waste", "7.93 of 9.05 kWh", AMBER),
        ("Avoidable cost", "₹72.37", "in a single day", RED),
        ("Carbon", "33.59 kg CO₂e", "one building day", TEAL),
    ]
    for i, (label, value, note, accent) in enumerate(insights):
        x = 7.02 + (i % 2) * 2.72
        y = 3.72 + (i // 2) * 0.94
        add_rect(slide, x, y, 2.55, 0.84, BG, BORDER, radius=0.06)
        add_rect(slide, x, y, 0.05, 0.84, accent, radius=0.5)
        add_text(slide, x + 0.16, y + 0.1, 2.25, 0.2, label.upper(), size=7, color=MUTED, bold=True)
        add_text(slide, x + 0.16, y + 0.3, 2.25, 0.26, value, size=11, color=accent, bold=True)
        add_text(slide, x + 0.16, y + 0.58, 2.25, 0.2, note, size=7.5, color=MUTED)

    add_rect(slide, 7.02, 5.7, 5.47, 0.66, TEAL_PALE, TEAL, radius=0.08, line_width=0.7)
    add_text(slide, 7.2, 5.76, 5.1, 0.54, "Priority: automate after-hours lighting shutdown first.", size=9, color=TEAL, bold=True, line_spacing=1.08, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, 7.02, 6.46, 5.4, 0.2, "Excess is occupancy-based; threshold status is reported separately in the upload analysis.", size=7, color=MUTED)
    return slide


# ================================================================ slide 11
def slide_conclusion(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "04  ·  Conclusion",
        "A working prototype, ready for the next campus",
        "The sample proves the pipeline end to end; the architecture is designed to scale beyond one building.",
        10,
    )

    add_text(slide, 0.62, 1.9, 5.9, 0.26, "WHAT WE DELIVERED", size=9, color=TEAL, bold=True)
    add_bullets(
        slide, 0.62, 2.24, 5.95, 2.2,
        [
            ("End-to-end application", "— upload, twin simulation, analysis, AI insight, report."),
            ("Auditable numbers", "— deterministic baselines and per-zone thresholds."),
            ("Safe automation", "— whitelist, schema validation and human approval."),
            ("Quantified waste", "— 9.05 kWh, 33.59 kg CO₂e and ₹72.37 in one day."),
        ],
        size=10.2, gap=9,
    )

    add_text(slide, 6.85, 1.9, 5.9, 0.26, "FUTURE SCOPE", size=9, color=BLUE, bold=True)
    futures = [
        ("Live IoT ingestion", "MQTT / smart-meter streams instead of file uploads."),
        ("Multi-building twin", "Portfolio view across departments and campuses."),
        ("Forecasting", "Demand and carbon forecasts for the next 24 hours."),
        ("Earned automation", "Auto-approve low-risk actions with a full audit trail."),
        ("Sustainability reporting", "Direct export to institutional ESG reports."),
    ]
    for i, (title, body) in enumerate(futures):
        y = 2.24 + i * 0.7
        add_rect(slide, 6.85, y, 5.86, 0.6, SOFT, BORDER, radius=0.06)
        add_text(slide, 7.02, y + 0.09, 5.5, 0.24, title, size=9.5, color=NAVY, bold=True)
        add_text(slide, 7.02, y + 0.32, 5.5, 0.24, body, size=8.2, color=MUTED)

    add_rect(slide, 0.62, 3.85, 5.95, 1.55, BLUE_PALE, radius=0.05)
    add_text(slide, 0.88, 4.0, 5.45, 0.26, "PROJECT OUTCOME", size=8.5, color=BLUE, bold=True)
    add_text(slide, 0.88, 4.3, 5.45, 0.78, "“From a raw meter export to an approved, costed and auditable energy action — in one upload.”", size=12.5, color=NAVY, bold=True, line_spacing=1.14)
    add_text(slide, 0.88, 5.12, 5.45, 0.2, "Prototype validated on the bundled 24-hour sample.", size=7.8, color=MUTED, italic=True)

    add_rect(slide, 0.62, 5.55, 5.95, 1.05, SOFT, BORDER, radius=0.05)
    add_text(slide, 0.88, 5.68, 5.45, 0.22, "LIMITATIONS & ASSUMPTIONS", size=8, color=MUTED, bold=True)
    add_text(slide, 0.88, 5.94, 5.45, 0.58, "One zone and one day limit generalisation. Tariff and carbon factors are configurable inputs, not live feeds. The LLM is optional; the rule-based fallback remains authoritative.", size=8.2, color=MUTED, line_spacing=1.12)
    return slide


# ================================================================ slide 12
def slide_refs(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "05  ·  References",
        "References",
        "Standards, peer-reviewed work and technical documentation used in the project.",
        11,
    )

    refs = [
        ("1", "Grieves, M., & Vickers, J. (2017). Digital Twin: Mitigating Unpredictable, Undesirable Emergent Behavior in Complex Systems. In Transdisciplinary Perspectives on Complex Systems (pp. 85–113). Springer."),
        ("2", "Tao, F., Zhang, H., Liu, A., & Nee, A. Y. C. (2019). Digital Twin in Industry: State-of-the-Art. IEEE Transactions on Industrial Informatics, 15(4), 2405–2415."),
        ("3", "Madni, A. M., Madni, C. C., & Lucero, S. D. (2019). Leveraging Digital Twin Technology in Model-Based Systems Engineering. Systems, 7(1), 7."),
        ("4", "Google. (2025). Gemini API documentation. https://ai.google.dev/gemini-api/docs"),
        ("5", "Streamlit. (2025). Streamlit documentation. https://docs.streamlit.io"),
        ("6", "Pydantic. (2025). Pydantic documentation. https://docs.pydantic.dev"),
        ("7", "Central Electricity Authority. (2023). CO₂ Baseline Database for the Indian Power Sector — User Guide. Ministry of Power, Government of India."),
    ]
    for i, (num, ref) in enumerate(refs):
        col = i % 2
        row = i // 2
        x = 0.62 + col * 6.11
        y = 1.9 + row * 1.0
        add_rect(slide, x, y, 5.95, 0.86, SOFT, BORDER, radius=0.05)
        add_text(slide, x + 0.2, y + 0.13, 0.3, 0.24, num + ".", size=9.5, color=BLUE, bold=True)
        add_text(slide, x + 0.5, y + 0.11, 5.28, 0.68, ref, size=8.6, color=TEXT, line_spacing=1.14)

    add_rect(slide, 0.62, 6.5, 12.09, 0.34, BLUE_PALE, radius=0.5)
    add_text(
        slide, 0.9, 6.5, 11.5, 0.34,
        "Project repository: github.com/likhithvu13-afk/community-project",
        size=8.5, color=BLUE_DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


# ================================================================ slide 13
def slide_thanks(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(slide, 0, 0, SW, SH, NAVY)
    add_rect(slide, -1.8, -2.2, 5.6, 5.6, NAVY_SOFT, radius=0.5)
    add_rect(slide, 10.2, 4.6, 5.0, 5.0, NAVY_SOFT, radius=0.5)
    add_rect(slide, 0, 0, SW, 0.12, BLUE)
    add_rect(slide, 0, SH - 0.12, SW, 0.12, BLUE)

    add_rect(slide, (SW - 2.55) / 2, 0.55, 2.55, 1.0, BG, radius=0.06)
    add_logo(slide, (SW - 1.75) / 2, 0.72, 1.75)

    add_text(slide, 0.8, 1.92, SW - 1.6, 0.8, "Thank You", size=48, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 1.4, 2.82, SW - 2.8, 0.4, "Questions & Discussion", size=15, color=RGBColor(0xB8, 0xC9, 0xDB), align=PP_ALIGN.CENTER)
    add_rect(slide, (SW - 1.6) / 2, 3.4, 1.6, 0.035, TEAL)

    add_text(slide, 0.8, 3.82, SW - 1.6, 0.26, "SUSTAINABLE ENERGY DIGITAL TWIN", size=9, color=RGBColor(0x8F, 0xB2, 0xD1), bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 0.8, 4.12, SW - 1.6, 0.34, "Likhith V U   ·   Keerthana S   ·   Deepika S M", size=13, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, 0.8, 4.5, SW - 1.6, 0.26, "Department of Computer Science and Engineering", size=9.5, color=RGBColor(0xB8, 0xC9, 0xDB), align=PP_ALIGN.CENTER)
    add_text(slide, 0.8, 4.78, SW - 1.6, 0.26, "Dayananda Sagar College of Engineering, Bengaluru", size=9.5, color=RGBColor(0xB8, 0xC9, 0xDB), align=PP_ALIGN.CENTER)

    add_text(slide, 0.8, 6.55, SW - 1.6, 0.24, "Under the guidance of Prof. ____________________", size=8.5, color=RGBColor(0x8F, 0xB2, 0xD1), align=PP_ALIGN.CENTER)
    add_text(slide, 0.8, 6.82, SW - 1.6, 0.22, "Academic Year 2026–27", size=8, color=RGBColor(0x8F, 0xB2, 0xD1), align=PP_ALIGN.CENTER)
    return slide


# ================================================================ build
def main():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_title(prs)
    slide_agenda(prs)
    slide_intro(prs)
    slide_problem(prs)
    slide_flow(prs)
    slide_architecture(prs)
    slide_zones(prs)
    slide_ai(prs)
    slide_results(prs)
    slide_conclusion(prs)
    slide_refs(prs)
    slide_thanks(prs)

    prs.core_properties.title = "Sustainable Energy Digital Twin"
    prs.core_properties.subject = "Interdisciplinary Project Based Learning Presentation"
    prs.core_properties.author = "Likhith V U, Keerthana S, Deepika S M"
    prs.save(OUT)
    print(f"Saved {OUT} with {len(prs.slides)} slides")


if __name__ == "__main__":
    main()
