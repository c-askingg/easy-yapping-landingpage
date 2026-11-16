"""Erzeugt das digital ausfüllbare Woche-3-Worksheet zu den Content-Säulen."""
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
pdf.setTitle("easy yapping | Woche 3 | Worksheet: Deine Content-Säulen")
pdf.setAuthor("EXPERTENBUCH Akademie")

# Seite 1: kurzer Einstieg, Themenauswahl und die gewünschte Illustration.
header(pdf)
pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 26)
pdf.drawString(X, H - 76, "Worksheet: Deine Content-Säulen")
pdf.setStrokeColor(PINK)
pdf.setLineWidth(1.8)
pdf.line(X, H - 91, X + 335, H - 91)
pdf.drawImage(ImageReader(str(ILLUSTRATION)), 334, H - 220, width=194, height=130, mask="auto", preserveAspectRatio=True, anchor="c")

y = H - 132
for text in (
    "Dieses Worksheet hilft dir, die Themen zu entdecken, für die du im Außen stehen möchtest.",
    "Du arbeitest hier nicht an einzelnen Reel-Ideen. Du entwickelst eine Themenlandkarte, die fachlich, persönlich und unverwechselbar zu dir passt.",
    "Nutze die Mindmap auf der nächsten Seite: erst sammeln, dann deine drei Content-Säulen auswählen.",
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
pdf.drawString(X + 14, card_top - 39, "1. Mindmap ausfüllen.  2. Drei Content-Säulen auswählen.  3. Deine Positionierung festhalten.")
pdf.drawString(X + 14, card_top - 59, "Die Felder sind direkt im PDF ausfüllbar.")

y = 370
pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 18)
pdf.drawString(X, y, "Meine drei Content-Säulen")
y -= 28
pdf.setFillColor(INK)
pdf.setFont("Helvetica", 10.2)
pdf.drawString(X, y, "Komm nach deiner Mindmap hierher zurück und wähle die Themen, die deine Sichtbarkeit langfristig prägen sollen.")
y -= 28
y = labelled_field(pdf, "Content-Säule 1", "content_saeule_1", y)
y = labelled_field(pdf, "Content-Säule 2", "content_saeule_2", y)
labelled_field(pdf, "Content-Säule 3", "content_saeule_3", y)
footer(pdf, 1)
pdf.showPage()

# Seite 2: die digitale Themen-Mindmap.
header(pdf)
pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 25)
pdf.drawString(X, H - 76, "Deine Themenlandkarte")
pdf.setFillColor(INK)
pdf.setFont("Helvetica", 10.2)
pdf.drawString(X, H - 104, "Notiere Fachwissen, Fragen, Erfahrungen und Haltungen, die Menschen mit dir verbinden sollen.")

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

mindmap_card(pdf, "Was ich fachlich mitbringe", "fachwissen", 170, 655, width=255)
mindmap_card(pdf, "Menschen und Themen, die ich begleite", "begleitung", 38, 540)
mindmap_card(pdf, "Fragen und Hürden, die ich oft sehe", "fragen_und_huerden", 352, 540)
mindmap_card(pdf, "Meine Haltung und mein Blick auf die Dinge", "haltung", 38, 370)
mindmap_card(pdf, "Erfahrungen, Interessen und mein Alltag", "persoenlich", 352, 370)

pdf.setFillColor(PINK)
pdf.circle(center_x, center_y, 56, fill=1, stroke=0)
pdf.setFillColor(white)
pdf.setFont("Helvetica-Bold", 15)
pdf.drawCentredString(center_x, center_y + 7, "Meine")
pdf.drawCentredString(center_x, center_y - 12, "Themen")

pdf.setFillColor(PINK)
pdf.setFont("Helvetica-Bold", 15)
pdf.drawString(X, 228, "Dafür möchte ich stehen")
pdf.setFillColor(INK)
pdf.setFont("Helvetica", 10)
pdf.drawString(X, 209, "Wenn jemand neu auf mein Profil kommt, soll klar werden: Dafür stehe ich.")
field(pdf, "dafuer_moechte_ich_stehen", X, 195, WIDTH, 95)
footer(pdf, 2)
pdf.showPage()
pdf.save()
print(f"Erstellt: {OUT}")
