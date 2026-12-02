"""Build the Sustainable Energy Digital Twin PowerPoint deck.

Run: .venv\\Scripts\\python.exe presentation_assets\\build_deck.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "presentation_assets"
OUT = ROOT / "Sustainable_Energy_Digital_Twin.pptx"

# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------
BG = RGBColor(0x0B, 0x11, 0x17)
BG_DEEP = RGBColor(0x08, 0x0D, 0x12)
CARD = RGBColor(0x14, 0x21, 0x2A)
CARD_ALT = RGBColor(0x0F, 0x1B, 0x23)
GREEN = RGBColor(0x00, 0xD6, 0x8F)
GREEN_DARK = RGBColor(0x0C, 0x2A, 0x24)
CYAN = RGBColor(0x00, 0xB8, 0xD9)
AMBER = RGBColor(0xFF, 0xB5, 0x47)
RED = RGBColor(0xFF, 0x52, 0x63)
TEXT = RGBColor(0xF2, 0xF7, 0xF5)
MUTED = RGBColor(0x91, 0xA3, 0x9E)
BORDER = RGBColor(0x24, 0x34, 0x3D)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Segoe UI"
MONO = "Consolas"

TOTAL_SLIDES = 15
SW, SH = 13.333, 7.5


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------
def rgb(hex_value: str) -> RGBColor:
    value = hex_value.lstrip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def set_bg(slide, color: RGBColor = BG) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(SW), Inches(SH))
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False


def add_rect(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill: RGBColor,
    line: RGBColor | None = None,
    radius: float | None = None,
    line_width: float = 0.75,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_width)
    if radius:
        shape.adjustments[0] = radius
    shape.shadow.inherit = False
    return shape


def add_text(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    size: float = 14,
    color: RGBColor = TEXT,
    bold: bool = False,
    font: str = FONT,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    line_spacing: float = 1.0,
    margins: tuple[float, float, float, float] = (0, 0, 0, 0),
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins[0])
    tf.margin_right = Inches(margins[1])
    tf.margin_top = Inches(margins[2])
    tf.margin_bottom = Inches(margins[3])
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    run = p.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_rich_lines(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[dict],
    default_size: float = 13,
    default_color: RGBColor = MUTED,
    space_after: float = 7,
    line_spacing: float = 1.12,
):
    """Add paragraphs. Each line: {runs:[(text, color, bold, size)], space_after, align}."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    first = True
    for item in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.line_spacing = line_spacing
        p.space_after = Pt(item.get("space_after", space_after))
        p.alignment = item.get("align", PP_ALIGN.LEFT)
        for text, color, bold, size in item["runs"]:
            run = p.add_run()
            run.text = text
            run.font.name = item.get("font", FONT)
            run.font.size = Pt(size or default_size)
            run.font.bold = bold
            run.font.color.rgb = color or default_color
    return box


def add_bullets(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[tuple[str, str]],
    size: float = 13,
    gap: float = 9,
    bullet_color: RGBColor = GREEN,
):
    lines = []
    for lead, detail in items:
        runs = [(f"▸  ", bullet_color, True, size)]
        if lead:
            runs.append((lead, TEXT, True, size))
            if detail:
                runs.append(("  " + detail, MUTED, False, size))
        else:
            runs.append((detail, MUTED, False, size))
        lines.append({"runs": runs, "space_after": gap})
    return add_rich_lines(slide, x, y, w, h, lines)


def add_chip(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str,
    fill: RGBColor = CARD_ALT,
    line: RGBColor = BORDER,
    color: RGBColor = MUTED,
    size: float = 10,
    bold: bool = False,
    font: str = FONT,
):
    add_rect(slide, x, y, w, h, fill, line, radius=0.22, line_width=0.6)
    add_text(
        slide,
        x,
        y,
        w,
        h,
        text,
        size=size,
        color=color,
        bold=bold,
        font=font,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )


def add_eyebrow(slide, text: str, x: float = 0.6, y: float = 0.33) -> None:
    add_text(slide, x, y, 8.5, 0.24, text.upper(), size=9, color=GREEN, bold=True)


def add_footer(slide, number: int, section: str = "") -> None:
    add_rect(slide, 0.6, 7.02, 12.13, 0.008, BORDER)
    add_text(
        slide,
        0.6,
        7.12,
        7.5,
        0.2,
        "Sustainable Energy Digital Twin  ·  ECO TWIN AI",
        size=8,
        color=MUTED,
    )
    if section:
        add_text(
            slide,
            8.4,
            7.12,
            3.3,
            0.2,
            section.upper(),
            size=8,
            color=RGBColor(0x5F, 0x72, 0x6D),
            align=PP_ALIGN.RIGHT,
        )
    add_text(
        slide,
        12.0,
        7.12,
        0.73,
        0.2,
        f"{number:02d} / {TOTAL_SLIDES}",
        size=8,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )


def base_slide(prs, section: str, title: str, subtitle: str | None, number: int):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    # Soft depth accents.
    add_rect(slide, 11.4, -2.4, 5.0, 5.0, RGBColor(0x0C, 0x1C, 0x1A), radius=0.5)
    add_rect(slide, -2.2, 5.3, 4.2, 4.2, RGBColor(0x0A, 0x18, 0x20), radius=0.5)
    # Top chrome.
    add_rect(slide, 0.6, 0.16, 12.13, 0.012, BORDER)
    add_rect(slide, 0.6, 0.16, 1.3, 0.03, GREEN)
    add_eyebrow(slide, section)
    add_text(slide, 0.6, 0.62, 12.1, 0.62, title, size=27, bold=True)
    if subtitle:
        add_text(slide, 0.6, 1.24, 12.1, 0.32, subtitle, size=12, color=MUTED)
    add_footer(slide, number, section)
    return slide


def add_kpi_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    value: str,
    note: str,
    accent: RGBColor = GREEN,
):
    add_rect(slide, x, y, w, h, CARD, BORDER, radius=0.08)
    add_rect(slide, x, y, 0.05, h, accent, radius=0.5)
    add_text(slide, x + 0.22, y + 0.18, w - 0.4, 0.22, label.upper(), size=8.5, color=MUTED, bold=True)
    add_text(slide, x + 0.22, y + 0.44, w - 0.4, 0.42, value, size=22, bold=True)
    add_text(slide, x + 0.22, y + h - 0.34, w - 0.4, 0.22, note, size=8.5, color=MUTED)


def add_number_badge(slide, x: float, y: float, number: str, color: RGBColor = GREEN):
    add_rect(slide, x, y, 0.42, 0.42, GREEN_DARK, color, radius=0.25, line_width=0.8)
    add_text(
        slide,
        x,
        y,
        0.42,
        0.42,
        number,
        size=10,
        color=color,
        bold=True,
        align=PP_ALIGN.CENTER,
        anchor=MSO_ANCHOR.MIDDLE,
    )


def add_picture_fill(slide, path: Path, x: float, y: float, w: float, h: float, border: RGBColor = BORDER):
    """Add a picture cropped to exactly fill the w x h frame."""
    with Image.open(path) as img:
        img_ratio = img.width / img.height
    target_ratio = w / h
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
    if img_ratio > target_ratio:
        # Crop left/right.
        excess = 1 - (target_ratio / img_ratio)
        pic.crop_left = excess / 2
        pic.crop_right = excess / 2
    elif img_ratio < target_ratio:
        # Crop top/bottom.
        excess = 1 - (img_ratio / target_ratio)
        pic.crop_top = excess / 2
        pic.crop_bottom = excess / 2
    pic.line.color.rgb = border
    pic.line.width = Pt(1.0)
    return pic


def crop_image(src: Path, dst: Path, box: tuple[int, int, int, int]) -> Path:
    with Image.open(src) as img:
        img.crop(box).save(dst)
    return dst


def set_chart_area_fill(chart, color: RGBColor) -> None:
    """Set the chart-area background and border directly in the chart XML."""
    from lxml import etree

    chart_space = chart._chartSpace
    sp_pr = chart_space.find(qn("c:spPr"))
    if sp_pr is None:
        sp_pr = etree.Element(qn("c:spPr"))
        chart_el = chart_space.find(qn("c:chart"))
        chart_el.addnext(sp_pr)
    for child in list(sp_pr):
        sp_pr.remove(child)
    solid_fill = etree.SubElement(sp_pr, qn("a:solidFill"))
    srgb = etree.SubElement(solid_fill, qn("a:srgbClr"))
    srgb.set("val", str(color))
    line = etree.SubElement(sp_pr, qn("a:ln"))
    etree.SubElement(line, qn("a:noFill"))


# ---------------------------------------------------------------------------
# Slide 1 — Title
# ---------------------------------------------------------------------------
def slide_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, BG_DEEP)
    add_rect(slide, 9.4, -2.8, 6.8, 6.8, RGBColor(0x0C, 0x22, 0x1D), radius=0.5)
    add_rect(slide, -2.6, 5.0, 5.2, 5.2, RGBColor(0x08, 0x18, 0x20), radius=0.5)

    add_rect(slide, 0.75, 0.75, 0.06, 0.5, GREEN)
    add_text(slide, 0.98, 0.77, 6.0, 0.26, "ECO TWIN AI  ·  SUSTAINABLE ENERGY DIGITAL TWIN", size=9.5, color=GREEN, bold=True)
    add_text(slide, 0.75, 1.42, 5.9, 1.85, "Sustainable\nEnergy Digital Twin", size=41, bold=True, line_spacing=0.92)
    add_text(
        slide,
        0.78,
        3.42,
        5.55,
        0.7,
        "AI-powered energy intelligence for campus sustainability.",
        size=17,
        color=MUTED,
        line_spacing=1.15,
    )
    add_text(
        slide,
        0.78,
        4.12,
        5.5,
        0.4,
        "Monitor  ·  Analyse  ·  Optimise",
        size=11,
        color=CYAN,
        bold=True,
    )

    # Feature chips.
    chips = [
        ("Digital twin", 0.78, 4.82, 1.55),
        ("Guardrailed AI", 2.44, 4.82, 1.75),
        ("Human approval", 4.30, 4.82, 1.85),
    ]
    for label, x, y, w in chips:
        add_chip(slide, x, y, w, 0.36, label, fill=CARD, line=BORDER, color=TEXT, size=9.5)

    add_text(slide, 0.78, 5.55, 5.4, 0.24, "PROJECT REPOSITORY", size=8, color=RGBColor(0x5F, 0x72, 0x6D), bold=True)
    add_text(
        slide,
        0.78,
        5.78,
        5.5,
        0.26,
        "github.com/likhithvu13-afk/community-project",
        size=10.5,
        color=MUTED,
        font=MONO,
    )
    add_text(
        slide,
        0.78,
        6.62,
        5.6,
        0.24,
        "Python 3  ·  Streamlit  ·  pandas  ·  Pydantic  ·  Gemini",
        size=9.5,
        color=RGBColor(0x5F, 0x72, 0x6D),
    )

    # Dashboard visual.
    add_rect(slide, 6.55, 1.38, 6.35, 4.05, GREEN_DARK, GREEN, radius=0.035, line_width=0.8)
    add_picture_fill(slide, ASSETS / "dashboard.png", 6.70, 1.53, 6.05, 3.78)
    add_text(
        slide,
        6.7,
        5.55,
        6.1,
        0.3,
        "A working Streamlit application, not a mock-up.",
        size=9.5,
        color=MUTED,
        align=PP_ALIGN.CENTER,
    )

    # Bottom metric strip.
    metrics = [
        ("79.97", "kWh monitored", GREEN),
        ("9.05", "kWh excess", AMBER),
        ("33.59", "kg CO2e", CYAN),
    ]
    for i, (value, label, color) in enumerate(metrics):
        x = 6.7 + i * 2.03
        add_text(slide, x, 5.98, 1.7, 0.34, value, size=19, color=color, bold=True)
        add_text(slide, x, 6.32, 1.7, 0.22, label, size=8.5, color=MUTED)

    add_text(
        slide,
        0.78,
        7.12,
        6.0,
        0.2,
        "Prototype walkthrough  ·  Sample dataset, 24 hours, 5-minute intervals",
        size=8,
        color=RGBColor(0x5F, 0x72, 0x6D),
    )
    add_text(
        slide,
        11.5,
        7.12,
        1.2,
        0.2,
        "01 / 15",
        size=8,
        color=RGBColor(0x5F, 0x72, 0x6D),
        align=PP_ALIGN.RIGHT,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 2 — Problem
# ---------------------------------------------------------------------------
def slide_problem(prs):
    slide = base_slide(
        prs,
        "The problem",
        "Energy waste is invisible until it is measured",
        "Campus buildings generate plenty of telemetry. Turning it into timely, trustworthy action is the hard part.",
        2,
    )

    cards = [
        (
            "01",
            "After-hours waste",
            "Equipment stays powered while occupancy is zero. The waste is real, but nobody sees it until the bill arrives.",
            AMBER,
        ),
        (
            "02",
            "Fragmented telemetry",
            "CSV, Excel and JSON exports arrive with different columns, asset names and zone labels. Manual mapping does not scale.",
            CYAN,
        ),
        (
            "03",
            "Manual carbon reporting",
            "Sustainability metrics are rebuilt by hand, late, and without an audit trail from reading to recommendation.",
            GREEN,
        ),
    ]
    for i, (num, title, body, accent) in enumerate(cards):
        x = 0.6 + i * 4.2
        add_rect(slide, x, 1.82, 3.9, 2.55, CARD, BORDER, radius=0.06)
        add_rect(slide, x, 1.82, 3.9, 0.05, accent, radius=0.5)
        add_number_badge(slide, x + 0.28, 2.05, num, accent)
        add_text(slide, x + 0.28, 2.62, 3.35, 0.35, title, size=15.5, bold=True)
        add_text(slide, x + 0.28, 3.05, 3.35, 1.1, body, size=10.5, color=MUTED, line_spacing=1.18)

    # Impact strip.
    add_rect(slide, 0.6, 4.72, 12.13, 1.55, CARD_ALT, BORDER, radius=0.06)
    add_text(slide, 0.9, 4.92, 2.0, 0.24, "SAMPLE DAY SIGNALS", size=8.5, color=GREEN, bold=True)
    stats = [
        ("9.05 kWh", "excess during zero occupancy", AMBER),
        ("33.59 kg", "CO2e from monitored load", CYAN),
        ("₹72.37", "avoidable energy cost", GREEN),
        ("1", "active waste alert", RED),
    ]
    for i, (value, label, color) in enumerate(stats):
        x = 0.9 + i * 3.0
        add_text(slide, x, 5.22, 2.7, 0.38, value, size=19, color=color, bold=True)
        add_text(slide, x, 5.63, 2.7, 0.4, label, size=9, color=MUTED, line_spacing=1.05)
    add_text(
        slide,
        0.9,
        6.05,
        11.5,
        0.18,
        "Sample dataset · 2026-10-25 · 1,149 valid readings · tariff ₹8.00/kWh · carbon factor 0.42 kg CO2e/kWh",
        size=7.5,
        color=RGBColor(0x5F, 0x72, 0x6D),
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 3 — Solution
# ---------------------------------------------------------------------------
def slide_solution(prs):
    slide = base_slide(
        prs,
        "The solution",
        "One upload. Four zones. Actionable intelligence.",
        "A single Streamlit application turns raw energy exports into a simulated, explainable, approval-ready operating picture.",
        3,
    )

    steps = [
        ("01", "Ingest", "CSV, Excel or JSON — one file, no configuration"),
        ("02", "Standardise", "Detect columns, clean rows, resolve four fixed zones"),
        ("03", "Simulate", "Maintain OFF / IDLE / ACTIVE twin states per asset"),
        ("04", "Analyse", "Apply per-zone thresholds, carbon and cost models"),
        ("05", "Act", "Recommend, simulate, approve, report, export"),
    ]
    # Connecting line.
    add_rect(slide, 1.35, 2.62, 10.0, 0.02, BORDER)
    for i, (num, title, body) in enumerate(steps):
        x = 0.6 + i * 2.42
        cx = x + 1.2
        add_rect(slide, cx - 0.26, 2.38, 0.52, 0.52, GREEN_DARK, GREEN, radius=0.5, line_width=1.0)
        add_text(slide, cx - 0.26, 2.38, 0.52, 0.52, num, size=9.5, color=GREEN, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x, 3.08, 2.25, 0.28, title, size=13.5, bold=True, align=PP_ALIGN.CENTER)
        add_text(slide, x, 3.4, 2.25, 0.75, body, size=9, color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.12)

    pillars = [
        ("Digital twin core", "Stateful, deterministic model of each zone. Every reading updates power, energy, excess, carbon and alerts.", GREEN),
        ("Guardrailed AI", "The LLM can only choose from pre-approved actions. Schema validation and human approval are mandatory.", CYAN),
        ("Decision-ready outputs", "Live dashboard, what-if simulation, executive report and CSV export — all from the same calculation path.", AMBER),
    ]
    for i, (title, body, accent) in enumerate(pillars):
        x = 0.6 + i * 4.2
        add_rect(slide, x, 4.45, 3.9, 1.85, CARD, BORDER, radius=0.06)
        add_rect(slide, x, 4.45, 0.05, 1.85, accent, radius=0.5)
        add_text(slide, x + 0.28, 4.68, 3.35, 0.3, title, size=14, bold=True)
        add_text(slide, x + 0.28, 5.05, 3.35, 0.95, body, size=9.8, color=MUTED, line_spacing=1.16)
        add_rect(slide, x + 0.28, 5.83, 3.35, 0.008, BORDER)
        add_text(
            slide,
            x + 0.28,
            5.93,
            3.35,
            0.2,
            ["Powers every dashboard tab", "Powers AI recommendations", "Powers reports + what-if"][i],
            size=7.5,
            color=accent,
            bold=True,
        )
    return slide


# ---------------------------------------------------------------------------
# Slide 4 — Architecture
# ---------------------------------------------------------------------------
def slide_architecture(prs):
    slide = base_slide(
        prs,
        "Architecture",
        "From raw telemetry to an approved action",
        "A small, layered Python codebase keeps the UI thin and the energy logic auditable.",
        4,
    )

    layers = [
        (
            "EXPERIENCE",
            GREEN,
            [
                ("Streamlit UI", "Dashboard + 5 tabs"),
                ("Dataset analysis", "Upload workflow"),
                ("AI insights", "Alert → action"),
                ("Reporting", "Executive audit"),
                ("What-if", "Scenario sandbox"),
            ],
        ),
        (
            "CORE",
            CYAN,
            [
                ("core/ingest.py", "Format + column mapping"),
                ("core/energy.py", "Baselines + kWh"),
                ("core/twin.py", "State + waste alerts"),
                ("core/actions.py", "Candidate actions"),
            ],
        ),
        (
            "AI + SAFETY",
            AMBER,
            [
                ("Gemini 2.5 Flash", "Optional reasoning"),
                ("Pydantic schema", "Strict validation"),
                ("Action whitelist", "No invented actions"),
                ("Deterministic fallback", "Always available"),
            ],
        ),
        (
            "DATA",
            MUTED,
            [
                ("CSV", "Auto-detected"),
                ("Excel", "XLSX / XLSM"),
                ("JSON", "Records or columns"),
                ("Sample dataset", "1,149 readings"),
            ],
        ),
    ]

    y = 1.72
    for label, accent, boxes in layers:
        add_text(slide, 0.6, y + 0.38, 1.05, 0.22, label, size=7.5, color=accent, bold=True)
        add_rect(slide, 0.6, y + 0.62, 0.9, 0.03, accent)
        n = len(boxes)
        available = 10.9
        gap = 0.14
        bw = (available - gap * (n - 1)) / n
        for i, (title, detail) in enumerate(boxes):
            x = 1.78 + i * (bw + gap)
            add_rect(slide, x, y, bw, 1.02, CARD, BORDER, radius=0.07)
            add_text(slide, x + 0.15, y + 0.18, bw - 0.3, 0.26, title, size=10, bold=True)
            add_text(slide, x + 0.15, y + 0.48, bw - 0.3, 0.4, detail, size=8.2, color=MUTED, line_spacing=1.05)
        y += 1.22

    add_rect(slide, 0.6, 6.42, 12.13, 0.42, CARD_ALT, BORDER, radius=0.12)
    add_text(
        slide,
        0.82,
        6.53,
        11.7,
        0.22,
        "Separation of concerns: the UI never owns thresholds, savings or safety policy — those live in backend configuration.",
        size=8.8,
        color=MUTED,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 5 — Features
# ---------------------------------------------------------------------------
def slide_features(prs):
    slide = base_slide(
        prs,
        "Capabilities",
        "Everything needed to run a campus energy twin",
        "Six production-shaped capabilities, all wired to the same calculation engine.",
        5,
    )

    features = [
        ("01", "Live asset states", "Twin status per zone: OFF, IDLE or ACTIVE, with power, baseline, occupancy, excess kWh, CO2e and waste alerts.", GREEN),
        ("02", "Single-file ingestion", "Upload CSV, Excel or JSON. Column names, timestamps, assets and zones are detected automatically.", CYAN),
        ("03", "Four-zone thresholds", "Per-zone normal, warning and critical envelopes plus hourly energy limits — owned by the backend.", AMBER),
        ("04", "Guardrailed AI", "Pre-approved candidate actions, schema validation, forbidden HVAC shutdown and a deterministic fallback.", GREEN),
        ("05", "Executive reporting", "A concise sustainability audit with consumption, excess, carbon, cost and exactly two next steps.", CYAN),
        ("06", "What-if simulation", "Project one-hour energy and CO2e outcomes for shutdown, sleep and low-power scenarios — no LLM calls.", AMBER),
    ]
    for i, (num, title, body, accent) in enumerate(features):
        col = i % 3
        row = i // 3
        x = 0.6 + col * 4.2
        y = 1.78 + row * 2.05
        add_rect(slide, x, y, 3.9, 1.85, CARD, BORDER, radius=0.06)
        add_number_badge(slide, x + 0.25, y + 0.22, num, accent)
        add_text(slide, x + 0.82, y + 0.26, 2.8, 0.3, title, size=14, bold=True)
        add_text(slide, x + 0.25, y + 0.78, 3.4, 0.95, body, size=9.5, color=MUTED, line_spacing=1.15)

    add_rect(slide, 0.6, 6.18, 12.13, 0.5, CARD_ALT, BORDER, radius=0.1)
    add_text(
        slide,
        0.85,
        6.33,
        11.65,
        0.24,
        "Every capability shares one calculation path — no duplicate metrics, no drift between screens.",
        size=8.8,
        color=MUTED,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 6 — Twin logic
# ---------------------------------------------------------------------------
def slide_twin_logic(prs):
    slide = base_slide(
        prs,
        "Digital twin",
        "The twin thinks in states, not raw watts",
        "Every reading is compared with a robust baseline and converted into operational meaning.",
        6,
    )

    states = [
        ("OFF", "< 10% of baseline", "Asset is effectively powered down.", MUTED),
        ("IDLE", "10% – 40% of baseline", "Standby load; not productive, but not alarming.", AMBER),
        ("ACTIVE", "> 40% of baseline", "Asset is doing work — and may be wasting energy.", GREEN),
    ]
    for i, (name, rule, body, accent) in enumerate(states):
        y = 1.8 + i * 1.32
        add_rect(slide, 0.6, y, 5.35, 1.12, CARD, BORDER, radius=0.08)
        add_rect(slide, 0.6, y, 0.06, 1.12, accent, radius=0.5)
        add_text(slide, 0.88, y + 0.17, 1.25, 0.32, name, size=16, color=accent, bold=True)
        add_text(slide, 2.2, y + 0.19, 3.5, 0.25, rule, size=10, color=TEXT, bold=True)
        add_text(slide, 2.2, y + 0.55, 3.5, 0.4, body, size=9.2, color=MUTED, line_spacing=1.05)

    # Formula card.
    add_rect(slide, 6.3, 1.8, 6.43, 4.28, CARD, BORDER, radius=0.05)
    add_text(slide, 6.58, 2.02, 5.9, 0.3, "WASTE ALERT ENGINE", size=8.5, color=GREEN, bold=True)
    add_text(slide, 6.58, 2.36, 5.9, 0.34, "A waste alert fires only when both conditions are true:", size=11, color=TEXT)
    add_chip(slide, 6.58, 2.82, 2.55, 0.4, "occupancy = 0", fill=GREEN_DARK, line=GREEN, color=GREEN, size=10, bold=True)
    add_text(slide, 9.23, 2.9, 0.3, 0.25, "AND", size=9, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
    add_chip(slide, 9.58, 2.82, 2.55, 0.4, "state = ACTIVE", fill=GREEN_DARK, line=GREEN, color=GREEN, size=10, bold=True)

    formulas = [
        ("excess_power_w", "max(0, power_w − 0.10 × baseline_w)"),
        ("excess_kwh", "(excess_power_w / 1000) × (interval_minutes / 60)"),
        ("co2e_kg", "excess_kwh × carbon_factor"),
    ]
    for i, (name, formula) in enumerate(formulas):
        y = 3.55 + i * 0.7
        add_text(slide, 6.58, y, 1.7, 0.24, name, size=9.5, color=CYAN, font=MONO, bold=True)
        add_text(slide, 8.25, y, 4.2, 0.26, formula, size=9.8, color=TEXT, font=MONO)
    add_text(
        slide,
        6.58,
        5.72,
        5.85,
        0.28,
        "Immaterial excess (< 0.01 kWh) is suppressed to keep alerts meaningful.",
        size=8.5,
        color=MUTED,
    )

    add_rect(slide, 0.6, 6.25, 12.13, 0.55, CARD_ALT, BORDER, radius=0.1)
    add_text(
        slide,
        0.85,
        6.4,
        11.65,
        0.25,
        "Robust baselines: median of 08:00–18:00 readings with a 3× outlier guard. Uploaded files derive P95 / P99 zone thresholds automatically.",
        size=8.8,
        color=MUTED,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 7 — Zone thresholds
# ---------------------------------------------------------------------------
def slide_zones(prs):
    slide = base_slide(
        prs,
        "Zone intelligence",
        "Four fixed zones, four different operating envelopes",
        "A single threshold for every asset would either miss real waste or flood operators with false alerts.",
        7,
    )

    rows = [
        ("HVAC Unit 01", "Continuous", "4,300 W", "5,000 W", "3.84 kWh", GREEN),
        ("Lighting Zone 3B", "Stable", "820 W", "835 W", "0.88 kWh", CYAN),
        ("Computer Cluster 1", "Bursty", "1,245 W", "1,260 W", "1.32 kWh", AMBER),
        ("Printer Zone 1", "Spiky", "150 W", "400 W", "0.094 kWh", RED),
    ]
    headers = ["Zone", "Load profile", "Warning", "Critical", "Hourly limit"]
    widths = [2.55, 1.6, 1.35, 1.35, 1.55]

    x0, y0 = 0.6, 1.86
    total_w = sum(widths)
    # Header.
    x = x0
    add_rect(slide, x0, y0, total_w, 0.46, CARD_ALT, BORDER, radius=0.06)
    for header, w in zip(headers, widths):
        add_text(slide, x + 0.15, y0 + 0.13, w - 0.2, 0.24, header.upper(), size=8, color=MUTED, bold=True)
        x += w
    # Rows.
    for r, (zone, profile, warning, critical, limit, accent) in enumerate(rows):
        y = y0 + 0.46 + r * 0.78
        add_rect(slide, x0, y, total_w, 0.72, CARD if r % 2 == 0 else CARD_ALT, BORDER, radius=0.03)
        add_rect(slide, x0, y, 0.05, 0.72, accent, radius=0.5)
        x = x0
        values = [zone, profile, warning, critical, limit]
        for i, (value, w) in enumerate(zip(values, widths)):
            color = TEXT if i == 0 else MUTED
            bold = i == 0
            if i == 0:
                add_text(slide, x + 0.2, y + 0.22, w - 0.25, 0.26, value, size=10.5, color=color, bold=bold)
            else:
                add_text(slide, x + 0.15, y + 0.22, w - 0.2, 0.26, value, size=10, color=color, bold=(i == 4), font=MONO if i >= 2 else FONT)
            x += w

    # Right panel.
    add_rect(slide, 9.05, 1.86, 3.68, 3.7, CARD, BORDER, radius=0.06)
    add_text(slide, 9.3, 2.06, 3.2, 0.25, "WHY PER-ZONE?", size=8.5, color=GREEN, bold=True)
    add_bullets(
        slide,
        9.3,
        2.42,
        3.15,
        2.3,
        [
            ("HVAC", "ventilation safety limits how far load can be cut."),
            ("Lighting", "near-constant load, so small changes matter."),
            ("Computers", "bursty usage makes averages misleading."),
            ("Printers", "short spikes would dominate a shared threshold."),
        ],
        size=8.8,
        gap=7,
    )
    add_rect(slide, 9.3, 4.35, 3.18, 0.5, CARD_ALT, BORDER, radius=0.12)
    add_text(
        slide,
        9.48,
        4.35,
        2.85,
        0.5,
        "Uploads derive P95 / P99 thresholds per zone.",
        size=8.2,
        color=CYAN,
        line_spacing=1.08,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_rect(slide, 0.6, 5.95, 12.13, 0.5, CARD_ALT, BORDER, radius=0.1)
    add_text(
        slide,
        0.85,
        6.1,
        11.6,
        0.24,
        "Thresholds are developer-owned configuration in core/config.py. Uploaded datasets derive data-specific warning and critical values from observed percentiles.",
        size=8.6,
        color=MUTED,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 8 — AI safety
# ---------------------------------------------------------------------------
def slide_ai_safety(prs):
    slide = base_slide(
        prs,
        "Responsible AI",
        "AI recommends. Humans decide.",
        "The recommendation engine is deliberately constrained: the model reasons, but it cannot invent actions or bypass approval.",
        8,
    )

    steps = [
        ("01", "Detect waste", "Occupancy = 0 and asset state = ACTIVE."),
        ("02", "Build candidates", "Deterministic, pre-approved actions for the zone type."),
        ("03", "Ask the model", "Gemini selects one candidate and explains why."),
        ("04", "Validate", "Pydantic schema + whitelist + exact savings enforced."),
        ("05", "Approve", "A human must explicitly approve before action."),
        ("06", "Report", "Approved savings flow into the sustainability audit."),
    ]
    for i, (num, title, body) in enumerate(steps):
        y = 1.76 + i * 0.78
        add_rect(slide, 0.6, y, 5.95, 0.64, CARD, BORDER, radius=0.08)
        add_text(slide, 0.8, y + 0.17, 0.35, 0.3, num, size=9.5, color=GREEN, bold=True)
        add_text(slide, 1.22, y + 0.11, 1.65, 0.24, title, size=10.5, bold=True)
        add_text(slide, 2.9, y + 0.12, 3.45, 0.4, body, size=8.6, color=MUTED, line_spacing=1.02)
        if i < len(steps) - 1:
            add_rect(slide, 3.55, y + 0.66, 0.02, 0.12, BORDER)

    safety = [
        ("HVAC shutdown is forbidden", "Minimum ventilation is a hard safety policy, not a model preference.", RED),
        ("Whitelist-only actions", "The model may only select from the candidate list supplied to it.", AMBER),
        ("Savings cannot be invented", "Projected kWh and CO2e are overwritten from the selected action.", CYAN),
        ("Fallback always works", "No API key or API error returns a deterministic safe recommendation.", GREEN),
    ]
    for i, (title, body, accent) in enumerate(safety):
        col = i % 2
        row = i // 2
        x = 6.95 + col * 2.95
        y = 1.78 + row * 1.82
        add_rect(slide, x, y, 2.78, 1.62, CARD, BORDER, radius=0.06)
        add_rect(slide, x, y, 2.78, 0.05, accent, radius=0.5)
        add_text(slide, x + 0.2, y + 0.2, 2.38, 0.5, title, size=10.5, bold=True, line_spacing=1.0)
        add_text(slide, x + 0.2, y + 0.74, 2.38, 0.7, body, size=8.6, color=MUTED, line_spacing=1.1)

    add_rect(slide, 6.95, 5.55, 5.78, 0.9, GREEN_DARK, GREEN, radius=0.08, line_width=0.8)
    add_text(
        slide,
        7.18,
        5.73,
        5.35,
        0.58,
        "“Every recommendation is grounded in the candidate list and blocked until a human approves it.”",
        size=9.8,
        color=TEXT,
        line_spacing=1.12,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 9 — Dashboard screenshot
# ---------------------------------------------------------------------------
def slide_dashboard(prs):
    slide = base_slide(
        prs,
        "Product walkthrough",
        "A single pane of glass for energy operations",
        "Live KPI strip, asset twin table, telemetry trends and four focused workflow tabs.",
        9,
    )
    add_picture_fill(slide, ASSETS / "dashboard.png", 0.6, 1.68, 8.45, 5.2)

    callouts = [
        ("01", "KPI strip", "Consumption, excess, CO2e, active assets, alerts, electricity cost and avoidable cost — all calculated, never hardcoded."),
        ("02", "Asset twin table", "Each zone's state, power vs baseline, occupancy, excess kWh, cost, intensity and alert status."),
        ("03", "Telemetry trends", "Power over time for all assets or a single asset, with a downloadable snapshot CSV."),
    ]
    for i, (num, title, body) in enumerate(callouts):
        y = 1.75 + i * 1.72
        add_number_badge(slide, 9.35, y, num, GREEN)
        add_text(slide, 9.92, y + 0.02, 2.85, 0.28, title, size=12.5, bold=True)
        add_text(slide, 9.35, y + 0.52, 3.4, 1.0, body, size=9.2, color=MUTED, line_spacing=1.16)

    return slide


# ---------------------------------------------------------------------------
# Slide 10 — AI screenshot
# ---------------------------------------------------------------------------
def slide_ai_screenshot(prs):
    slide = base_slide(
        prs,
        "AI workflow",
        "From alert to approved action in one place",
        "The waste alert, recommendation, savings, rationale and approval button live in a single operator workflow.",
        10,
    )
    crop = crop_image(
        ASSETS / "ai_recommendation.png",
        ASSETS / "ai_recommendation_crop.png",
        (600, 340, 3120, 1940),
    )
    add_picture_fill(slide, crop, 0.6, 1.68, 7.55, 4.79)
    add_text(
        slide,
        0.62,
        6.53,
        7.5,
        0.18,
        "Live app: waste alert → recommendation → savings → approval.",
        size=7.5,
        color=RGBColor(0x5F, 0x72, 0x6D),
    )

    add_text(slide, 8.55, 1.72, 4.2, 0.28, "WHAT THE OPERATOR SEES", size=8.5, color=GREEN, bold=True)
    items = [
        ("The alert", "Lighting Zone 3B is ACTIVE at 772.8 W with zero occupants."),
        ("The recommendation", "Schedule a shutdown — the highest-saving allowed action for lighting."),
        ("The evidence", "Projected 0.06 kWh and 0.02 kg CO2e saved for the interval, with a stated rationale."),
        ("The control", "A human must press Approve before the action is recorded."),
    ]
    y = 2.08
    for i, (lead, detail) in enumerate(items):
        add_number_badge(slide, 8.55, y, f"0{i + 1}", GREEN if i < 3 else AMBER)
        add_text(slide, 9.12, y - 0.02, 3.55, 0.26, lead, size=11, bold=True)
        add_text(slide, 9.12, y + 0.28, 3.55, 0.55, detail, size=8.8, color=MUTED, line_spacing=1.08)
        y += 1.02

    add_rect(slide, 8.55, 6.15, 4.12, 0.55, CARD_ALT, BORDER, radius=0.1)
    add_text(
        slide,
        8.75,
        6.15,
        3.75,
        0.55,
        "No API key? The deterministic fallback keeps the workflow usable offline.",
        size=8.2,
        color=MUTED,
        line_spacing=1.05,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 11 — What-if
# ---------------------------------------------------------------------------
def slide_whatif(prs):
    slide = base_slide(
        prs,
        "Scenario planning",
        "Test the decision before you make it",
        "A deterministic one-hour projection — no LLM, no side effects, just physics and configured reduction factors.",
        11,
    )
    crop = crop_image(
        ASSETS / "whatif.png",
        ASSETS / "whatif_crop.png",
        (600, 420, 3120, 2000),
    )
    add_picture_fill(slide, crop, 0.6, 1.68, 7.55, 4.73)
    add_text(
        slide,
        0.62,
        6.48,
        7.5,
        0.18,
        "Live app: select an asset and an action; the projection updates instantly.",
        size=7.5,
        color=RGBColor(0x5F, 0x72, 0x6D),
    )

    add_text(slide, 8.55, 1.72, 4.2, 0.28, "THE MATH", size=8.5, color=GREEN, bold=True)
    formulas = [
        ("optimized", "current × (1 − reduction)"),
        ("savings", "current − optimized"),
        ("co2e", "savings × 0.42"),
    ]
    for i, (name, formula) in enumerate(formulas):
        y = 2.08 + i * 0.62
        add_text(slide, 8.55, y, 1.15, 0.24, name, size=9.2, color=CYAN, font=MONO, bold=True)
        add_text(slide, 9.75, y, 3.0, 0.26, formula, size=9.2, color=TEXT, font=MONO)

    add_rect(slide, 8.55, 4.0, 4.12, 2.05, CARD, BORDER, radius=0.06)
    add_text(slide, 8.78, 4.2, 3.6, 0.24, "EXAMPLE  ·  COMPUTER CLUSTER 1", size=8, color=AMBER, bold=True)
    add_text(slide, 8.78, 4.5, 3.6, 0.28, "Enable Sleep Mode  ·  70% reduction", size=10.5, bold=True)
    example = [
        ("Current 1-hr", "0.316 kWh", TEXT),
        ("Optimized 1-hr", "0.095 kWh", CYAN),
        ("Projected saving", "0.221 kWh", GREEN),
        ("Projected CO2e", "0.093 kg", GREEN),
    ]
    for i, (label, value, color) in enumerate(example):
        y = 4.92 + i * 0.27
        add_text(slide, 8.78, y, 1.55, 0.22, label, size=8.2, color=MUTED)
        add_text(slide, 10.35, y, 1.9, 0.22, value, size=8.6, color=color, bold=True, font=MONO)

    add_text(
        slide,
        8.55,
        6.25,
        4.15,
        0.45,
        "Actions: Do nothing · Low-power · Sleep · Shutdown. Reduction factors are explicit and reviewable.",
        size=8.2,
        color=MUTED,
        line_spacing=1.08,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 12 — Impact
# ---------------------------------------------------------------------------
def slide_impact(prs):
    slide = base_slide(
        prs,
        "Sample results",
        "What the sample day reveals",
        "One day of 5-minute telemetry across four zones — enough to expose a clear, actionable waste pattern.",
        12,
    )

    kpis = [
        ("Total consumption", "79.97 kWh", "4 zones · 24 hours", GREEN),
        ("Excess energy", "9.05 kWh", "zero-occupancy intervals", AMBER),
        ("Carbon footprint", "33.59 kg CO2e", "at 0.42 kg/kWh", CYAN),
        ("Avoidable cost", "₹72.37", "at ₹8.00/kWh", RED),
    ]
    for i, (label, value, note, accent) in enumerate(kpis):
        add_kpi_card(slide, 0.6 + i * 3.06, 1.68, 2.92, 1.22, label, value, note, accent)

    # Chart card.
    add_rect(slide, 0.6, 3.08, 7.3, 3.55, CARD, BORDER, radius=0.05)
    add_text(slide, 0.86, 3.24, 6.7, 0.26, "ENERGY CONSUMED BY ZONE", size=8.5, color=GREEN, bold=True)
    add_text(slide, 0.86, 3.5, 6.7, 0.26, "kWh over the sample day", size=8.5, color=MUTED)

    chart_data = CategoryChartData()
    chart_data.categories = ["HVAC", "Lighting", "Computers", "Printers"]
    chart_data.add_series("Energy (kWh)", (45.51, 16.94, 16.24, 1.27))
    gframe = slide.shapes.add_chart(
        XL_CHART_TYPE.COLUMN_CLUSTERED,
        Inches(0.82),
        Inches(3.78),
        Inches(6.85),
        Inches(2.68),
        chart_data,
    )
    chart = gframe.chart
    chart.has_title = False
    chart.has_legend = False
    chart.font.name = FONT
    chart.font.size = Pt(9)
    chart.font.color.rgb = MUTED
    set_chart_area_fill(chart, CARD)
    plot = chart.plots[0]
    plot.gap_width = 55
    series = plot.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = GREEN
    series.data_labels.show_value = True
    series.data_labels.number_format = "0.0"
    series.data_labels.number_format_is_linked = False
    series.data_labels.font.size = Pt(9)
    series.data_labels.font.bold = True
    series.data_labels.font.color.rgb = TEXT
    series.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    va = chart.value_axis
    va.minimum_scale = 0
    va.maximum_scale = 50
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = BORDER
    va.major_gridlines.format.line.width = Pt(0.5)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(8)
    va.tick_labels.font.color.rgb = MUTED
    ca = chart.category_axis
    ca.format.line.color.rgb = BORDER
    ca.tick_labels.font.size = Pt(9)
    ca.tick_labels.font.color.rgb = TEXT

    # Insight panel.
    add_rect(slide, 8.15, 3.08, 4.58, 3.55, CARD, BORDER, radius=0.05)
    add_text(slide, 8.4, 3.26, 4.05, 0.26, "WHAT STANDS OUT", size=8.5, color=AMBER, bold=True)
    add_bullets(
        slide,
        8.4,
        3.62,
        4.05,
        2.0,
        [
            ("HVAC is 57%", "of total consumption (45.5 of 79.97 kWh)."),
            ("Lighting drives 88%", "of excess waste: 7.93 of 9.05 kWh while unoccupied."),
            ("One alert, real money", "₹72.37 of avoidable cost in a single day."),
            ("Carbon is material", "33.59 kg CO2e for one building day."),
        ],
        size=8.8,
        gap=8,
    )
    add_rect(slide, 8.4, 5.75, 4.05, 0.5, GREEN_DARK, GREEN, radius=0.1, line_width=0.7)
    add_text(
        slide,
        8.58,
        5.75,
        3.75,
        0.5,
        "Priority: automate after-hours lighting shutdown first.",
        size=8.5,
        color=GREEN,
        bold=True,
        line_spacing=1.08,
        anchor=MSO_ANCHOR.MIDDLE,
    )
    add_text(
        slide,
        0.62,
        6.78,
        7.3,
        0.2,
        "Excess is occupancy-based; threshold status is reported separately in the upload analysis.",
        size=7.2,
        color=RGBColor(0x5F, 0x72, 0x6D),
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 13 — Reporting
# ---------------------------------------------------------------------------
def slide_report(prs):
    slide = base_slide(
        prs,
        "Reporting",
        "From telemetry to a boardroom-ready audit",
        "The same numbers that drive operations become an executive sustainability narrative.",
        13,
    )

    # Report document card.
    add_rect(slide, 0.6, 1.7, 7.35, 5.05, CARD, BORDER, radius=0.04)
    add_rect(slide, 0.6, 1.7, 0.06, 5.05, GREEN, radius=0.5)
    add_text(slide, 0.95, 1.95, 6.6, 0.24, "EXECUTIVE SUSTAINABILITY SUMMARY", size=8.5, color=GREEN, bold=True)
    add_text(slide, 0.95, 2.28, 6.6, 0.34, "Commercial Office Zone 3B", size=15, bold=True)
    add_text(
        slide,
        0.95,
        2.82,
        6.55,
        1.3,
        "Total monitored consumption reached 79.97 kWh against a baseline reference of 132.78 kWh, "
        "identifying 9.05 kWh of excess energy waste. The primary driver is Lighting Zone 3B, where "
        "equipment remained energized during zero-occupancy intervals.",
        size=9.8,
        color=MUTED,
        line_spacing=1.22,
    )
    add_text(slide, 0.95, 4.28, 3.0, 0.2, "ASSESSMENT", size=7.5, color=CYAN, bold=True)
    add_text(
        slide,
        0.95,
        4.55,
        6.55,
        0.8,
        "Approved interventions flow into projected kWh, CO2e and cost savings. Every figure is traceable "
        "to the digital twin calculation that produced it.",
        size=9.8,
        color=MUTED,
        line_spacing=1.22,
    )

    # Mini metrics inside report.
    report_metrics = [
        ("Consumption", "79.97 kWh"),
        ("Baseline", "132.78 kWh"),
        ("Excess", "9.05 kWh"),
        ("CO2e", "33.59 kg"),
    ]
    for i, (label, value) in enumerate(report_metrics):
        x = 0.95 + i * 1.68
        add_text(slide, x, 5.55, 1.55, 0.2, label.upper(), size=7.2, color=MUTED, bold=True)
        add_text(slide, x, 5.78, 1.55, 0.26, value, size=11, color=TEXT, bold=True)

    add_rect(slide, 0.95, 6.25, 6.65, 0.34, CARD_ALT, BORDER, radius=0.12)
    add_text(
        slide,
        1.1,
        6.32,
        6.4,
        0.2,
        "All savings are explicitly labelled as projected estimates.",
        size=8,
        color=AMBER,
    )

    # Right checklist.
    add_text(slide, 8.35, 1.72, 4.2, 0.28, "WHAT THE REPORT INCLUDES", size=8.5, color=CYAN, bold=True)
    checks = [
        ("Executive summary", "Under 200 words, with facility scope."),
        ("Key findings", "Consumption vs baseline, excess, top wasting asset."),
        ("Two next steps", "Exactly two actionable recommendations."),
        ("Per-zone breakdown", "Consumption by HVAC, lighting, computers, printers."),
        ("Projected impact", "kWh, CO2e and cost savings at the configured tariff."),
    ]
    y = 2.1
    for i, (lead, detail) in enumerate(checks):
        add_text(slide, 8.35, y, 0.28, 0.28, "✓", size=12, color=GREEN, bold=True)
        add_text(slide, 8.72, y - 0.02, 4.0, 0.26, lead, size=10.5, bold=True)
        add_text(slide, 8.72, y + 0.27, 4.0, 0.42, detail, size=8.5, color=MUTED, line_spacing=1.08)
        y += 0.84

    add_rect(slide, 8.35, 6.3, 4.35, 0.45, GREEN_DARK, GREEN, radius=0.12, line_width=0.8)
    add_text(
        slide,
        8.55,
        6.4,
        3.95,
        0.24,
        "Export: snapshot CSV  ·  AI report  ·  audit trail",
        size=8,
        color=GREEN,
        bold=True,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 14 — Tech stack
# ---------------------------------------------------------------------------
def slide_stack(prs):
    slide = base_slide(
        prs,
        "Engineering",
        "Built with a small, auditable Python stack",
        "No frontend build step, no database to operate, and no hidden business logic in the browser.",
        14,
    )

    add_text(slide, 0.6, 1.7, 5.4, 0.26, "STACK", size=8.5, color=GREEN, bold=True)
    stack = [
        ("Python 3.14", "Runtime"),
        ("Streamlit 1.66", "UI + server"),
        ("pandas 3.1", "Telemetry"),
        ("Pydantic 2.14", "Schemas + safety"),
        ("google-genai 2.34", "Gemini client"),
        ("openpyxl 3.1", "Excel ingestion"),
        ("python-dotenv 1.2", "Configuration"),
    ]
    for i, (name, role) in enumerate(stack):
        col = i % 2
        row = i // 2
        x = 0.6 + col * 2.75
        y = 2.02 + row * 0.72
        add_rect(slide, x, y, 2.6, 0.6, CARD, BORDER, radius=0.15)
        add_text(slide, x + 0.16, y + 0.09, 2.3, 0.24, name, size=9, color=TEXT, bold=True)
        add_text(slide, x + 0.16, y + 0.33, 2.3, 0.2, role, size=7.2, color=MUTED)

    # Repo tree terminal.
    add_rect(slide, 6.35, 1.7, 6.38, 3.55, CARD, BORDER, radius=0.05)
    add_rect(slide, 6.35, 1.7, 6.38, 0.34, CARD_ALT, BORDER, radius=0.05)
    add_text(slide, 6.55, 1.77, 5.8, 0.2, "REPOSITORY  ·  community-project", size=7.5, color=MUTED, font=MONO)
    tree = """app.py                  Streamlit UI + tabs
core/
  ingest.py             format, columns, zones
  energy.py             baselines + kWh
  twin.py               state + waste alerts
  actions.py            safe candidate actions
  recommender.py        Gemini + validation
  config.py             thresholds + constants
  input.py              manual zone input
data/sample_sensors.csv 1,149 readings
requirements.txt
.env.example"""
    add_text(slide, 6.55, 2.18, 5.9, 2.9, tree, size=8.3, color=MUTED, font=MONO, line_spacing=1.25)

    # Run commands.
    add_text(slide, 0.6, 5.48, 5.4, 0.26, "RUN LOCALLY", size=8.5, color=GREEN, bold=True)
    add_rect(slide, 0.6, 5.78, 12.13, 0.95, BG_DEEP, BORDER, radius=0.05)
    add_text(
        slide,
        0.85,
        5.93,
        11.7,
        0.26,
        "python -m venv .venv   →   .venv\\Scripts\\activate   →   pip install -r requirements.txt   →   streamlit run app.py",
        size=9.5,
        color=TEXT,
        font=MONO,
    )
    add_text(
        slide,
        0.85,
        6.28,
        11.7,
        0.2,
        "Optional: copy .env.example to .env and add GEMINI_API_KEY for live AI. Without it, the deterministic fallback runs.",
        size=8,
        color=MUTED,
    )
    add_text(
        slide,
        0.62,
        6.9,
        12.1,
        0.18,
        "github.com/likhithvu13-afk/community-project",
        size=7.8,
        color=RGBColor(0x5F, 0x72, 0x6D),
        font=MONO,
    )
    return slide


# ---------------------------------------------------------------------------
# Slide 15 — Roadmap / close
# ---------------------------------------------------------------------------
def slide_roadmap(prs):
    slide = base_slide(
        prs,
        "What's next",
        "From prototype to production",
        "The current build is a working decision-support twin. The next steps turn it into a live operating system.",
        15,
    )

    horizons = [
        (
            "NOW",
            "Working prototype",
            GREEN,
            [
                ("Four-zone twin", "with deterministic state and waste logic."),
                ("Single-file ingestion", "for CSV, Excel and JSON."),
                ("Guardrailed AI", "with human approval and fallback."),
                ("Reports + what-if", "ready for demos and review."),
            ],
        ),
        (
            "NEXT",
            "Operational pilot",
            CYAN,
            [
                ("Live IoT / MQTT", "replace sample telemetry with meters."),
                ("Authentication + roles", "operator, reviewer, admin."),
                ("Automated dispatch", "execute approved actions via BMS."),
                ("Historical trends", "persist readings and alerts."),
            ],
        ),
        (
            "LATER",
            "Campus scale",
            AMBER,
            [
                ("Multi-building portfolio", "shared thresholds and benchmarks."),
                ("Forecasting", "load and carbon-aware scheduling."),
                ("Measurement & verification", "track realised vs projected savings."),
                ("Provider-agnostic AI", "swap Gemini for another model."),
            ],
        ),
    ]
    for i, (tag, title, accent, items) in enumerate(horizons):
        x = 0.6 + i * 4.2
        add_rect(slide, x, 1.72, 3.9, 3.75, CARD, BORDER, radius=0.05)
        add_rect(slide, x, 1.72, 3.9, 0.05, accent, radius=0.5)
        add_text(slide, x + 0.28, 1.95, 3.3, 0.22, tag, size=8.5, color=accent, bold=True)
        add_text(slide, x + 0.28, 2.25, 3.3, 0.3, title, size=14, bold=True)
        y = 2.78
        for lead, detail in items:
            add_text(slide, x + 0.28, y, 0.2, 0.24, "▸", size=9, color=accent, bold=True)
            add_text(slide, x + 0.5, y - 0.01, 3.1, 0.24, lead, size=9.5, color=TEXT, bold=True)
            add_text(slide, x + 0.5, y + 0.24, 3.1, 0.38, detail, size=8.2, color=MUTED, line_spacing=1.05)
            y += 0.66

    # Closing band.
    add_rect(slide, 0.6, 5.75, 12.13, 0.98, GREEN_DARK, GREEN, radius=0.08, line_width=0.8)
    add_text(
        slide,
        0.95,
        5.94,
        7.5,
        0.35,
        "Intelligent energy. Sustainable future.",
        size=18,
        color=TEXT,
        bold=True,
    )
    add_text(
        slide,
        0.95,
        6.32,
        7.5,
        0.22,
        "A digital twin that turns telemetry into accountable action.",
        size=9,
        color=MUTED,
    )
    add_text(
        slide,
        8.1,
        6.05,
        4.3,
        0.24,
        "github.com/likhithvu13-afk/community-project",
        size=8.6,
        color=GREEN,
        font=MONO,
        align=PP_ALIGN.RIGHT,
    )
    add_text(
        slide,
        8.1,
        6.34,
        4.3,
        0.22,
        "Built with Python, Streamlit and Gemini",
        size=8,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )
    return slide


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main() -> None:
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_title(prs)
    slide_problem(prs)
    slide_solution(prs)
    slide_architecture(prs)
    slide_features(prs)
    slide_twin_logic(prs)
    slide_zones(prs)
    slide_ai_safety(prs)
    slide_dashboard(prs)
    slide_ai_screenshot(prs)
    slide_whatif(prs)
    slide_impact(prs)
    slide_report(prs)
    slide_stack(prs)
    slide_roadmap(prs)

    prs.core_properties.title = "Sustainable Energy Digital Twin"
    prs.core_properties.subject = "AI-powered energy intelligence for campus sustainability"
    prs.core_properties.author = "Community Project"
    prs.core_properties.keywords = "digital twin, energy, sustainability, AI, Streamlit, carbon"
    prs.core_properties.comments = "Generated from the community-project repository."

    prs.save(OUT)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    main()
