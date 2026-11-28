"""Erzeugt den digital ausfuellbaren Entwurf des easy-yapping-Abschluss-Workbooks."""
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/easy-yapping_Abschluss-Workbook.pdf"
FONT_ROOT = Path("/Users/chris/Documents/MAX OS/Technische Repositories/NEXT-CHAPTER-Landingpage/assets/fonts")
COVER_SKETCH = ROOT / "assets/images/final-workbook-sketchnote-cover-entwurf.png"
ROUTINE_SKETCH = ROOT / "assets/images/final-workbook-sketchnote-routine-entwurf.png"
RECYCLING_SKETCH = ROOT / "assets/images/final-workbook-sketchnote-recycling-entwurf.png"
W, H = A4
X = 38
WIDTH = W - (2 * X)
PINK = HexColor("#AB2E6C")
PINK_LIGHT = HexColor("#FCEBF2")
PINK_PALE = HexColor("#FFF8FB")
INK = HexColor("#171717")
LINE = HexColor("#E8B7CD")
GREY = HexColor("#6B6266")

pdfmetrics.registerFont(TTFont("Montserrat", str(FONT_ROOT / "Montserrat-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Montserrat-Bold", str(FONT_ROOT / "Montserrat-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Raleway", str(FONT_ROOT / "Raleway-Regular.ttf")))
pdfmetrics.registerFont(TTFont("Raleway-SemiBold", str(FONT_ROOT / "Raleway-SemiBold.ttf")))
pdfmetrics.registerFont(TTFont("Raleway-Bold", str(FONT_ROOT / "Raleway-Bold.ttf")))

BODY = ParagraphStyle("body", fontName="Montserrat", fontSize=10.1, leading=14.2, textColor=INK)
SMALL = ParagraphStyle("small", fontName="Montserrat", fontSize=8.45, leading=11.1, textColor=INK)
CARD = ParagraphStyle("card", fontName="Montserrat", fontSize=9.25, leading=12.5, textColor=INK)
COVER_LEAD = ParagraphStyle("cover_lead", fontName="Montserrat", fontSize=12.6, leading=16.8, textColor=INK)


def footer(pdf, page):
    pdf.setFillColor(INK)
    pdf.rect(0, 0, W, 13, fill=1, stroke=0)
    pdf.setFillColor(white)
    pdf.setFont("Montserrat", 6.2)
    pdf.drawString(X, 4, "© ONE LIFE GMBH | EXPERTENBUCH AKADEMIE")
    pdf.drawRightString(W - X, 4, f"easy yapping Workbook · {page}")


def chapter_header(pdf, page, label, title, subtitle=None):
    pdf.setFillColor(PINK)
    pdf.setFont("Montserrat-Bold", 8.8)
    pdf.drawString(X, H - 32, f"easy yapping  /  {label.upper()}")
    pdf.setFont("Raleway-Bold", 24)
    pdf.drawString(X, H - 76, title)
    pdf.setLineWidth(1.8)
    pdf.line(X, H - 91, min(W - X, X + 402), H - 91)
    if subtitle:
        paragraph(pdf, subtitle, BODY, H - 113)
    footer(pdf, page)


def paragraph(pdf, text, style, top, width=WIDTH, x=X):
    item = Paragraph(text, style)
    _, height = item.wrap(width, 1000)
    item.drawOn(pdf, x, top - height)
    return top - height


def text_field(pdf, name, x, top, width, height, multiline=True, size=9.4):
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
        fillColor=PINK_PALE,
        textColor=INK,
        forceBorder=True,
        # AcroForm-Eingabefelder erlauben hier nur PDF-Standardfonts.
        # Montserrat/Raleway bleiben für das sichtbare Workbook-Design eingebettet.
        fontName="Helvetica",
        fontSize=size,
        fieldFlags=flags,
    )


def label(pdf, text, x, top):
    pdf.setFillColor(INK)
    pdf.setFont("Montserrat-Bold", 8.7)
    pdf.drawString(x, top, text)


def labelled_field(pdf, text, name, top, height=48, x=X, width=WIDTH, multiline=True):
    label(pdf, text, x, top)
    text_field(pdf, name, x, top - 10, width, height, multiline=multiline)
    return top - height - 25


def card(pdf, x, top, width, height, title, text, shade=PINK_LIGHT):
    pdf.setFillColor(shade)
    pdf.roundRect(x, top - height, width, height, 10, fill=1, stroke=0)
    pdf.setFillColor(PINK)
    pdf.setFont("Raleway-SemiBold", 11.2)
    pdf.drawString(x + 13, top - 19, title)
    paragraph(pdf, text, CARD, top - 31, width=width - 26, x=x + 13)


def numbered_step(pdf, number, text, x, top, width):
    pdf.setFillColor(PINK)
    pdf.circle(x + 10, top - 9, 10, fill=1, stroke=0)
    pdf.setFillColor(white)
    pdf.setFont("Montserrat-Bold", 8.1)
    pdf.drawCentredString(x + 10, top - 12, str(number))
    paragraph(pdf, text, CARD, top, width=width - 27, x=x + 25)


def sketch(pdf, path, x, y, width, height):
    """Setzt eine freigestellte Sketchnote ein, ohne sie zu beschneiden."""
    pdf.drawImage(
        ImageReader(str(path)), x, y, width=width, height=height,
        mask="auto", preserveAspectRatio=True, anchor="c",
    )


def cover_sketch(pdf):
    """Leitgrafik im reduzierten Sketchnote-Stil: Sprechblase, Linie, Notiz."""
    cx, cy = 408, 305
    pdf.setFillColor(PINK_LIGHT)
    pdf.circle(cx + 4, cy - 5, 111, fill=1, stroke=0)
    pdf.setStrokeColor(INK)
    pdf.setFillColor(white)
    pdf.setLineWidth(2.3)
    pdf.roundRect(cx - 91, cy - 4, 112, 62, 15, fill=1, stroke=1)
    pdf.setLineWidth(1.7)
    pdf.line(cx - 56, cy - 4, cx - 71, cy - 25)
    pdf.line(cx - 71, cy - 25, cx - 47, cy - 18)
    pdf.setFillColor(PINK)
    pdf.circle(cx - 58, cy + 26, 6.2, fill=1, stroke=0)
    pdf.circle(cx - 36, cy + 27, 6.2, fill=1, stroke=0)
    pdf.circle(cx - 14, cy + 26, 6.2, fill=1, stroke=0)
    pdf.setFillColor(white)
    pdf.setStrokeColor(INK)
    pdf.setLineWidth(2.1)
    pdf.roundRect(cx + 25, cy - 64, 81, 71, 9, fill=1, stroke=1)
    for dy in (cy - 14, cy - 33, cy - 52):
        pdf.setFillColor(PINK)
        pdf.circle(cx + 44, dy, 2.6, fill=1, stroke=0)
        pdf.setStrokeColor(INK)
        pdf.setLineWidth(1.35)
        pdf.line(cx + 54, dy, cx + 88, dy)
    pdf.setStrokeColor(PINK)
    pdf.setDash(2, 3)
    pdf.setLineWidth(1.8)
    pdf.bezier(cx - 8, cy - 6, cx + 0, cy - 33, cx + 25, cy - 42, cx + 38, cy - 46)
    pdf.setDash()
    pdf.setFillColor(PINK)
    pdf.setFont("Raleway-SemiBold", 8.7)
    pdf.drawCentredString(cx, cy - 128, "sprechen · teilen · dranbleiben")
    # Zurückhaltende Sketchnote-Akzente.
    pdf.setStrokeColor(PINK)
    pdf.setLineWidth(1.6)
    pdf.line(cx - 104, cy + 79, cx - 94, cy + 98)
    pdf.line(cx - 104, cy + 98, cx - 94, cy + 79)
    pdf.line(cx - 109, cy + 88.5, cx - 89, cy + 88.5)
    pdf.line(cx - 99, cy + 78.5, cx - 99, cy + 98.5)
    pdf.setStrokeColor(INK)
    pdf.bezier(cx + 98, cy + 87, cx + 105, cy + 96, cx + 115, cy + 88, cx + 120, cy + 76)
    pdf.bezier(cx + 120, cy + 76, cx + 126, cy + 89, cx + 137, cy + 96, cx + 143, cy + 87)


def routine_sketch(pdf, x, y):
    """Mini-Sketchnote: drei unaufgeregte Wege in die Routine."""
    import math
    pdf.setFillColor(PINK_LIGHT)
    pdf.setStrokeColor(INK)
    pdf.setLineWidth(1.6)
    pdf.circle(x, y, 22, fill=1, stroke=1)
    pdf.setFillColor(PINK)
    pdf.setFont("Montserrat-Bold", 7.3)
    pdf.drawCentredString(x, y - 3, "MEIN MIX")
    for angle, label_text in ((105, "planen"), (225, "vorbereiten"), (345, "spontan")):
        ex = x + 74 * math.cos(math.radians(angle))
        ey = y + 74 * math.sin(math.radians(angle))
        pdf.setStrokeColor(PINK)
        pdf.setDash(1.8, 2.5)
        pdf.line(x + 23 * math.cos(math.radians(angle)), y + 23 * math.sin(math.radians(angle)), ex, ey)
        pdf.setDash()
        pdf.setFillColor(white)
        pdf.setStrokeColor(INK)
        pdf.circle(ex, ey, 18, fill=1, stroke=1)
        pdf.setFillColor(INK)
        pdf.setFont("Raleway-SemiBold", 6.3)
        pdf.drawCentredString(ex, ey - 2, label_text)


def recycling_sketch(pdf, x, y):
    """Mini-Sketchnote: ein Inhalt fliesst in drei Formate."""
    pdf.setFillColor(PINK_LIGHT)
    pdf.setStrokeColor(INK)
    pdf.setLineWidth(1.4)
    pdf.roundRect(x - 59, y - 16, 118, 32, 9, fill=1, stroke=1)
    pdf.setFillColor(PINK)
    pdf.setFont("Montserrat-Bold", 8.2)
    pdf.drawCentredString(x, y - 3, "DEIN YAPPING")
    targets = ((x - 105, y - 78, "Single Post"), (x, y - 92, "Newsletter"), (x + 105, y - 78, "Carousel"))
    for tx, ty, name in targets:
        pdf.setFillColor(white)
        pdf.roundRect(tx - 39, ty - 13, 78, 26, 8, fill=1, stroke=1)
        pdf.setFillColor(INK)
        pdf.setFont("Raleway-SemiBold", 6.8)
        pdf.drawCentredString(tx, ty - 2, name)
        pdf.setStrokeColor(PINK)
        pdf.setDash(1.5, 2.2)
        pdf.line(x, y - 16, tx, ty + 13)
        pdf.setDash()


pdf = canvas.Canvas(str(OUT), pagesize=A4)
pdf.setTitle("easy yapping | Abschluss-Workbook | Entwurf")
pdf.setAuthor("EXPERTENBUCH Akademie")

# 1 · Cover
pdf.setFillColor(PINK)
pdf.setFont("Montserrat-Bold", 8.8)
pdf.drawString(X, H - 32, "easy yapping  /  ABSCHLUSS-WORKBOOK")
pdf.setFont("Montserrat-Bold", 33)
pdf.drawString(X, H - 89, "Echt. Entspannt.")
pdf.drawString(X, H - 126, "Routiniert.")
pdf.setStrokeColor(PINK)
pdf.setLineWidth(2)
pdf.line(X, H - 142, X + 365, H - 142)
paragraph(pdf, "Dein Workbook für die Zeit nach der Challenge.", COVER_LEAD, H - 170, width=315)
paragraph(pdf, "Du nimmst mit, was für dich funktioniert hat – und machst daraus eine Yapping-Routine, die zu deinem Alltag, deinen Themen und deiner Stimme passt.", BODY, H - 208, width=295)
sketch(pdf, COVER_SKETCH, 286, 128, 238, 320)
footer(pdf, 1)
pdf.showPage()

# 2 · Rückblick
chapter_header(pdf, 2, "Ankommen", "Was du schon kannst", "30 Tage Yapping liegen hinter dir. Halte fest, was dir heute leichter fällt und was du aus dieser Zeit mitnehmen möchtest.")
y = 625
y = labelled_field(pdf, "Das ist mir beim Sprechen leichter gefallen", "rueckblick_leichter", y, 72)
y = labelled_field(pdf, "Das habe ich über meine Themen und meine Stimme gelernt", "rueckblick_gelernt", y, 72)
y = labelled_field(pdf, "Das möchte ich unbedingt behalten", "rueckblick_behalten", y, 72)
card(pdf, X, 245, WIDTH, 68, "Yapping in einem Satz", "Yapping ist ein gesprochenes Format: Du teilst deinen Blick auf ein Thema, das zu dir, deiner Arbeit und den Menschen passt, die du erreichen möchtest.")
footer(pdf, 2)
pdf.showPage()

# 3 · Bio
chapter_header(pdf, 3, "Dein Profil", "Deine Instagram-Bio", "Eine Bio soll in wenigen Zeilen zeigen, worum es auf deinem Profil geht – und was Menschen bei dir finden.")
card(pdf, X, 620, WIDTH, 74, "Drei Bausteine", "1. Für wen oder wofür bist du da?  2. Welche Themen, Ergebnisse oder Perspektiven bringst du mit?  3. Was können Menschen als Nächstes tun?")
y = 513
y = labelled_field(pdf, "Für wen möchte ich sichtbar sein?", "bio_fuer_wen", y, 52)
y = labelled_field(pdf, "Dafür stehe ich oder darüber spreche ich", "bio_themen", y, 52)
y = labelled_field(pdf, "Das darf in meiner Bio auch persönlich werden", "bio_persoenlich", y, 52)
y = labelled_field(pdf, "Mein nächster Schritt oder meine Einladung", "bio_cta", y, 52)
label(pdf, "Entwurf meiner Bio", X, y)
text_field(pdf, "bio_entwurf", X, y - 10, WIDTH, 87)
footer(pdf, 3)
pdf.showPage()

# 4 · Coffee Date
chapter_header(pdf, 4, "Dein Gegenüber", "Dein Coffee Date", "Stell dir nicht eine Zielgruppe vor, sondern einen Menschen, der dir gegenübersitzt. Das macht deine Themen, Worte und Beispiele oft sofort greifbarer.")
y = 621
questions = (
    ("Wer sitzt dir gegenüber?", "coffee_gegenueber"),
    ("Wie ist ihre Life-/Work-Situation?", "coffee_situation"),
    ("Was beschäftigt diese Person gerade?", "coffee_beschaeftigt"),
    ("Was wünscht sie sich?", "coffee_wunsch"),
)
for question, field_name in questions:
    y = labelled_field(pdf, question, field_name, y, 68)
footer(pdf, 4)
pdf.showPage()

# 5 · Themenpalette
chapter_header(pdf, 5, "Deine Themen", "Deine Content-Säulen", "Für welche Themen möchtest du als Expertin bekannt sein? Sammle Themen, zu denen du etwas zu sagen hast – fachlich, persönlich und aus deiner Erfahrung.")
card(pdf, X, 614, WIDTH, 71, "Denk an drei Richtungen", "Fachwissen und Erfahrung. Fragen und Hürden deiner Menschen. Deine Haltung, dein Alltag und dein eigener Blick auf die Dinge.")
y = 510
for n in range(1, 4):
    y = labelled_field(pdf, f"Content-Säule {n}", f"saeule_{n}", y, 45)
label(pdf, "Dafür möchte ich langfristig stehen", X, y)
text_field(pdf, "saeulen_stehen", X, y - 10, WIDTH, 91)
footer(pdf, 5)
pdf.showPage()

# 6 · Aufbau
chapter_header(pdf, 6, "Dein Aufbau", "Dein roter Faden fürs Yapping", "Du musst nichts auswendig lernen. Ein Einstieg, ein Gedanke und ein Schluss helfen dir, beim Sprechen bei deinem Thema zu bleiben.")
cards = (
    ("1 · Hook", "Ein Einstieg, der ein Thema, eine Reibung oder eine Situation sofort klar macht."),
    ("2 · Story + Kontext", "Was ist passiert? Worum geht es? Gib dem Gedanken einen konkreten Rahmen."),
    ("3 · Learning", "Was ist deine Erkenntnis? Fasse sie in einem Satz zusammen."),
    ("4 · CTA", "Was darf dein Gegenüber jetzt tun, denken oder weitergeben?"),
)
for i, (title, text) in enumerate(cards):
    card(pdf, X + (i % 2) * 250, 607 - (i // 2) * 93, 231, 76, title, text)
y = 402
y = labelled_field(pdf, "Mein Thema oder meine Situation", "aufbau_thema", y, 48)
y = labelled_field(pdf, "Meine Hook", "aufbau_hook", y, 48)
y = labelled_field(pdf, "Mein Learning in einem Satz", "aufbau_learning", y, 48)
label(pdf, "Meine mögliche Einladung am Schluss", X, y)
text_field(pdf, "aufbau_cta", X, y - 10, WIDTH, 57)
footer(pdf, 6)
pdf.showPage()

# 7 · Hooks
chapter_header(pdf, 7, "Text-Hooks", "Hooks, die weiterführen", "Eine Hook ist der erste Moment, der zeigt: Das könnte für mich wichtig sein. Sie muss nicht laut sein – aber klar.")
card(pdf, X, 625, WIDTH, 62, "Darauf kommt es an", "Sie macht ein Thema greifbar, zeigt eine Richtung und lässt noch genug offen, damit Menschen weiterhören oder weiterlesen möchten.")
pdf.setFillColor(PINK)
pdf.setFont("Raleway-Bold", 14.5)
pdf.drawString(X, 531, "Drei Wege in den Einstieg")
card(pdf, X, 508, 155, 130, "Szenisch", "Starte mitten in einer konkreten Situation.<br/><br/><b>Beispiel:</b> „Im Gespräch sagte sie einen Satz, der mir seitdem nachgeht.“")
card(pdf, X + 167, 508, 155, 130, "Spannung", "Deute etwas an. Die Auflösung kommt später.<br/><br/><b>Beispiel:</b> „Seit ich das anders mache, muss ich mich im Verkauf nicht mehr erklären.“")
card(pdf, X + 334, 508, 155, 130, "Problem + Richtung", "Nenne eine Hürde und zeige eine Richtung.<br/><br/><b>Beispiel:</b> „Du erklärst dich ständig? Das liegt oft nicht am Angebot.“")
y = 344
y = labelled_field(pdf, "Deine szenische Hook", "hook_szenisch", y, 42)
y = labelled_field(pdf, "Deine Spannungs-Hook", "hook_spannung", y, 42)
y = labelled_field(pdf, "Deine Problem-/Lösungs-Hook", "hook_problem", y, 42)
paragraph(pdf, "Kein Clickbait, keine leeren Superlative und keine Versprechen, die dein Inhalt nicht einlöst.", SMALL, 108)
footer(pdf, 7)
pdf.showPage()

# 8 · CTA
chapter_header(pdf, 8, "Deine Einladung", "So lädst du zum nächsten Schritt ein", "Ein CTA sagt Menschen, was sie nach deinem Beitrag tun können. Er darf konkret sein, ohne Druck zu machen.")
card(pdf, X, 625, WIDTH, 62, "Wähle einen nächsten Schritt", "Sollen Menschen dir folgen, dir schreiben oder sich weiter informieren? Entscheide dich pro Beitrag für eine Einladung.")
pdf.setFillColor(PINK)
pdf.setFont("Raleway-Bold", 14.5)
pdf.drawString(X, 540, "Drei Beispiele")
card(pdf, X, 517, 155, 106, "Kauf", "„Vielleicht ist das gerade das Richtige für dich. Hier kannst du es bestellen.“")
card(pdf, X + 167, 517, 155, 106, "Direktnachricht", "„Schreib mir gern privat. Dann können wir darüber sprechen.“")
card(pdf, X + 334, 517, 155, 106, "Anmeldung", "„Die Anmeldung ist offen. Bist du dabei?“")
y = 378
y = labelled_field(pdf, "Formulierungen, die sich nach mir anhören", "cta_eigene", y, 78)
label(pdf, "Mein CTA für ein konkretes Yapping", X, y)
text_field(pdf, "cta_konkret", X, y - 10, WIDTH, 74)
footer(pdf, 8)
pdf.showPage()

# 9 · CTA-Beispiele
chapter_header(pdf, 9, "Deine Einladung", "Weitere CTA-Formulierungen", "Nimm dir die Richtung, ändere die Wörter und mach daraus eine Einladung, die zu deinem Angebot und deiner Art zu sprechen passt.")
card(pdf, X, 615, 231, 140, "Zum Kauf", "„Wenn dich genau dieser Ansatz anspricht, kannst du dir hier das Angebot ansehen.“<br/><br/>„Du hast dich entschieden? Hier kannst du den Kauf abschließen.“")
card(pdf, X + 256, 615, 231, 140, "Private Nachricht", "„Wenn dir das zu persönlich für einen Kommentar ist, schreib mir gern direkt.“<br/><br/>„Mich interessiert, wie du das siehst. Schreib mir gern eine Nachricht.“")
card(pdf, X, 461, 231, 140, "Anmeldung", "„Wenn du dabei sein möchtest, kannst du dir hier einen Platz sichern.“<br/><br/>„Wir starten am [Datum]. Hier kannst du dich anmelden.“")
card(pdf, X + 256, 461, 231, 140, "Warenkorb", "„Leg es in den Warenkorb und schau dir die Bestellung in Ruhe an.“<br/><br/>„Das passt zu dir? Dann ab damit in den Warenkorb.“")
card(pdf, X, 307, 231, 140, "Link", "„Über den Link kommst du direkt zur Übersicht.“<br/><br/>„Hier siehst du, wie das Ganze abläuft.“")
card(pdf, X + 256, 307, 231, 140, "Programm", "„Schau dir an, wie wir zusammenarbeiten. Dann kannst du entscheiden, ob das gerade zu dir passt.“<br/><br/>„Wenn du dir Begleitung für dein Projekt wünschst, komm gern in unsere nächste Runde.“")
footer(pdf, 9)
pdf.showPage()

# 10 · Routine
chapter_header(pdf, 10, "Deine Routine", "Das Yapping-Leben leichter machen", "Deine Routine darf sich verändern. Entscheidend ist, dass du einen Weg findest, der in deinen Alltag passt.")
sketch(pdf, ROUTINE_SKETCH, 325, 405, 210, 145)
card(pdf, X, 602, 270, 70, "1 · Als kleines To-do", "Plane feste, kleine Zeitfenster. So wird Yapping ein normaler Teil deiner Woche.")
card(pdf, X, 513, 270, 70, "2 · Vorproduzieren", "Nimm mehrere Yappings auf, wenn du gerade im Flow bist oder einen ruhigen Aufnahmeort hast.")
card(pdf, X, 424, 270, 70, "3 · Spontan aufnehmen", "Greif einen Gedanken auf, wenn ein Thema gerade da ist oder du eine passende Situation erlebst.")
y = 312
y = labelled_field(pdf, "So möchte ich die drei Wege für mich verbinden", "routine_mix", y, 48)
y = labelled_field(pdf, "So halte ich Ideen fest, wenn sie spontan kommen", "routine_ideen", y, 48)
y = labelled_field(pdf, "Mein Aufnahme-Setup, das ich schnell nutzen kann", "routine_setup", y, 48)
footer(pdf, 10)
pdf.showPage()

# 11 · Evergreen + Serien
chapter_header(pdf, 11, "Deine Ideen", "Ideen, die du wiederholen kannst", "Du musst nicht jede Woche bei null anfangen. Diese Formate kannst du mit deinem eigenen Blick immer wieder neu erzählen.")
ideas = (
    "Häufig gestellte Frage oder Mythos", "Insight aus deiner Woche", "Gewohnheit oder Tipp aus deiner Praxis", "Wenn. Dann. / Tu das",
    "Buchempfehlung, Podcast oder Film", "News teilen + Tipp daraus", "Erfahrung oder Empfehlung zu deinem Angebot", "Niemand spricht darüber / Alle schaffen es",
)
for i, text in enumerate(ideas):
    col, row = i % 2, i // 2
    x, top = X + col * 250, 611 - row * 39
    pdf.setFillColor(PINK_LIGHT)
    pdf.roundRect(x, top - 27, 231, 27, 8, fill=1, stroke=0)
    pdf.setFillColor(INK)
    pdf.setFont("Montserrat", 8.2)
    pdf.drawString(x + 9, top - 17, text)
pdf.setFillColor(PINK)
pdf.setFont("Raleway-Bold", 15)
pdf.drawString(X, 415, "Drei Serien, die du nutzen kannst")
series = (
    ("Die Montagsfrage", "Jede Woche eine echte Frage aus deiner Community – kurz, klar und aus deiner fachlichen Sicht beantwortet."),
    ("Aus meiner Woche", "Eine Begegnung, Beobachtung oder ein Satz aus deiner Arbeit. Persönlich, aber immer mit einem Gedanken für dein Gegenüber."),
    ("Der kleine Perspektivwechsel", "Eine verbreitete Annahme aus deinem Bereich, die du freundlich, aber klar anders einordnest. Zum Beispiel: „Alle sagen ..., ich sehe es so ...“"),
)
for i, (title, text) in enumerate(series):
    card(pdf, X, 386 - i * 92, WIDTH, 76, title, text)
footer(pdf, 11)
pdf.showPage()

# 12 · Recycling
chapter_header(pdf, 12, "Content-Recycling", "Aus einem Yapping wird mehr", "Dein Yapping kann der Anfang sein – und auch andere Inhalte können wieder zum Yapping werden. Entscheidend ist die Kernaussage, nicht die Verpackung.")
sketch(pdf, RECYCLING_SKETCH, 116, 440, 372, 190)
card(pdf, X, 390, 232, 72, "Von Yapping zu ...", "Single Post, Newsletter oder Carousel: Nimm die Kernaussage und entwickle sie im neuen Format weiter.")
card(pdf, X + 256, 390, 232, 72, "Von anderem Content zu Yapping", "Ein älteres Carousel, ein Newsletter oder eine Infografik kann dich direkt in ein neues gesprochenes Thema führen.")
y = 280
y = labelled_field(pdf, "Ein Inhalt, den ich als Nächstes weiterverwenden möchte", "recycling_ausgang", y, 54)
y = labelled_field(pdf, "Daraus mache ich dieses Folgeformat", "recycling_format", y, 54)
label(pdf, "Die Kernaussage, die erhalten bleiben soll", X, y)
text_field(pdf, "recycling_kern", X, y - 10, WIDTH, 68)
footer(pdf, 12)
pdf.showPage()

# 13 · Plan
chapter_header(pdf, 13, "Deine Woche", "Dein Yapping-Wochenplan", "Plane nur so weit, wie es dir hilft. Ein Thema, ein möglicher Zeitpunkt und ein Haken reichen oft schon, um ins Tun zu kommen.")
cols = ((X, 88, "Tag"), (X + 91, 189, "Thema oder Anlass"), (X + 283, 105, "Aufnehmen"), (X + 391, 96, "Veröffentlichen"))
top = 600
for x, width, title in cols:
    pdf.setFillColor(PINK)
    pdf.roundRect(x, top - 25, width, 25, 5, fill=1, stroke=0)
    pdf.setFillColor(white)
    pdf.setFont("Montserrat-Bold", 7.4)
    pdf.drawCentredString(x + width / 2, top - 16, title)
for row in range(5):
    row_top = top - 29 - row * 83
    for col, (x, width, _title) in enumerate(cols):
        text_field(pdf, f"plan_{row + 1}_{col + 1}", x, row_top, width, 66, multiline=(col == 1), size=8.4)
paragraph(pdf, "Die Tabelle ist digital ausfüllbar. Du kannst sie natürlich auch ausdrucken und mit der Hand ergänzen.", SMALL, 157)
footer(pdf, 13)
pdf.showPage()

# 14 · Versprechen
chapter_header(pdf, 14, "Dein Versprechen", "Mein Yapping-Versprechen", "Wie geht es weiter für dich?")
paragraph(pdf, "In den vergangenen 30 Tagen hast du deine Stimme besser kennengelernt. Du weißt mehr darüber, welche Themen du teilen möchtest und welcher Rhythmus für dich funktioniert. Dieses Versprechen erinnert dich daran, worauf du beim Yapping immer wieder zurückkommen möchtest.", BODY, 683)

pdf.setStrokeColor(PINK)
pdf.setLineWidth(1.6)
pdf.line(X, 615, X + 165, 615)
pdf.setFillColor(PINK)
pdf.setFont("Raleway-SemiBold", 11.6)
pdf.drawString(X, 595, "Deine Stimme. Dein Rhythmus. Dein Weg.")

y = 565
y = labelled_field(pdf, "Dafür möchte ich mit meinen Yappings bekannt sein.", "commitment_bekannt", y, 48)
y = labelled_field(pdf, "Daran merke ich in meinem Alltag, dass ich dranbleibe.", "commitment_merken", y, 48)
y = labelled_field(pdf, "Wenn ich Ende des Jahres zurückblicke, möchte ich über meine Yapping-Erfahrungen sagen können:", "commitment_rueckblick", y, 58)
y = labelled_field(pdf, "Dieses Versprechen gebe ich mir selbst: Ich verspreche mir, dass ich ...", "commitment_versprechen", y, 88)
label(pdf, "Ort / Datum", X, 158)
text_field(pdf, "commitment_datum", X, 147, 174, 27, multiline=False)
label(pdf, "Unterschrift", X + 224, 158)
text_field(pdf, "commitment_unterschrift", X + 224, 147, 264, 27, multiline=False)
pdf.setFillColor(PINK)
pdf.setFont("Raleway-SemiBold", 12.3)
pdf.drawString(X, 104, "Ich spreche nicht so, wie andere es erwarten.")
pdf.setFillColor(INK)
pdf.setFont("Raleway", 12.3)
pdf.drawString(X, 84, "Ich spreche so, dass ich mich selbst darin wiedererkenne.")
footer(pdf, 14)
pdf.showPage()

pdf.save()
print(f"Erstellt: {OUT}")
