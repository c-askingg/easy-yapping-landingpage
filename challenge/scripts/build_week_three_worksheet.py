"""Erzeugt das digital ausfüllbare Woche-3-Worksheet als kompakten Themen-Quickguide."""
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/worksheet-woche-3.pdf"
ILLUSTRATION = ROOT / "assets/images/worksheet-woche-3-themenpalette.png"
W, H = A4
X = 38
WIDTH = W - 2 * X
PINK = HexColor("#AB2E6C")
PINK_LIGHT = HexColor("#FCEBF2")
INK = HexColor("#171717")
LINE = HexColor("#E8B7CD")
FIELD = HexColor("#FFF8FB")

BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=11.5, leading=16, textColor=INK)
SMALL = ParagraphStyle("small", fontName="Helvetica", fontSize=9.6, leading=13, textColor=INK)


def footer(pdf, page):
    pdf.setStrokeColor(LINE)
    pdf.setLineWidth(.5)
    pdf.line(X, 31, W - X, 31)
    pdf.setFillColor(INK)
    pdf.setFont("Helvetica", 7.5)
    pdf.drawString(X, 18, "© ONE LIFE GMBH | EXPERTENBUCH AKADEMIE")
    pdf.drawRightString(W - X, 18, f"Woche 3 · {page}")


def header(pdf):
    pdf.setFillColor(PINK)
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(X, H - 32, "easy yapping  /  WOCHE 3")


def paragraph(pdf, text, style, top, width=WIDTH, x=X):
    item = Paragraph(text, style)
    _, height = item.wrap(width, 1000)
    item.drawOn(pdf, x, top - height)
    return top - height


def field(pdf, name, x, top, width, height, multiline=True):
    flags = 8392704 if multiline else 0
    pdf.acroForm.textfield(
        name=name,
        tooltip="Hier kannst du direkt schreiben.",
        x=x,
        y=top - height,
        width=width,
        height=height,
        borderWidth=.8,
        borderColor=LINE,
        fillColor=FIELD,
        textColor=INK,
        forceBorder=True,
        fontName="Helvetica",
        fontSize=10,
        fieldFlags=flags,
    )


def labelled_field(pdf, label, name, top, height=31):
    pdf.setFillColor(INK)
    pdf.setFont("Helvetica-Bold", 9.6)
    pdf.drawString(X, top, label)
    field(pdf, name, X, top - 9, WIDTH, height, multiline=False)
    return top - height - 22


def mindmap_card(pdf, title, name, x, top, width=205, height=78):
    pdf.setFillColor(white)
    pdf.setStrokeColor(LINE)
    pdf.setLineWidth(.8)
    pdf.roundRect(x, top - height, width, height, 9, fill=1, stroke=1)
    pdf.setFillColor(PINK)
    pdf.setFont("Helvetica-Bold", 9.2)
    pdf.drawString(x + 10, top - 15, title)
    field(pdf, name, x + 9, top - 25, width - 18, 42)


pdf = canvas.Canvas(str(OUT), pagesize=A4)
pdf.setTitle("easy yapping | Woche 3 | Quickguide: Deine Themenpalette")
pdf.setAuthor("EXPERTENBUCH Akademie")

# Seite 1: kurzer Einstieg, Themenauswahl und die gewünschte Illustration.
header(pdf)
pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 26)
pdf.drawString(X, H - 76, "Quickguide: Deine Themenpalette")
pdf.setStrokeColor(PINK)
pdf.setLineWidth(1.8)
pdf.line(X, H - 91, X + 335, H - 91)
pdf.drawImage(ImageReader(str(ILLUSTRATION)), 334, H - 220, width=194, height=130, mask="auto", preserveAspectRatio=True, anchor="c")

y = H - 132
for text in (
    "Deine authentische Themenpalette ist größer, als du vielleicht denkst.",
    "Sammle auf der nächsten Seite alles, worüber du gern sprechen kannst: fachlich, persönlich und mit deiner eigenen Haltung.",
    "Noch nicht sortieren. Erst einmal darf alles hinein, was zu dir, deinem Business und den Menschen passt, die du erreichen möchtest.",
):
    y = paragraph(pdf, text, BODY, y, width=285)
    y -= 13

card_top = 494
pdf.setFillColor(PINK_LIGHT)
pdf.roundRect(X, card_top - 84, WIDTH, 84, 10, fill=1, stroke=0)
pdf.setFillColor(INK)
pdf.setFont("Helvetica-Bold", 11)
pdf.drawString(X + 14, card_top - 19, "So geht's:")
pdf.setFont("Helvetica", 10)
pdf.drawString(X + 14, card_top - 39, "1. Mindmap ausfüllen.  2. Drei Themen auswählen.  3. Deinen nächsten Reel-Impuls notieren.")
pdf.drawString(X + 14, card_top - 59, "Die Felder sind direkt im PDF ausfüllbar.")

y = 370
pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 18)
pdf.drawString(X, y, "Meine drei Themen für die nächsten Reels")
y -= 28
pdf.setFillColor(INK)
pdf.setFont("Helvetica", 10.2)
pdf.drawString(X, y, "Komm nach deiner Mindmap hierher zurück und wähle aus, womit du starten möchtest.")
y -= 28
y = labelled_field(pdf, "Thema 1", "thema_1", y)
y = labelled_field(pdf, "Thema 2", "thema_2", y)
labelled_field(pdf, "Thema 3", "thema_3", y)
footer(pdf, 1)
pdf.showPage()

# Seite 2: die digitale Themen-Mindmap.
header(pdf)
pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 25)
pdf.drawString(X, H - 76, "Deine Themen-Mindmap")
pdf.setFillColor(INK)
pdf.setFont("Helvetica", 10.2)
pdf.drawString(X, H - 104, "Notiere Stichworte, konkrete Fragen, Geschichten oder Erfahrungen. Alles darf erst einmal hinein.")

center_x = W / 2
center_y = 405
pdf.setStrokeColor(LINE)
pdf.setLineWidth(1.4)
for start, end in (
    ((center_x, center_y + 55), (center_x, 575)),
    ((center_x - 53, center_y + 28), (245, 493)),
    ((center_x + 53, center_y + 28), (350, 493)),
    ((center_x - 48, center_y - 33), (245, 330)),
    ((center_x + 48, center_y - 33), (350, 330)),
):
    pdf.line(start[0], start[1], end[0], end[1])

mindmap_card(pdf, "Das weiß und kann ich", "wissen_und_koennen", 170, 655, width=255)
mindmap_card(pdf, "Dabei unterstütze ich Menschen", "unterstuetzung", 38, 540)
mindmap_card(pdf, "Diese Fragen höre ich oft", "haeufige_fragen", 352, 540)
mindmap_card(pdf, "Dafür stehe ich", "haltung", 38, 370)
mindmap_card(pdf, "Das prägt mich persönlich", "persoenlich", 352, 370)

pdf.setFillColor(PINK)
pdf.circle(center_x, center_y, 56, fill=1, stroke=0)
pdf.setFillColor(white)
pdf.setFont("Helvetica-Bold", 15)
pdf.drawCentredString(center_x, center_y + 7, "Meine")
pdf.drawCentredString(center_x, center_y - 12, "Themen")

pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 15)
pdf.drawString(X, 228, "Mein nächster Reel-Impuls")
pdf.setFillColor(INK)
pdf.setFont("Helvetica", 10)
pdf.drawString(X, 209, "Worüber möchte ich als Nächstes sprechen?")
field(pdf, "naechster_reel_impuls", X, 195, WIDTH, 95)
footer(pdf, 2)
pdf.showPage()
pdf.save()
print(f"Erstellt: {OUT}")
