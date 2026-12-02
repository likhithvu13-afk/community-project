"""Generate the DSCE Community Project synopsis PDF."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "presentation_assets"
OUT = ROOT / "Community_Project_Synopsis.pdf"
LOGO = ASSETS / "dsce_logo.jpeg"

PAGE_W, PAGE_H = A4
LEFT = 50
RIGHT = 50
CONTENT_W = PAGE_W - LEFT - RIGHT  # 495 pt

BLACK = colors.black
GRID = colors.black
LABEL_W = 150
VALUE_W = CONTENT_W - LABEL_W

# ---------------------------------------------------------------------------
# Styles
# ---------------------------------------------------------------------------
BODY = ParagraphStyle(
    "Body",
    fontName="Times-Roman",
    fontSize=9.8,
    leading=12.6,
    alignment=TA_JUSTIFY,
    spaceAfter=0,
)
BODY_LEFT = ParagraphStyle("BodyLeft", parent=BODY, alignment=TA_LEFT)
BODY_BOLD = ParagraphStyle("BodyBold", parent=BODY, fontName="Times-Bold", fontSize=10.2)
TITLE_STYLE = ParagraphStyle(
    "TitleStyle", parent=BODY, fontName="Times-Bold", fontSize=11.2, leading=14, alignment=TA_LEFT
)
LABEL = ParagraphStyle(
    "Label",
    fontName="Times-Bold",
    fontSize=9.2,
    leading=11.2,
    alignment=TA_LEFT,
)
BULLET = ParagraphStyle(
    "Bullet",
    parent=BODY,
    leftIndent=11,
    bulletIndent=1,
    spaceAfter=2.2,
    alignment=TA_LEFT,
)
REF = ParagraphStyle(
    "Ref",
    parent=BODY,
    fontSize=8.5,
    leading=10.6,
    leftIndent=14,
    firstLineIndent=-14,
    spaceAfter=2.5,
    alignment=TA_LEFT,
)
STUDENT = ParagraphStyle(
    "Student",
    fontName="Times-Roman",
    fontSize=7.2,
    leading=8.6,
    alignment=TA_LEFT,
)
STUDENT_EMAIL = ParagraphStyle(
    "StudentEmail",
    fontName="Times-Roman",
    fontSize=6.2,
    leading=7.4,
    alignment=TA_LEFT,
)
STUDENT_HEAD = ParagraphStyle(
    "StudentHead",
    fontName="Times-Bold",
    fontSize=6.4,
    leading=7.6,
    alignment=TA_LEFT,
)

# ---------------------------------------------------------------------------
# Header / footer
# ---------------------------------------------------------------------------
def draw_logo(c: canvas.Canvas, x: float, y: float, w: float) -> None:
    if LOGO.exists():
        from reportlab.lib.utils import ImageReader

        img = ImageReader(str(LOGO))
        iw, ih = img.getSize()
        h = w * ih / iw
        c.drawImage(img, x, y, width=w, height=h, mask="auto")


def first_page(c: canvas.Canvas, doc) -> None:
    c.saveState()
    draw_logo(c, PAGE_W - RIGHT - 50, PAGE_H - 50, 50)

    c.setFillColor(BLACK)
    c.setFont("Times-Bold", 15.5)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 48, "DAYANANDA SAGAR COLLEGE OF ENGINEERING")
    c.setFont("Times-Italic", 9.8)
    c.drawCentredString(
        PAGE_W / 2,
        PAGE_H - 62,
        "Shavige Malleshwara Hills, Kumaraswamy Layout, Bengaluru-560078",
    )
    c.setFont("Times-Roman", 8.8)
    c.drawCentredString(
        PAGE_W / 2,
        PAGE_H - 74,
        "(An Autonomous Institution affiliated to VTU, Belagavi)",
    )
    c.setFont("Times-Bold", 11.8)
    c.drawCentredString(
        PAGE_W / 2,
        PAGE_H - 90,
        "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING",
    )

    c.setFont("Times-Roman", 7.8)
    c.drawString(LEFT, PAGE_H - 112, "Dept of CSE, DSCE")
    c.setFont("Times-Bold", 11.4)
    c.drawCentredString(PAGE_W / 2, PAGE_H - 129, "COMMUNITY PROJECT SYNOPSIS")
    c.setLineWidth(0.7)
    c.line(LEFT, PAGE_H - 140, PAGE_W - RIGHT, PAGE_H - 140)
    c.restoreState()


def later_page(c: canvas.Canvas, doc) -> None:
    c.saveState()
    c.setFont("Times-Bold", 9.2)
    c.drawString(LEFT, PAGE_H - 34, "DAYANANDA SAGAR COLLEGE OF ENGINEERING")
    c.setFont("Times-Roman", 8.4)
    c.drawRightString(PAGE_W - RIGHT, PAGE_H - 34, "Community Project Synopsis")
    c.setLineWidth(0.5)
    c.line(LEFT, PAGE_H - 42, PAGE_W - RIGHT, PAGE_H - 42)
    c.restoreState()


class NumberedCanvas(canvas.Canvas):
    """Canvas that prints Page X of Y after all pages are known."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total)
            super().showPage()
        super().save()

    def _draw_footer(self, total: int) -> None:
        self.saveState()
        self.setLineWidth(0.5)
        self.line(LEFT, 40, PAGE_W - RIGHT, 40)
        self.setFont("Times-Roman", 8)
        self.drawString(LEFT, 29, "Dept of CSE, DSCE")
        self.drawRightString(PAGE_W - RIGHT, 29, f"Page {self._pageNumber} of {total}")
        self.restoreState()


# ---------------------------------------------------------------------------
# Content helpers
# ---------------------------------------------------------------------------
def label(text: str) -> Paragraph:
    return Paragraph(text.upper().replace("\n", "<br/>"), LABEL)


def value(text: str, style=BODY) -> Paragraph:
    return Paragraph(text, style)


def bullets(items: list[str]) -> list:
    return [Paragraph(item, BULLET, bulletText="•") for item in items]


def student_table() -> Table:
    header = [
        Paragraph("NAME", STUDENT_HEAD),
        Paragraph("USN", STUDENT_HEAD),
        Paragraph("PHONE", STUDENT_HEAD),
        Paragraph("MAIL ID", STUDENT_HEAD),
    ]
    rows = [
        [
            Paragraph("Likhith V U", STUDENT),
            Paragraph("____________", STUDENT),
            Paragraph("____________", STUDENT),
            Paragraph("likhithvu13@gmail.com", STUDENT_EMAIL),
        ],
        [
            Paragraph("Keerthana S", STUDENT),
            Paragraph("____________", STUDENT),
            Paragraph("____________", STUDENT),
            Paragraph("keerthanasuresh055@gmail.com", STUDENT_EMAIL),
        ],
        [
            Paragraph("Deepika S M", STUDENT),
            Paragraph("____________", STUDENT),
            Paragraph("____________", STUDENT),
            Paragraph("deepusm2007@gmail.com", STUDENT_EMAIL),
        ],
    ]
    widths = [92, 78, 72, 103]
    t = Table([header] + rows, colWidths=widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.45, GRID),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
                ("TOPPADDING", (0, 0), (-1, -1), 2.0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2.0),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F2F2F2")),
            ]
        )
    )
    return t


def build_rows() -> list[list]:
    intro = (
        "Educational institutions operate large, always-on building loads across HVAC systems, "
        "lighting, computer laboratories and print zones. Much of this energy is consumed outside "
        "occupied hours, yet conventional meter-level dashboards rarely expose which asset is wasting "
        "energy, how much it costs, or what should be done next. Energy data is also fragmented across "
        "CSV, Excel and JSON exports with inconsistent column names, asset identifiers and zone labels, "
        "making manual analysis slow and error-prone."
        "<br/><br/>"
        "This community project addresses that gap with a Sustainable Energy Digital Twin: a working "
        "Streamlit application that converts a single uploaded telemetry file into a live, four-zone "
        "operating picture. The system standardises the data, learns robust per-zone baselines, maintains "
        "OFF/IDLE/ACTIVE twin states, and detects excess consumption during zero-occupancy intervals. It "
        "then quantifies energy, cost and CO<sub>2</sub>e impact, recommends a pre-approved corrective action, "
        "and requires a human operator to approve it before the result is recorded. A deterministic "
        "what-if simulator and an executive sustainability report complete the decision loop. The outcome "
        "is an explainable, auditable and safety-constrained energy intelligence platform that can be "
        "demonstrated on real campus data and extended to live IoT meters."
    )

    applications = bullets(
        [
            "<b>Campus energy management:</b> identify after-hours waste across HVAC, lighting, computers and printers.",
            "<b>Sustainability and carbon reporting:</b> convert metered energy into CO<sub>2</sub>e and cost metrics for institutional reports.",
            "<b>Facility operations:</b> prioritise maintenance and shutdown actions using zone-level alerts.",
            "<b>Scenario planning:</b> compare low-power, sleep and shutdown strategies before implementation.",
            "<b>Teaching and research:</b> demonstrate digital twin, time-series analytics, guardrailed AI and human-in-the-loop control.",
        ]
    )

    problem = [
        Paragraph(
            "Institutional buildings generate continuous energy telemetry, but the data rarely becomes "
            "timely operational action. Three gaps recur:",
            BODY_LEFT,
        ),
        Spacer(1, 2),
        Paragraph(
            "<b>1. Visibility:</b> meter-level totals hide which zone is active when occupancy is zero.",
            BULLET,
            bulletText="•",
        ),
        Paragraph(
            "<b>2. Consistency:</b> files arrive in different formats and column names, so manual mapping "
            "and threshold selection do not scale.",
            BULLET,
            bulletText="•",
        ),
        Paragraph(
            "<b>3. Trust:</b> unconstrained AI or automation can recommend unsafe actions or invent savings, "
            "while sustainability reports are assembled manually and lack traceability.",
            BULLET,
            bulletText="•",
        ),
        Spacer(1, 2),
        Paragraph(
            "The project must therefore deliver a single-file, automatic analysis workflow that is accurate "
            "per zone, explainable to operators, and safe enough for a human-approved recommendation.",
            BODY_LEFT,
        ),
    ]

    solution = [
        Paragraph(
            "A Streamlit-based digital twin with five integrated layers:",
            BODY_LEFT,
        ),
        Spacer(1, 2),
        Paragraph(
            "<b>Ingestion and standardisation:</b> one CSV/Excel/JSON upload; automatic format detection, "
            "column mapping, cleaning, deduplication and four-zone classification.",
            BULLET,
            bulletText="•",
        ),
        Paragraph(
            "<b>Twin and threshold engine:</b> robust median baselines; OFF/IDLE/ACTIVE states; per-zone "
            "warning and critical envelopes; occupancy-aware excess energy, cost and CO<sub>2</sub>e.",
            BULLET,
            bulletText="•",
        ),
        Paragraph(
            "<b>Guardrailed AI:</b> deterministic candidate actions; Gemini may select only from the allowed "
            "list; Pydantic schema validation; HVAC shutdown forbidden; deterministic fallback when no API "
            "key is available.",
            BULLET,
            bulletText="•",
        ),
        Paragraph(
            "<b>Human approval and reporting:</b> the operator approves a recommendation; approved savings "
            "flow into an executive sustainability report with projected estimates and two next steps.",
            BULLET,
            bulletText="•",
        ),
        Paragraph(
            "<b>Scenario and export:</b> deterministic one-hour what-if simulation and downloadable snapshot CSV.",
            BULLET,
            bulletText="•",
        ),
        Spacer(1, 2),
        Paragraph(
            "The design keeps thresholds and safety policy in backend configuration, so the UI never owns "
            "business logic.",
            BODY_LEFT,
        ),
    ]

    platform = [
        Paragraph("<b>Hardware:</b> standard laptop/desktop (8 GB RAM or higher) for development and "
                  "demonstration; optional IoT smart meters or Modbus/MQTT gateways for live telemetry in a "
                  "future pilot.", BULLET, bulletText="•"),
        Paragraph("<b>Software:</b> Python 3.14, Streamlit 1.66, pandas 3.1, Pydantic 2.14, google-genai 2.34, "
                  "openpyxl 3.1 and python-dotenv 1.2.", BULLET, bulletText="•"),
        Paragraph("<b>AI service:</b> Google Gemini 2.5 Flash API (optional; the deterministic fallback runs "
                  "without a key).", BULLET, bulletText="•"),
        Paragraph("<b>Data formats:</b> CSV, XLSX/XLSM and JSON.", BULLET, bulletText="•"),
        Paragraph("<b>Development environment:</b> Visual Studio Code, Git/GitHub, Windows 11 and a Python "
                  "virtual environment.", BULLET, bulletText="•"),
        Paragraph("<b>Execution:</b> Streamlit local server with a browser-based dashboard; project repository "
                  "at github.com/likhithvu13-afk/community-project.", BULLET, bulletText="•"),
    ]

    references = [
        Paragraph(
            "[1] International Energy Agency. <i>Energy Efficiency 2024</i>. IEA, Paris, 2024. "
            "https://www.iea.org/reports/energy-efficiency-2024",
            REF,
        ),
        Paragraph(
            "[2] U.S. Department of Energy. <i>Buildings Energy Data Book</i>. "
            "https://buildingsdatabook.eren.doe.gov/",
            REF,
        ),
        Paragraph(
            "[3] ASHRAE. <i>ANSI/ASHRAE/IES Standard 90.1-2022: Energy Standard for Sites and Buildings "
            "Except Low-Rise Residential Buildings</i>. 2022.",
            REF,
        ),
        Paragraph(
            "[4] Streamlit. <i>Streamlit Documentation</i>. https://docs.streamlit.io",
            REF,
        ),
        Paragraph(
            "[5] Google AI. <i>Gemini API Documentation</i>. https://ai.google.dev/gemini-api/docs",
            REF,
        ),
        Paragraph(
            "[6] Lu, Q., Xie, X., Parlikad, A. K., Schooling, J. M., &amp; Konstantinou, E. (2020). "
            "Digital twin-enabled anomaly detection for built asset monitoring in operation and maintenance. "
            "<i>Automation in Construction</i>, 118, 103277. https://doi.org/10.1016/j.autcon.2020.103277",
            REF,
        ),
    ]

    return [
        [label("Department"), value("Computer Science and Engineering")],
        [
            label("Title of the\nProject"),
            value(
                "Sustainable Energy Digital Twin: An AI-Powered Platform for Campus Energy Monitoring, "
                "Waste Detection and Sustainability Reporting",
                TITLE_STYLE,
            ),
        ],
        [label("Student Names/\nUSN/ Phone/ Mail\nID"), student_table()],
        [label("Project Timeline\n(Tentative Start date-\nEnd Date)"), value("August 2026 – November 2026 (16 weeks)")],
        [label("Project Guide"), value("Prof. ______________________________, Department of CSE, DSCE")],
        [
            label("Project - Domain"),
            value("Artificial Intelligence, Sustainable Energy, IoT and Digital Twin"),
        ],
        [label("Introduction"), value(intro)],
        [label("Application/s"), applications],
        [label("Project Problem\nStatement"), problem],
        [label("Proposed\nSolution"), solution],
        [
            label(
                "Platform that\nwill be used for\nimplementation\n(Name the hardware and\nSoftware tools and\n"
                "Development\nEnvironment\nthat you will be using\nfor implementation)"
            ),
            platform,
        ],
        [label("References"), references],
    ]


def build() -> None:
    doc = BaseDocTemplate(
        str(OUT),
        pagesize=A4,
        leftMargin=LEFT,
        rightMargin=RIGHT,
        topMargin=50,
        bottomMargin=50,
        title="Community Project Synopsis - Sustainable Energy Digital Twin",
        author="Likhith V U, Keerthana S, Deepika S M",
        subject="DSCE Department of Computer Science and Engineering - Community Project Synopsis",
    )

    first_frame = Frame(
        LEFT,
        50,
        CONTENT_W,
        PAGE_H - 140 - 50,
        id="first",
        leftPadding=0,
        rightPadding=0,
        topPadding=6,
        bottomPadding=0,
    )
    later_frame = Frame(
        LEFT,
        50,
        CONTENT_W,
        PAGE_H - 42 - 50,
        id="later",
        leftPadding=0,
        rightPadding=0,
        topPadding=8,
        bottomPadding=0,
    )
    doc.addPageTemplates(
        [
            PageTemplate(id="first", frames=[first_frame], onPage=first_page),
            PageTemplate(id="later", frames=[later_frame], onPage=later_page),
        ]
    )

    rows = build_rows()
    table = Table(rows, colWidths=[LABEL_W, VALUE_W], repeatRows=0)
    table.setStyle(
        TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), 0.6, GRID),
                ("VALIGN", (0, 0), (0, -1), "MIDDLE"),
                ("VALIGN", (1, 0), (1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (0, -1), 5),
                ("RIGHTPADDING", (0, 0), (0, -1), 5),
                ("LEFTPADDING", (1, 0), (1, -1), 6),
                ("RIGHTPADDING", (1, 0), (1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (1, 2), (1, 2), 0),
                ("RIGHTPADDING", (1, 2), (1, 2), 0),
                ("TOPPADDING", (1, 2), (1, 2), 0),
                ("BOTTOMPADDING", (1, 2), (1, 2), 0),
            ]
        )
    )

    story = [NextPageTemplate("later"), table]
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Saved {OUT}")


if __name__ == "__main__":
    build()
