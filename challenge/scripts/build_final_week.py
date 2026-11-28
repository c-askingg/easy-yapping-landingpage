"""Erzeugt das A4-PDF der Tagesaufgaben für die Finalwoche ohne Textänderungen."""
from pathlib import Path
import html
import json

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "content/finalwoche.json").read_text(encoding="utf-8"))
OUT = ROOT / "assets/easy-yapping_Finalwoche_Tagesaufgaben.pdf"

PAGE_WIDTH, PAGE_HEIGHT = A4
MARGIN = 34
CONTENT_WIDTH = PAGE_WIDTH - (2 * MARGIN)
PINK = HexColor("#AB2E6C")
INK = HexColor("#141414")

STYLES = {
    "heading": ParagraphStyle("heading", fontName="Helvetica-Bold", fontSize=12, leading=15.5, textColor=PINK),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.2, leading=13.1, textColor=INK),
    "example": ParagraphStyle("example", fontName="Helvetica", fontSize=10.2, leading=13.1, textColor=INK),
}


def make_block(task):
    items = [("heading", f"Tag {task['day']} · {task['title']}")]
    items.extend(("body", paragraph) for paragraph in task["paragraphs"])
    if task.get("example"):
        items.append(("example", f"Beispiel: {task['example']}"))
    block = []
    for kind, text in items:
        paragraph = Paragraph(html.escape(text), STYLES[kind])
        _, height = paragraph.wrap(CONTENT_WIDTH, 1000)
        block.append((paragraph, height))
    return block


def footer(pdf):
    pdf.setFillColor(INK)
    pdf.setFont("Helvetica", 7.5)
    pdf.drawString(MARGIN, 19, "© ONE LIFE GMBH | EXPERTENBUCH AKADEMIE")
    pdf.drawRightString(PAGE_WIDTH - MARGIN, 19, "Finalwoche")


pdf = canvas.Canvas(str(OUT), pagesize=A4)
pdf.setTitle("easy yapping | Finalwoche | Tagesaufgaben")
pdf.setAuthor("EXPERTENBUCH Akademie")

pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 10)
pdf.drawString(MARGIN, PAGE_HEIGHT - 32, "easy yapping  /  FINALWOCHE")
pdf.setFont("Helvetica-Bold", 22)
pdf.drawString(MARGIN, PAGE_HEIGHT - 68, DATA["title"])

y = PAGE_HEIGHT - 105
for task in DATA["tasks"]:
    block = make_block(task)
    for paragraph, height in block:
        paragraph.drawOn(pdf, MARGIN, y - height)
        y -= height + 4
    y -= 15

footer(pdf)
pdf.showPage()
pdf.save()
print(f"Erstellt: {OUT}")
