"""Build an editable DSCE Community Project synopsis as a Word document."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "presentation_assets"
LOGO = ASSETS / "dsce_logo.jpeg"
OUT = ROOT / "Community_Project_Synopsis_Editable.docx"

FONT = "Times New Roman"
BODY_PT = 9.6
BODY_LEADING = 1.14


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------
def set_run(run, size=None, bold=None, italic=None, color=None, font=FONT):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_run(paragraph, text, size=None, bold=None, italic=None, color=None, font=FONT):
    run = paragraph.add_run(text)
    set_run(run, size, bold, italic, color, font)
    return run


def para(
    container,
    text="",
    size=BODY_PT,
    bold=False,
    italic=False,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_before=0,
    space_after=0,
    line_spacing=BODY_LEADING,
    left_indent=None,
    first_line_indent=None,
):
    p = container.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    if left_indent is not None:
        pf.left_indent = Inches(left_indent)
    if first_line_indent is not None:
        pf.first_line_indent = Inches(first_line_indent)
    if text:
        add_run(p, text, size=size, bold=bold, italic=italic)
    return p


def add_rich_paragraph(
    container,
    parts,
    size=BODY_PT,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_after=0,
    bullet=False,
    left_indent=None,
):
    p = container.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = BODY_LEADING
    if bullet:
        pf.left_indent = Inches(0.18)
        pf.first_line_indent = Inches(-0.13)
        add_run(p, "•  ", size=size)
    elif left_indent is not None:
        pf.left_indent = Inches(left_indent)
    for text, bold in parts:
        add_run(p, text, size=size, bold=bold)
    return p


def set_cell_margins(cell, top=0.055, start=0.075, bottom=0.055, end=0.075):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{tag}"))
        if node is None:
            node = OxmlElement(f"w:{tag}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(int(value * 1440)))
        node.set(qn("w:type"), "dxa")


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_table_borders(table, sz=6):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), str(sz))
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "000000")
        borders.append(element)
    tbl_pr.append(borders)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def set_row_height(row, inches):
    row.height = Inches(inches)
    row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST


def set_paragraph_bottom_border(paragraph, sz=6):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "000000")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def add_page_field(paragraph, instr: str, placeholder: str = "1", size=8):
    run = paragraph.add_run()
    set_run(run, size=size)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = f" {instr} "
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_text)
    run._r.append(fld_sep)
    text_run = paragraph.add_run(placeholder)
    set_run(text_run, size=size)
    end_run = paragraph.add_run()
    set_run(end_run, size=size)
    end_run._r.append(fld_end)


def add_right_tab(paragraph, position_inches):
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Inches(position_inches), WD_TAB_ALIGNMENT.RIGHT
    )


# ---------------------------------------------------------------------------
# Header / footer
# ---------------------------------------------------------------------------
def build_first_header(section):
    header = section.first_page_header
    header.is_linked_to_previous = False

    # Logo right-aligned above the college name.
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    if LOGO.exists():
        p.add_run().add_picture(str(LOGO), width=Inches(0.62))

    p = header.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    add_run(p, "DAYANANDA SAGAR COLLEGE OF ENGINEERING", size=15.5, bold=True)

    p = header.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    add_run(p, "Shavige Malleshwara Hills, Kumaraswamy Layout, Bengaluru-560078", size=9.2, italic=True)

    p = header.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(1)
    add_run(p, "(An Autonomous Institution affiliated to VTU, Belagavi)", size=8.6)

    p = header.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(3)
    add_run(p, "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING", size=11.5, bold=True)

    p = header.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    add_run(p, "Dept of CSE, DSCE", size=7.8)

    p = header.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    add_run(p, "COMMUNITY PROJECT SYNOPSIS", size=11.5, bold=True)
    set_paragraph_bottom_border(p, sz=6)


def build_later_header(section):
    header = section.header
    header.is_linked_to_previous = False
    p = header.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    add_right_tab(p, 6.87)
    add_run(p, "DAYANANDA SAGAR COLLEGE OF ENGINEERING", size=9, bold=True)
    add_run(p, "\tCommunity Project Synopsis", size=8.4)
    set_paragraph_bottom_border(p, sz=4)


def build_footer(footer):
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    add_right_tab(p, 6.87)
    add_run(p, "Dept of CSE, DSCE", size=8)
    add_run(p, "\tPage ", size=8)
    add_page_field(p, "PAGE", "1", 8)
    add_run(p, " of ", size=8)
    add_page_field(p, "NUMPAGES", "1", 8)


# ---------------------------------------------------------------------------
# Table helpers
# ---------------------------------------------------------------------------
def label_cell(cell, text):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    set_cell_margins(cell)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    lines = text.upper().split("\n")
    for i, line in enumerate(lines):
        if i:
            p.add_run().add_break()
        add_run(p, line, size=9.0, bold=True)


def value_cell(cell):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    set_cell_margins(cell)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = BODY_LEADING
    return p


def add_student_table(cell):
    set_cell_margins(cell, top=0, start=0, bottom=0, end=0)
    # Remove the initial empty paragraph's spacing.
    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.line_spacing = 1.0
    for run in p0.runs:
        run.font.size = Pt(1)

    widths = [1.28, 1.08, 0.98, 1.61]
    table = cell.add_table(rows=4, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    set_table_borders(table, sz=4)
    for row in table.rows:
        set_row_height(row, 0.25)

    headers = ["NAME", "USN", "PHONE", "MAIL ID"]
    for i, text in enumerate(headers):
        c = table.cell(0, i)
        c.width = Inches(widths[i])
        set_cell_margins(c, 0.02, 0.04, 0.02, 0.04)
        set_cell_shading(c, "F2F2F2")
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_run(p, text, size=6.5, bold=True)

    for r in range(1, 4):
        for c_idx in range(4):
            c = table.cell(r, c_idx)
            c.width = Inches(widths[c_idx])
            set_cell_margins(c, 0.02, 0.04, 0.02, 0.04)
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            add_run(p, "", size=7.2)


def add_section_row(table, label, content_builder, min_height=0.3):
    row = table.add_row()
    set_row_cant_split(row)
    set_row_height(row, min_height)
    label_cell(row.cells[0], label)
    p = value_cell(row.cells[1])
    content_builder(row.cells[1], p)
    return row


def add_text_value(cell, paragraph, text, size=BODY_PT, bold=False):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_run(paragraph, text, size=size, bold=bold)


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
INTRO = (
    "Educational institutions operate large, always-on building loads across HVAC systems, lighting, "
    "computer laboratories and print zones. Much of this energy is consumed outside occupied hours, yet "
    "conventional meter-level dashboards rarely expose which asset is wasting energy, how much it costs, "
    "or what should be done next. Energy data is also fragmented across CSV, Excel and JSON exports with "
    "inconsistent column names, asset identifiers and zone labels, making manual analysis slow and "
    "error-prone."
)
INTRO_2 = (
    "This community project addresses that gap with a Sustainable Energy Digital Twin: a working Streamlit "
    "application that converts a single uploaded telemetry file into a live, four-zone operating picture. "
    "The system standardises the data, learns robust per-zone baselines, maintains OFF/IDLE/ACTIVE twin "
    "states, and detects excess consumption during zero-occupancy intervals. It then quantifies energy, cost "
    "and CO\u2082e impact, recommends a pre-approved corrective action, and requires a human operator to approve "
    "it before the result is recorded. A deterministic what-if simulator and an executive sustainability "
    "report complete the decision loop. The outcome is an explainable, auditable and safety-constrained "
    "energy intelligence platform that can be demonstrated on real campus data and extended to live IoT "
    "meters."
)

APPLICATIONS = [
    ("Campus energy management:", " identify after-hours waste across HVAC, lighting, computers and printers."),
    ("Sustainability and carbon reporting:", " convert metered energy into CO\u2082e and cost metrics for institutional reports."),
    ("Facility operations:", " prioritise maintenance and shutdown actions using zone-level alerts."),
    ("Scenario planning:", " compare low-power, sleep and shutdown strategies before implementation."),
    ("Teaching and research:", " demonstrate digital twin, time-series analytics, guardrailed AI and human-in-the-loop control."),
]

PROBLEM_INTRO = (
    "Institutional buildings generate continuous energy telemetry, but the data rarely becomes timely "
    "operational action. Three gaps recur:"
)
PROBLEM_POINTS = [
    ("1. Visibility:", " meter-level totals hide which zone is active when occupancy is zero."),
    ("2. Consistency:", " files arrive in different formats and column names, so manual mapping and threshold selection do not scale."),
    ("3. Trust:", " unconstrained AI or automation can recommend unsafe actions or invent savings, while sustainability reports are assembled manually and lack traceability."),
]
PROBLEM_CLOSE = (
    "The project must therefore deliver a single-file, automatic analysis workflow that is accurate per "
    "zone, explainable to operators, and safe enough for a human-approved recommendation."
)

SOLUTION_INTRO = "A Streamlit-based digital twin with five integrated layers:"
SOLUTION_POINTS = [
    ("Ingestion and standardisation:", " one CSV/Excel/JSON upload; automatic format detection, column mapping, cleaning, deduplication and four-zone classification."),
    ("Twin and threshold engine:", " robust median baselines; OFF/IDLE/ACTIVE states; per-zone warning and critical envelopes; occupancy-aware excess energy, cost and CO\u2082e."),
    ("Guardrailed AI:", " deterministic candidate actions; Gemini may select only from the allowed list; Pydantic schema validation; HVAC shutdown forbidden; deterministic fallback when no API key is available."),
    ("Human approval and reporting:", " the operator approves a recommendation; approved savings flow into an executive sustainability report with projected estimates and two next steps."),
    ("Scenario and export:", " deterministic one-hour what-if simulation and downloadable snapshot CSV."),
]
SOLUTION_CLOSE = (
    "The design keeps thresholds and safety policy in backend configuration, so the UI never owns business logic."
)

PLATFORM_POINTS = [
    ("Hardware:", " standard laptop/desktop (8 GB RAM or higher) for development and demonstration; optional IoT smart meters or Modbus/MQTT gateways for live telemetry in a future pilot."),
    ("Software:", " Python 3.14, Streamlit 1.66, pandas 3.1, Pydantic 2.14, google-genai 2.34, openpyxl 3.1 and python-dotenv 1.2."),
    ("AI service:", " Google Gemini 2.5 Flash API (optional; the deterministic fallback runs without a key)."),
    ("Data formats:", " CSV, XLSX/XLSM and JSON."),
    ("Development environment:", " Visual Studio Code, Git/GitHub, Windows 11 and a Python virtual environment."),
    ("Execution:", " Streamlit local server with a browser-based dashboard; project repository at github.com/likhithvu13-afk/community-project."),
]

REFERENCES = [
    "[1] International Energy Agency. Energy Efficiency 2024. IEA, Paris, 2024. https://www.iea.org/reports/energy-efficiency-2024",
    "[2] U.S. Department of Energy. Buildings Energy Data Book. https://buildingsdatabook.eren.doe.gov/",
    "[3] ASHRAE. ANSI/ASHRAE/IES Standard 90.1-2022: Energy Standard for Sites and Buildings Except Low-Rise Residential Buildings. 2022.",
    "[4] Streamlit. Streamlit Documentation. https://docs.streamlit.io",
    "[5] Google AI. Gemini API Documentation. https://ai.google.dev/gemini-api/docs",
    "[6] Lu, Q., Xie, X., Parlikad, A. K., Schooling, J. M., & Konstantinou, E. (2020). Digital twin-enabled anomaly detection for built asset monitoring in operation and maintenance. Automation in Construction, 118, 103277. https://doi.org/10.1016/j.autcon.2020.103277",
]


def build() -> None:
    doc = Document()

    # Page setup.
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Inches(0.69)
    section.right_margin = Inches(0.69)
    section.top_margin = Inches(0.38)
    section.bottom_margin = Inches(0.5)
    section.header_distance = Inches(0.22)
    section.footer_distance = Inches(0.22)
    section.different_first_page_header_footer = True

    # Base style.
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(BODY_PT)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = BODY_LEADING

    build_first_header(section)
    build_later_header(section)
    build_footer(section.first_page_footer)
    build_footer(section.footer)

    # Table.
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False
    set_table_borders(table, sz=6)
    table.columns[0].width = Inches(1.96)
    table.columns[1].width = Inches(4.91)

    # Department.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Department")
    add_text_value(row.cells[1], value_cell(row.cells[1]), "Computer Science and Engineering")

    # Title.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Title of the\nProject")
    p = value_cell(row.cells[1])
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_run(
        p,
        "Sustainable Energy Digital Twin: An AI-Powered Platform for Campus Energy Monitoring, Waste "
        "Detection and Sustainability Reporting",
        size=11.0,
        bold=True,
    )

    # Students.
    row = table.add_row()
    set_row_cant_split(row)
    set_row_height(row, 1.0)
    label_cell(row.cells[0], "Student Names/\nUSN/ Phone/ Mail\nID")
    add_student_table(row.cells[1])

    # Timeline.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Project Timeline\n(Tentative Start date-\nEnd Date)")
    add_text_value(row.cells[1], value_cell(row.cells[1]), "August 2026 – November 2026 (16 weeks)")

    # Guide.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Project Guide")
    add_text_value(row.cells[1], value_cell(row.cells[1]), "")

    # Domain.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Project - Domain")
    add_text_value(row.cells[1], value_cell(row.cells[1]), "Artificial Intelligence, Sustainable Energy, IoT and Digital Twin")

    # Introduction.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Introduction")
    p = value_cell(row.cells[1])
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_run(p, INTRO, size=BODY_PT)
    p2 = row.cells[1].add_paragraph()
    p2.paragraph_format.space_before = Pt(3)
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = BODY_LEADING
    p2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    add_run(p2, INTRO_2, size=BODY_PT)

    # Applications.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Application/s")
    p = value_cell(row.cells[1])
    p.paragraph_format.space_after = Pt(0)
    for i, (lead, detail) in enumerate(APPLICATIONS):
        add_rich_paragraph(
            row.cells[1],
            [(lead, True), (detail, False)],
            bullet=True,
            space_after=2.5 if i < len(APPLICATIONS) - 1 else 0,
        )

    # Problem statement.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Project Problem\nStatement")
    p = value_cell(row.cells[1])
    add_run(p, PROBLEM_INTRO, size=BODY_PT)
    for lead, detail in PROBLEM_POINTS:
        add_rich_paragraph(row.cells[1], [(lead, True), (detail, False)], bullet=True, space_after=2.5)
    add_rich_paragraph(row.cells[1], [(PROBLEM_CLOSE, False)], space_after=0)

    # Proposed solution.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "Proposed\nSolution")
    p = value_cell(row.cells[1])
    add_run(p, SOLUTION_INTRO, size=BODY_PT)
    for lead, detail in SOLUTION_POINTS:
        add_rich_paragraph(row.cells[1], [(lead, True), (detail, False)], bullet=True, space_after=2.5)
    add_rich_paragraph(row.cells[1], [(SOLUTION_CLOSE, False)], space_after=0)

    # Platform.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(
        row.cells[0],
        "Platform that\nwill be used for\nimplementation\n(Name the hardware and\nSoftware tools and\nDevelopment\nEnvironment\nthat you will be using\nfor implementation)",
    )
    p = value_cell(row.cells[1])
    for i, (lead, detail) in enumerate(PLATFORM_POINTS):
        add_rich_paragraph(
            row.cells[1],
            [(lead, True), (detail, False)],
            bullet=True,
            space_after=2.5 if i < len(PLATFORM_POINTS) - 1 else 0,
        )

    # References.
    row = table.add_row()
    set_row_cant_split(row)
    label_cell(row.cells[0], "References")
    p = value_cell(row.cells[1])
    for i, ref in enumerate(REFERENCES):
        p = row.cells[1].add_paragraph() if i else p
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2.5 if i < len(REFERENCES) - 1 else 0)
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.left_indent = Inches(0.16)
        p.paragraph_format.first_line_indent = Inches(-0.16)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        add_run(p, ref, size=8.3)

    # Ensure page fields update when the document opens.
    settings = doc.settings.element
    update_fields = OxmlElement("w:updateFields")
    update_fields.set(qn("w:val"), "true")
    settings.append(update_fields)

    doc.core_properties.title = "Community Project Synopsis - Sustainable Energy Digital Twin"
    doc.core_properties.subject = "DSCE Department of Computer Science and Engineering"
    doc.core_properties.author = "Community Project Team"

    doc.save(OUT)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    build()
