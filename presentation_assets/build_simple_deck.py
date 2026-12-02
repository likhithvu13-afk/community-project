"""Simplified Sustainable Energy Digital Twin deck (DSCE project format).

Run: .venv\\Scripts\\python.exe presentation_assets\\build_simple_deck.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_college_deck as base
from pptx import Presentation
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

# Reuse the template styling from the detailed deck.
add_rect = base.add_rect
add_text = base.add_text
add_bullets = base.add_bullets
add_header = base.add_header
add_kpi = base.add_kpi
add_picture_fit = base.add_picture_fit
add_logo = base.add_logo

NAVY, BLUE, BLUE_DARK, BLUE_PALE = base.NAVY, base.BLUE, base.BLUE_DARK, base.BLUE_PALE
NAVY_SOFT = base.NAVY_SOFT
TEAL, TEAL_PALE = base.TEAL, base.TEAL_PALE
AMBER, AMBER_PALE = base.AMBER, base.AMBER_PALE
RED, RED_PALE = base.RED, base.RED_PALE
TEXT, MUTED, BORDER, BG, SOFT = base.TEXT, base.MUTED, base.BORDER, base.BG, base.SOFT
FONT, FONT_LIGHT, MONO = base.FONT, base.FONT_LIGHT, base.MONO
SW, SH = base.SW, base.SH
ASSETS = base.ASSETS
ROOT = base.ROOT

OUT = ROOT / "Sustainable_Energy_Digital_Twin_Simple.pptx"
TOTAL = 9
base.TOTAL = TOTAL


# ------------------------------------------------------------------ 1 title
def slide_title(prs):
    base.slide_title(prs)


# ------------------------------------------------------------------ 2 agenda
def slide_agenda(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "Contents", "Agenda", "A quick walkthrough of the project.", 2)

    items = [
        ("01", "Introduction", "What the project does and why it matters", BLUE),
        ("02", "Problem Identification", "The energy waste we want to solve", AMBER),
        ("03", "Methodology & Flow Diagram", "How the system works, step by step", TEAL),
        ("04", "Results & Impact", "What the sample day showed", NAVY_SOFT),
        ("05", "Conclusion & Future Scope", "What we built and what comes next", BLUE_DARK),
        ("06", "References", "Sources and documentation", MUTED),
    ]
    y = 1.92
    for i, (num, title, desc, accent) in enumerate(items):
        add_rect(slide, 0.62, y, 12.09, 0.74, BG if i % 2 == 0 else SOFT, BORDER, radius=0.05)
        add_rect(slide, 0.62, y, 0.06, 0.74, accent, radius=0.5)
        add_text(slide, 0.9, y + 0.17, 0.6, 0.4, num, size=18, color=accent, bold=True, font=FONT_LIGHT)
        add_text(slide, 1.65, y + 0.13, 4.4, 0.3, title, size=14, color=NAVY, bold=True)
        add_text(slide, 1.65, y + 0.43, 9.8, 0.24, desc, size=9.5, color=MUTED)
        y += 0.8
    return slide


# ------------------------------------------------------------------ 3 intro
def slide_intro(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "01  ·  Introduction",
        "See where campus energy is wasted",
        "A simple app that reads energy data and shows what to fix.",
        3,
    )

    add_rect(slide, 0.62, 1.86, 12.09, 0.86, BLUE_PALE, radius=0.05)
    add_text(
        slide, 0.9, 1.98, 11.55, 0.62,
        "Campus buildings use electricity all day, but wasted energy is hard to see. "
        "Our project reads energy data, tracks each zone, and shows where power, money and carbon can be saved.",
        size=11.5, color=NAVY, line_spacing=1.18,
    )

    add_text(slide, 0.62, 3.0, 5.6, 0.24, "WHAT IT DOES", size=9, color=BLUE, bold=True)
    rows = [
        ("Reads your data", "Works with CSV, Excel or JSON files."),
        ("Tracks each zone", "Shows live energy use for every asset."),
        ("Finds waste", "Turns it into rupees and CO₂ saved."),
    ]
    for i, (title, body) in enumerate(rows):
        y = 3.34 + i * 0.72
        add_rect(slide, 0.62, y, 0.06, 0.6, BLUE, radius=0.5)
        add_text(slide, 0.86, y + 0.02, 5.3, 0.26, title, size=11.5, color=NAVY, bold=True)
        add_text(slide, 0.86, y + 0.31, 5.3, 0.24, body, size=9.5, color=MUTED)

    add_text(slide, 6.9, 3.0, 5.6, 0.24, "OUR GOALS", size=9, color=TEAL, bold=True)
    goals = [
        ("01", "Find waste quickly", "No manual spreadsheet work."),
        ("02", "Show cost and carbon", "Clear numbers for every zone."),
        ("03", "Suggest safe actions", "A person always approves."),
    ]
    for i, (num, title, body) in enumerate(goals):
        y = 3.34 + i * 0.76
        add_rect(slide, 6.9, y, 5.81, 0.64, SOFT, BORDER, radius=0.06)
        add_text(slide, 7.08, y + 0.15, 0.4, 0.3, num, size=10, color=TEAL, bold=True)
        add_text(slide, 7.5, y + 0.08, 5.0, 0.24, title, size=10, color=TEXT, bold=True)
        add_text(slide, 7.5, y + 0.33, 5.0, 0.22, body, size=8.5, color=MUTED)

    add_rect(slide, 0.62, 5.92, 12.09, 0.82, NAVY, radius=0.05)
    stats = [("1,149", "readings"), ("4", "assets"), ("24 h", "of data"), ("4", "zones")]
    for i, (value, label) in enumerate(stats):
        x = 0.95 + i * 3.0
        add_text(slide, x, 6.04, 1.4, 0.34, value, size=17, color=BG, bold=True)
        add_text(slide, x, 6.41, 2.4, 0.2, label, size=8.5, color=base.RGBColor(0xB8, 0xC9, 0xDB))
    return slide


# ------------------------------------------------------------------ 4 problem
def slide_problem(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "02  ·  Problem Identification",
        "Energy waste is hard to see",
        "Three simple problems make energy saving difficult today.",
        4,
    )

    cards = [
        ("01", "Lights and ACs stay on", "Equipment keeps running even when rooms are empty. The waste only shows up in the bill.", AMBER, AMBER_PALE),
        ("02", "Data comes in many formats", "CSV, Excel and JSON files all look different. Checking them by hand takes too long.", BLUE, BLUE_PALE),
        ("03", "Reports are made manually", "Carbon and cost numbers are calculated late, with no clear record of the work.", TEAL, TEAL_PALE),
    ]
    for i, (num, title, body, accent, pale) in enumerate(cards):
        x = 0.62 + i * 4.11
        add_rect(slide, x, 1.9, 3.85, 2.3, BG, BORDER, radius=0.06)
        add_rect(slide, x, 1.9, 3.85, 0.07, accent, radius=0.5)
        add_rect(slide, x + 0.26, 2.14, 0.46, 0.46, pale, radius=0.5)
        add_text(slide, x + 0.26, 2.14, 0.46, 0.46, num, size=10, color=accent, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 0.26, 2.74, 3.35, 0.3, title, size=13.5, color=NAVY, bold=True)
        add_text(slide, x + 0.26, 3.1, 3.3, 0.9, body, size=10, color=MUTED, line_spacing=1.18)

    add_text(slide, 0.62, 4.45, 5.5, 0.24, "THE PROBLEM", size=9, color=BLUE, bold=True)
    add_rect(slide, 0.62, 4.74, 12.09, 0.8, SOFT, BORDER, radius=0.05)
    add_rect(slide, 0.62, 4.74, 0.07, 0.8, RED, radius=0.5)
    add_text(
        slide, 0.9, 4.74, 11.6, 0.8,
        "How can we easily find wasted energy in campus buildings and suggest simple, safe ways to reduce it?",
        size=13, color=NAVY, bold=True, line_spacing=1.12, anchor=MSO_ANCHOR.MIDDLE,
    )

    add_text(slide, 0.62, 5.78, 5.5, 0.24, "ONE SAMPLE DAY", size=9, color=AMBER, bold=True)
    evidence = [("9.05 kWh", "wasted energy", AMBER), ("₹72.37", "wasted money", RED), ("33.59 kg", "CO₂ emissions", TEAL)]
    for i, (value, label, accent) in enumerate(evidence):
        x = 0.62 + i * 4.11
        add_rect(slide, x, 6.08, 3.85, 0.62, BG, BORDER, radius=0.06)
        add_text(slide, x + 0.2, 6.18, 1.6, 0.3, value, size=14, color=accent, bold=True)
        add_text(slide, x + 1.85, 6.2, 1.85, 0.3, label, size=9, color=MUTED)
    return slide


# ------------------------------------------------------------------ 5 flow
def slide_flow(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "03  ·  Methodology & Proposed System",
        "How the system works",
        "Upload one file. The app does the rest.",
        5,
    )

    steps = [
        ("01", "Upload", "Add a CSV, Excel or JSON file.", BLUE),
        ("02", "Clean", "The app fixes columns and missing rows.", TEAL),
        ("03", "Track", "Each zone gets a live energy state.", NAVY_SOFT),
        ("04", "Analyse", "Waste, cost and carbon are calculated.", AMBER),
        ("05", "Report", "See results and download a report.", BLUE_DARK),
    ]
    card_w = 2.28
    gap = 0.2
    y = 2.0
    for i, (num, title, body, accent) in enumerate(steps):
        x = 0.62 + i * (card_w + gap)
        add_rect(slide, x, y, card_w, 2.5, BG, BORDER, radius=0.06)
        add_rect(slide, x, y, card_w, 0.07, accent, radius=0.5)
        add_rect(slide, x + 0.18, y + 0.24, 0.46, 0.46, accent, radius=0.5)
        add_text(slide, x + 0.18, y + 0.24, 0.46, 0.46, num, size=9.5, color=BG, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        add_text(slide, x + 0.18, y + 0.88, card_w - 0.36, 0.32, title, size=15, color=NAVY, bold=True)
        add_text(slide, x + 0.18, y + 1.32, card_w - 0.34, 0.9, body, size=9.5, color=MUTED, line_spacing=1.2)
        if i < len(steps) - 1:
            arrow = slide.shapes.add_shape(
                base.MSO_SHAPE.RIGHT_ARROW, Inches(x + card_w + 0.02), Inches(y + 1.05), Inches(0.16), Inches(0.3)
            )
            arrow.fill.solid()
            arrow.fill.fore_color.rgb = base.RGBColor(0xB8, 0xC9, 0xDB)
            arrow.line.fill.background()
            arrow.shadow.inherit = False

    add_rect(slide, 0.62, 4.8, 12.09, 0.5, NAVY, radius=0.5)
    add_text(
        slide, 0.9, 4.8, 11.5, 0.5,
        "The AI only suggests actions. A person always reviews and approves them.",
        size=10, color=BG, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
    )

    add_text(slide, 0.62, 5.55, 6.0, 0.24, "WHAT YOU GET", size=9, color=TEAL, bold=True)
    outputs = [
        ("Live dashboard", "Energy use for all four zones."),
        ("Cost & carbon", "Savings in rupees and CO₂."),
        ("Simple report", "Ready to download and share."),
    ]
    for i, (title, body) in enumerate(outputs):
        x = 0.62 + i * 4.11
        add_rect(slide, x, 5.86, 3.85, 0.9, SOFT, BORDER, radius=0.06)
        add_text(slide, x + 0.2, 5.98, 3.45, 0.26, title, size=10.5, color=NAVY, bold=True)
        add_text(slide, x + 0.2, 6.27, 3.45, 0.4, body, size=8.8, color=MUTED)
    return slide


# ------------------------------------------------------------------ 6 results
def slide_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "04  ·  Results & Impact",
        "What one sample day showed",
        "A full day of energy data, four zones, and clear savings.",
        6,
    )

    kpis = [
        ("Energy used", "79.97 kWh", "four zones", BLUE),
        ("Energy wasted", "9.05 kWh", "when rooms were empty", AMBER),
        ("Carbon", "33.59 kg CO₂e", "for the day", TEAL),
        ("Money wasted", "₹72.37", "avoidable cost", RED),
    ]
    for i, (label, value, note, accent) in enumerate(kpis):
        add_kpi(slide, 0.62 + i * 3.06, 1.86, 2.92, label, value, note, accent)

    add_rect(slide, 0.62, 3.24, 6.0, 3.62, SOFT, BORDER, radius=0.05)
    add_picture_fit(slide, ASSETS / "dashboard.png", 0.76, 3.38, 5.72, 3.2, border=False)
    add_text(slide, 0.78, 6.63, 5.7, 0.16, "The dashboard shows live energy use and alerts.", size=7.2, color=MUTED, italic=True)

    add_rect(slide, 6.8, 3.24, 5.91, 3.62, SOFT, BORDER, radius=0.05)
    add_text(slide, 7.02, 3.4, 5.4, 0.24, "THREE SIMPLE FINDINGS", size=8.5, color=AMBER, bold=True)
    findings = [
        ("HVAC uses the most", "57% of all energy.", BLUE),
        ("Lighting wastes the most", "88% of wasted energy.", AMBER),
        ("Waste has a real cost", "₹72.37 in just one day.", RED),
    ]
    for i, (title, body, accent) in enumerate(findings):
        y = 3.72 + i * 0.8
        add_rect(slide, 7.02, y, 5.47, 0.68, BG, BORDER, radius=0.06)
        add_rect(slide, 7.02, y, 0.05, 0.68, accent, radius=0.5)
        add_text(slide, 7.22, y + 0.1, 5.1, 0.24, title, size=10.5, color=NAVY, bold=True)
        add_text(slide, 7.22, y + 0.36, 5.1, 0.22, body, size=8.8, color=MUTED)

    add_rect(slide, 7.02, 6.16, 5.47, 0.5, TEAL_PALE, TEAL, radius=0.08, line_width=0.7)
    add_text(slide, 7.2, 6.16, 5.1, 0.5, "Start with: switch off lights after hours.", size=9.5, color=TEAL, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    return slide


# ------------------------------------------------------------------ 7 conclusion
def slide_conclusion(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide, "05  ·  Conclusion & Future Scope",
        "A simple prototype with clear results",
        "The app works end to end and can grow beyond one building.",
        7,
    )

    add_text(slide, 0.62, 1.9, 5.9, 0.24, "WHAT WE BUILT", size=9, color=TEAL, bold=True)
    add_bullets(
        slide, 0.62, 2.24, 5.95, 2.0,
        [
            ("One-file upload", "— reads CSV, Excel and JSON."),
            ("Four-zone tracking", "— clear energy use for each asset."),
            ("Waste alerts", "— shows excess energy and cost."),
            ("Simple report", "— results ready to share."),
        ],
        size=11, gap=10,
    )

    add_text(slide, 6.9, 1.9, 5.9, 0.24, "WHAT COMES NEXT", size=9, color=BLUE, bold=True)
    futures = [
        ("Live meters", "Read energy data automatically."),
        ("More buildings", "Track the whole campus, not one zone."),
        ("Energy forecast", "Predict tomorrow's use and cost."),
        ("Auto approvals", "Approve low-risk actions safely."),
    ]
    for i, (title, body) in enumerate(futures):
        y = 2.24 + i * 0.72
        add_rect(slide, 6.9, y, 5.81, 0.62, SOFT, BORDER, radius=0.06)
        add_text(slide, 7.08, y + 0.08, 5.45, 0.24, title, size=9.8, color=NAVY, bold=True)
        add_text(slide, 7.08, y + 0.32, 5.45, 0.22, body, size=8.4, color=MUTED)

    add_rect(slide, 0.62, 4.55, 5.95, 1.3, BLUE_PALE, radius=0.05)
    add_text(slide, 0.88, 4.7, 5.4, 0.22, "PROJECT OUTCOME", size=8.5, color=BLUE, bold=True)
    add_text(slide, 0.88, 4.98, 5.4, 0.7, "“One upload shows where energy is wasted — and what to do next.”", size=12.5, color=NAVY, bold=True, line_spacing=1.14)

    add_rect(slide, 0.62, 6.02, 12.09, 0.55, SOFT, BORDER, radius=0.05)
    add_text(
        slide, 0.9, 6.02, 11.5, 0.55,
        "Tested on a 24-hour sample from one campus zone. The same design can be extended to more buildings.",
        size=9, color=MUTED, italic=True, anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


# ------------------------------------------------------------------ 8 refs
def slide_refs(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, "06  ·  References", "References", "Sources and documentation used in the project.", 8)

    refs = [
        ("1", "Grieves, M., & Vickers, J. (2017). Digital Twin: Mitigating Unpredictable, Undesirable Emergent Behavior in Complex Systems. Springer."),
        ("2", "Tao, F., Zhang, H., Liu, A., & Nee, A. Y. C. (2019). Digital Twin in Industry: State-of-the-Art. IEEE Transactions on Industrial Informatics, 15(4)."),
        ("3", "Madni, A. M., Madni, C. C., & Lucero, S. D. (2019). Leveraging Digital Twin Technology in Model-Based Systems Engineering. Systems, 7(1)."),
        ("4", "Google. (2025). Gemini API documentation. https://ai.google.dev/gemini-api/docs"),
        ("5", "Streamlit. (2025). Streamlit documentation. https://docs.streamlit.io"),
        ("6", "Central Electricity Authority. (2023). CO₂ Baseline Database for the Indian Power Sector. Ministry of Power, Government of India."),
    ]
    for i, (num, ref) in enumerate(refs):
        col = i % 2
        row = i // 2
        x = 0.62 + col * 6.11
        y = 1.95 + row * 1.28
        add_rect(slide, x, y, 5.95, 1.1, SOFT, BORDER, radius=0.05)
        add_text(slide, x + 0.2, y + 0.16, 0.3, 0.24, num + ".", size=9.5, color=BLUE, bold=True)
        add_text(slide, x + 0.5, y + 0.14, 5.25, 0.86, ref, size=9, color=TEXT, line_spacing=1.16)

    add_rect(slide, 0.62, 6.15, 12.09, 0.42, BLUE_PALE, radius=0.5)
    add_text(
        slide, 0.9, 6.15, 11.5, 0.42,
        "Project repository: github.com/likhithvu13-afk/community-project",
        size=9, color=BLUE_DARK, bold=True, anchor=MSO_ANCHOR.MIDDLE,
    )
    return slide


# ------------------------------------------------------------------ 9 thanks
def slide_thanks(prs):
    base.slide_thanks(prs)


def main():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)

    slide_title(prs)
    slide_agenda(prs)
    slide_intro(prs)
    slide_problem(prs)
    slide_flow(prs)
    slide_results(prs)
    slide_conclusion(prs)
    slide_refs(prs)
    slide_thanks(prs)

    prs.core_properties.title = "Sustainable Energy Digital Twin (Simple)"
    prs.core_properties.subject = "Interdisciplinary Project Based Learning Presentation"
    prs.core_properties.author = "Likhith V U, Keerthana S, Deepika S M"
    prs.save(OUT)
    print(f"Saved {OUT} with {len(prs.slides)} slides")


if __name__ == "__main__":
    main()
