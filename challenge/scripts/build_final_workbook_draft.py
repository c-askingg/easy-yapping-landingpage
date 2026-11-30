"""Erzeugt das ausfüllbare easy yapping book für die Zeit nach der Challenge."""
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter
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
FONTS = Path("/Users/chris/Documents/MAX OS/Technische Repositories/NEXT-CHAPTER-Landingpage/assets/fonts")
IMAGES = ROOT / "assets/images"
COVER_GRAPHIC = IMAGES / "final-workbook-cover-lips-content-v2.png"
COVER_APPROVED_PREVIEW = IMAGES / "final-workbook-cover-approved-preview.png"
ROUTINE_GRAPHIC = IMAGES / "final-workbook-sketchnote-routine-entwurf.png"
WEEK_PDFS = tuple(ROOT / "assets" / f"worksheet-woche-{week}.pdf" for week in range(1, 5))

W, H = A4
X = 38
WIDTH = W - (2 * X)
PINK = HexColor("#AB2E6C")
PINK_LIGHT = HexColor("#FCEBF2")
PINK_PALE = HexColor("#FFF8FB")
INK = HexColor("#171717")
LINE = HexColor("#E8B7CD")

for name, filename in (
    ("Montserrat", "Montserrat-Regular.ttf"), ("Montserrat-Bold", "Montserrat-Bold.ttf"),
    ("Raleway", "Raleway-Regular.ttf"), ("Raleway-SemiBold", "Raleway-SemiBold.ttf"),
    ("Raleway-Bold", "Raleway-Bold.ttf"),
):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / filename)))

BODY = ParagraphStyle("body", fontName="Montserrat", fontSize=10.1, leading=14.2, textColor=INK)
SMALL = ParagraphStyle("small", fontName="Montserrat", fontSize=8.45, leading=11.1, textColor=INK)
CARD = ParagraphStyle("card", fontName="Montserrat", fontSize=9.15, leading=12.3, textColor=INK)


def paragraph(pdf, text, style, top, width=WIDTH, x=X):
    item = Paragraph(text, style)
    _, height = item.wrap(width, 1000)
    item.drawOn(pdf, x, top - height)
    return top - height


def footer(pdf, page):
    pdf.setFillColor(INK)
    # 26 pt überdecken zugleich die Footer der unverändert übernommenen
    # Worksheets, sodass das Buch durchgehend nur einen Footer hat.
    pdf.rect(0, 0, W, 26, fill=1, stroke=0)
    pdf.setFillColor(white)
    pdf.setFont("Montserrat", 6.5)
    pdf.drawString(X, 8, "© ONE LIFE GMBH | EXPERTENBUCH AKADEMIE")
    pdf.drawRightString(W - X, 8, f"easy yapping book · {page}")


def header(pdf, page, label, title, subtitle=None):
    pdf.setFillColor(PINK)
    pdf.setFont("Montserrat-Bold", 8.8)
    pdf.drawString(X, H - 32, f"easy yapping  /  {label.upper()}")
    pdf.setFillColor(INK)
    pdf.setFont("Raleway-Bold", 24)
    pdf.drawString(X, H - 76, title)
    pdf.setStrokeColor(PINK)
    pdf.setLineWidth(1.8)
    pdf.line(X, H - 91, min(W - X, X + 402), H - 91)
    if subtitle:
        paragraph(pdf, subtitle, BODY, H - 113)
    footer(pdf, page)


def field(pdf, name, x, top, width, height, multiline=True, size=9.4, tooltip="Hier kannst du direkt schreiben."):
    pdf.acroForm.textfield(
        name=name, tooltip=tooltip, x=x, y=top - height, width=width, height=height,
        borderWidth=.8, borderColor=LINE, fillColor=PINK_PALE, textColor=INK,
        forceBorder=True, fontName="Helvetica", fontSize=size,
        fieldFlags=8392704 if multiline else 0,
    )


def status(pdf, name, x, top, width, height):
    pdf.acroForm.choice(
        name=name, tooltip="Status wählen: geplant, aufgenommen, terminiert oder veröffentlicht.",
        value="geplant", options=("geplant", "aufgenommen", "terminiert", "veröffentlicht"),
        x=x, y=top - height, width=width, height=height,
        borderWidth=.8, borderColor=LINE, fillColor=PINK_PALE, textColor=INK,
        forceBorder=True, fontName="Helvetica", fontSize=7.2, fieldFlags="combo",
    )


def label(pdf, text, x, top):
    pdf.setFillColor(INK)
    pdf.setFont("Montserrat-Bold", 8.7)
    pdf.drawString(x, top, text)


def labelled_field(pdf, text, name, top, height, x=X, width=WIDTH):
    label(pdf, text, x, top)
    field(pdf, name, x, top - 10, width, height)
    return top - height - 25


def card(pdf, x, top, width, height, title, text):
    pdf.setFillColor(PINK_LIGHT)
    pdf.roundRect(x, top - height, width, height, 10, fill=1, stroke=0)
    pdf.setFillColor(PINK)
    pdf.setFont("Raleway-SemiBold", 11.1)
    pdf.drawString(x + 13, top - 19, title)
    paragraph(pdf, text, CARD, top - 31, width=width - 26, x=x + 13)


def image(pdf, path, x, y, width, height):
    pdf.drawImage(ImageReader(str(path)), x, y, width=width, height=height, mask="auto", preserveAspectRatio=True, anchor="c")


def cover_footer(pdf):
    pdf.setStrokeColor(INK)
    pdf.setLineWidth(.8)
    pdf.line(X, 49, X + 92, 49)
    pdf.line(W - X - 92, 49, W - X, 49)
    pdf.setFillColor(INK)
    pdf.setFont("Montserrat-Bold", 9)
    pdf.drawCentredString(W / 2, 44, "EXPERTENBUCH AKADEMIE")


def build_footer_overlay(path, page):
    """Legt den gemeinsamen Buch-Footer über importierte und eigene Seiten."""
    pdf = canvas.Canvas(str(path), pagesize=A4)
    footer(pdf, page)
    pdf.save()


def build_initial(path):
    pdf = canvas.Canvas(str(path), pagesize=A4)
    pdf.setTitle("easy yapping book")
    pdf.setAuthor("EXPERTENBUCH Akademie")

    # 1 · Cover
    # Die freigegebene Cover-Komposition bleibt als Bild erhalten; die beiden
    # aktualisierten Textzeilen werden bewusst darüber gesetzt.
    pdf.drawImage(ImageReader(str(COVER_APPROVED_PREVIEW)), 0, 0, width=W, height=H, mask="auto")
    pdf.setFillColor(PINK)
    pdf.roundRect(X, H - 52, 155, 25, 4, fill=1, stroke=0)
    pdf.setFillColor(white)
    pdf.setFont("Montserrat-Bold", 9.1)
    pdf.drawCentredString(X + 77.5, H - 44, "Easy Yapping Book")
    # Die ursprüngliche Unterzeile und Linie werden ersetzt.
    pdf.setFillColor(white)
    pdf.rect(X - 5, 434, WIDTH + 10, 76, fill=1, stroke=0)
    pdf.setFillColor(INK)
    pdf.setFont("Raleway-SemiBold", 34)
    pdf.drawString(X, 467, "easy yapping for female brands")
    pdf.setStrokeColor(PINK)
    pdf.setLineWidth(2.2)
    pdf.line(X, 438, W - X, 438)
    pdf.showPage()

    # 2 · Rückblick
    header(pdf, 2, "Dein Rückblick", "Was du schon kannst", "30 Tage Yapping liegen hinter dir. Halte fest, was dir heute leichter fällt und was du aus dieser Zeit mitnehmen möchtest.")
    y = 623
    y = labelled_field(pdf, "Das ist mir beim Sprechen leichter gefallen", "rueckblick_leichter", y, 92)
    y = labelled_field(pdf, "Das habe ich über meine Themen und meine Stimme gelernt", "rueckblick_gelernt", y, 92)
    y = labelled_field(pdf, "Das möchte ich unbedingt behalten", "rueckblick_behalten", y, 92)
    card(pdf, X, 204, WIDTH, 67, "Yapping in einem Satz", "Yapping ist ein gesprochenes Format: Du teilst deinen Blick auf ein Thema, das zu dir, deiner Arbeit und den Menschen passt, die du erreichen möchtest.")
    footer(pdf, 2)
    pdf.showPage()
    pdf.save()


def build_middle(path):
    pdf = canvas.Canvas(str(path), pagesize=A4)
    pdf.setTitle("easy yapping book")
    pdf.setAuthor("EXPERTENBUCH Akademie")

    # 11 · Roter Faden
    header(pdf, 11, "Dein Aufbau", "Dein roter Faden fürs Yapping", "Du musst nichts auswendig lernen. Ein Einstieg, ein Gedanke und ein Schluss helfen dir, beim Sprechen bei deinem Thema zu bleiben.")
    steps = (
        ("1 · Hook", "Ein Einstieg, der ein Thema, eine Reibung oder eine Situation sofort klar macht."),
        ("2 · Story + Kontext", "Was ist passiert? Worum geht es? Gib dem Gedanken einen konkreten Rahmen."),
        ("3 · Learning", "Was ist deine Erkenntnis? Fasse sie in einem Satz zusammen."),
        ("4 · CTA", "Was darf dein Gegenüber jetzt tun, denken oder weitergeben?"),
    )
    for i, (title, text) in enumerate(steps):
        card(pdf, X + (i % 2) * 250, 620 - (i // 2) * 81, 231, 66, title, text)
    y = 440
    y = labelled_field(pdf, "Mein Thema oder meine Situation", "aufbau_thema", y, 83)
    y = labelled_field(pdf, "Meine Hook", "aufbau_hook", y, 43)
    y = labelled_field(pdf, "Mein Learning in einem Satz", "aufbau_learning", y, 43)
    label(pdf, "Meine mögliche Einladung am Schluss", X, y)
    field(pdf, "aufbau_cta", X, y - 10, WIDTH, 46)
    footer(pdf, 11)
    pdf.showPage()

    # 12 · Hooks
    header(pdf, 12, "Text-Hooks", "Hooks, die weiterführen", "Eine Hook ist nicht einfach der erste Satz. Sie gibt Menschen einen Grund, kurz hängen zu bleiben und dir weiter zuzuhören.")
    card(pdf, X, 622, WIDTH, 66, "Was eine gute Hook macht", "Sie beginnt konkret. Sie setzt einen Gedanken, eine Beobachtung oder eine Frage in den Raum. Und sie hält genau so viel zurück, dass dein Gegenüber wissen möchte, wie es weitergeht.")
    pdf.setFillColor(PINK)
    pdf.setFont("Raleway-Bold", 14.5)
    pdf.drawString(X, 523, "Drei saubere Einstiege")
    card(pdf, X, 499, 155, 165, "Mit einer Szene", "Du beginnst in einem Moment, der etwas zeigt.<br/><br/><b>„Im Gespräch sagte sie einen Satz, der mir seitdem nachgeht.“</b><br/><br/>Dann erzählst du, worum es ging und was du daraus mitgenommen hast.")
    card(pdf, X + 167, 499, 155, 165, "Mit einer Reibung", "Du sprichst einen Gedanken aus, der nicht ganz glatt ist.<br/><br/><b>„Seit ich das anders mache, muss ich mich im Verkauf nicht mehr erklären.“</b><br/><br/>Danach zeigst du, was sich verändert hat.")
    card(pdf, X + 334, 499, 155, 165, "Mit einem Problem", "Du nennst etwas, das viele kennen.<br/><br/><b>„Du erklärst dich ständig? Das liegt oft nicht am Angebot.“</b><br/><br/>Dann machst du deine Perspektive dazu auf.")
    paragraph(pdf, "Lass Clickbait und leere Superlative weg. Die Hook darf neugierig machen, aber dein Inhalt muss sie auch einlösen.", BODY, 301)
    card(pdf, X, 238, WIDTH, 80, "Prüffrage vor dem Aufnehmen", "Würde ich diesen Satz auch einer Kundin am Tisch sagen? Wenn ja, ist er meistens nah genug an deiner eigenen Sprache.")
    footer(pdf, 12)
    pdf.showPage()

    # 13 · CTA
    header(pdf, 13, "Deine Einladung", "So lädst du zum nächsten Schritt ein", "Ein CTA sagt Menschen, was sie nach deinem Beitrag tun können. Er darf konkret sein, ohne Druck zu machen.")
    card(pdf, X, 625, WIDTH, 60, "Eine Einladung pro Beitrag", "Sollen Menschen dir schreiben, sich weiter informieren oder etwas bestellen? Entscheide dich für einen nächsten Schritt und sag ihn verständlich.")
    pdf.setFillColor(PINK)
    pdf.setFont("Raleway-Bold", 14.5)
    pdf.drawString(X, 540, "Drei Beispiele")
    card(pdf, X, 517, 155, 106, "Kauf", "„Vielleicht ist das gerade das Richtige für dich. Hier kannst du es bestellen.“")
    card(pdf, X + 167, 517, 155, 106, "Direktnachricht", "„Schreib mir gern privat. Dann können wir darüber sprechen.“")
    card(pdf, X + 334, 517, 155, 106, "Anmeldung", "„Die Anmeldung ist offen. Bist du dabei?“")
    card(pdf, X, 385, WIDTH, 86, "Worauf du achten kannst", "Sag, was der nächste Schritt ist. Lass Spielraum, wenn eine Entscheidung Zeit braucht. Und wähle Wörter, die du auch im Gespräch benutzen würdest.")
    paragraph(pdf, "Ein CTA ist kein Pflichtsatz am Ende. Er gibt deinem Gegenüber Orientierung, wenn dein Inhalt gerade etwas bei ihm ausgelöst hat.", BODY, 257)
    footer(pdf, 13)
    pdf.showPage()

    # 14 · CTA-Beispiele
    header(pdf, 14, "Deine Einladung", "Weitere CTA-Formulierungen", "Nimm dir die Richtung, ändere die Wörter und mach daraus eine Einladung, die zu deinem Angebot und deiner Art zu sprechen passt.")
    cards = (
        (X, 615, "Zum Kauf", "„Wenn dich genau dieser Ansatz anspricht, kannst du dir hier das Angebot ansehen.“<br/><br/>„Du hast dich entschieden? Hier kannst du den Kauf abschließen.“"),
        (X + 256, 615, "Private Nachricht", "„Wenn dir das zu persönlich für einen Kommentar ist, schreib mir gern direkt.“<br/><br/>„Mich interessiert, wie du das siehst. Schreib mir gern eine Nachricht.“"),
        (X, 461, "Anmeldung", "„Wenn du dabei sein möchtest, kannst du dir hier einen Platz sichern.“<br/><br/>„Wir starten am [Datum]. Hier kannst du dich anmelden.“"),
        (X + 256, 461, "Warenkorb", "„Leg es in den Warenkorb und schau dir die Bestellung in Ruhe an.“<br/><br/>„Das passt zu dir? Dann ab damit in den Warenkorb.“"),
        (X, 307, "Link", "„Über den Link kommst du direkt zur Übersicht.“<br/><br/>„Hier siehst du, wie das Ganze abläuft.“"),
        (X + 256, 307, "Programm", "„Schau dir an, wie wir zusammenarbeiten. Dann kannst du entscheiden, ob das gerade zu dir passt.“<br/><br/>„Wenn du dir Begleitung für dein Projekt wünschst, komm gern in unsere nächste Runde.“"),
    )
    for x, top, title, text in cards:
        card(pdf, x, top, 231, 140, title, text)
    footer(pdf, 14)
    pdf.showPage()

    # 15 · Routine
    header(pdf, 15, "Deine Routine", "Das Yapping-Leben leichter machen", "Die Challenge ist vorbei. Jetzt darf Yapping einen Platz bekommen, der zu deinem Alltag passt.")
    image(pdf, ROUTINE_GRAPHIC, 333, 412, 195, 135)
    card(pdf, X, 606, 273, 76, "1 · Als kleines To-do", "Plane feste, kleine Zeitfenster. So wird Yapping ein normaler Teil deiner Woche.")
    card(pdf, X, 510, 273, 76, "2 · Vorproduzieren", "Nimm mehrere Yappings auf, wenn du gerade im Flow bist oder einen ruhigen Aufnahmeort hast.")
    card(pdf, X, 414, 273, 76, "3 · Spontan aufnehmen", "Greif einen Gedanken auf, wenn ein Thema gerade da ist oder du eine passende Situation erlebst.")
    card(pdf, X, 292, WIDTH, 82, "Der Mix ist meistens der richtige Weg", "Nicht jede Woche muss gleich aussehen. Ein geplanter Termin, ein vorbereiteter Nachmittag und ein spontanes Yapping können gut nebeneinander bestehen.")
    footer(pdf, 15)
    pdf.showPage()

    # 16 · Content-Serien
    header(pdf, 16, "Deine Serien", "Formate, die man wiedererkennt", "Eine Content-Serie hat einen wiederkehrenden Rahmen. Du musst nicht jedes Mal bei null anfangen, aber die Folgen bleiben trotzdem deine eigenen.")
    card(pdf, X, 625, WIDTH, 59, "Woran du eine gute Serie erkennst", "Sie hat einen Namen, einen festen Ablauf und einen klaren Blick auf dein Thema. Menschen wissen nach zwei oder drei Folgen, was sie bei dir erwarten können.")
    card(pdf, X, 535, WIDTH, 112, "1 · Viele denken bei [deinem Thema] ...", "<b>Der Rahmen:</b> Ein Mythos oder eine häufige Annahme. Du sagst, was daran nicht stimmt und wie du es siehst.<br/><br/><b>Mögliche Folgen:</b> „Viele denken, ...“ / „Das höre ich immer wieder: ...“ / „Was stattdessen hilft: ...“")
    card(pdf, X, 407, WIDTH, 112, "2 · Neulich in meiner Arbeit ...", "<b>Der Rahmen:</b> Eine Situation aus deiner Praxis. Ausgangspunkt, dein Blick darauf, ein Learning für die Menschen, die dir zuhören.<br/><br/><b>Mögliche Folgen:</b> „Eine Kundin sagte zu mir ...“ / „Heute wurde mir wieder klar ...“ / „Diese Frage kam diese Woche dreimal ...“")
    card(pdf, X, 279, WIDTH, 112, "3 · Der [dein Thema]-Check", "<b>Der Rahmen:</b> Du schaust auf einen konkreten Tipp, eine Idee oder ein Vorgehen und ordnest es fachlich ein.<br/><br/><b>Mögliche Folgen:</b> „Funktioniert das wirklich?“ / „Was ich daran verändern würde ...“ / „Drei Dinge, auf die ich dabei achte ...“")
    paragraph(pdf, "Eine Serie muss nicht täglich erscheinen. Sie funktioniert, wenn du sie wieder aufgreifst, sobald dir ein passendes Thema begegnet.", BODY, 125)
    footer(pdf, 16)
    pdf.showPage()
    pdf.save()


def build_end(path):
    pdf = canvas.Canvas(str(path), pagesize=A4)
    pdf.setTitle("easy yapping book")
    pdf.setAuthor("EXPERTENBUCH Akademie")

    # 18 · Wochenplan
    header(pdf, 18, "Deine Woche", "Dein Yapping-Wochenplan", "Sieben Tage, sieben mögliche Yappings. Trage ein, was du sagen möchtest, setze den Status und ergänze das Datum, wenn dein Yapping veröffentlicht ist.")
    columns = (
        (X, 58, "Tag"), (X + 60, 260, "Thema oder Anlass"),
        (X + 322, 112, "Status"), (X + 436, 83, "Veröffentlichungs-\nDatum"),
    )
    top = 596
    for x, width, title in columns:
        pdf.setFillColor(PINK)
        pdf.roundRect(x, top - 31, width, 31, 5, fill=1, stroke=0)
        pdf.setFillColor(white)
        pdf.setFont("Montserrat-Bold", 6.3 if "\n" in title else 6.9)
        lines = title.split("\n")
        for index, line in enumerate(lines):
            pdf.drawCentredString(x + width / 2, top - 16 - (index * 9), line)
    weekdays = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
    for row, day in enumerate(weekdays):
        row_top = top - 35 - row * 62
        pdf.setFillColor(PINK_LIGHT)
        pdf.roundRect(X, row_top - 49, 58, 49, 5, fill=1, stroke=0)
        pdf.setFillColor(INK)
        pdf.setFont("Montserrat-Bold", 7.2)
        pdf.drawCentredString(X + 29, row_top - 28, day)
        field(pdf, f"plan_inhalt_{row + 1}", X + 60, row_top, 260, 49, multiline=True, size=8.3)
        status(pdf, f"plan_status_{row + 1}", X + 322, row_top, 112, 49)
        field(pdf, f"plan_datum_{row + 1}", X + 436, row_top, 83, 49, multiline=False, size=7.2, tooltip="Veröffentlichungs-Datum im Format TT.MM.")
    paragraph(pdf, "Der Status ist digital auswählbar. Das Veröffentlichungsdatum kannst du als TT.MM. eintragen – oder die Vorlage ausdrucken und mit der Hand nutzen.", SMALL, 104)
    footer(pdf, 18)
    pdf.showPage()

    # 19 · Versprechen
    header(pdf, 19, "Dein Versprechen", "Mein Yapping-Versprechen")
    paragraph(pdf, "30 Tage liegen hinter dir. Vielleicht war nicht jedes Yapping leicht. Aber du hast erlebt, dass du sprechen kannst, ohne dich zu verstellen. Halte fest, worauf du beim Yapping zurückkommen möchtest.", BODY, 683)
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
    field(pdf, "commitment_datum", X, 147, 174, 27, multiline=False)
    label(pdf, "Unterschrift", X + 224, 158)
    field(pdf, "commitment_unterschrift", X + 224, 147, 264, 27, multiline=False)
    pdf.setFillColor(PINK)
    pdf.setFont("Raleway-SemiBold", 12.3)
    pdf.drawString(X, 104, "Ich spreche nicht so, wie andere es erwarten.")
    pdf.setFillColor(INK)
    pdf.setFont("Raleway", 12.3)
    pdf.drawString(X, 84, "Ich spreche so, dass ich mich selbst darin wiedererkenne.")
    footer(pdf, 19)
    pdf.showPage()
    pdf.save()


with TemporaryDirectory(prefix="easy-yapping-workbook-") as directory:
    temporary = Path(directory)
    initial = temporary / "initial.pdf"
    middle = temporary / "middle.pdf"
    end = temporary / "end.pdf"
    build_initial(initial)
    build_middle(middle)
    build_end(end)
    writer = PdfWriter()
    for section in (initial, WEEK_PDFS[0], WEEK_PDFS[1], WEEK_PDFS[2], middle, WEEK_PDFS[3], end):
        writer.append(str(section))
    # Auch die unverändert übernommenen Wochen-Worksheets bekommen denselben
    # Footer wie die eigens gestalteten Buchseiten. Das Cover bleibt frei.
    for page_number, page in enumerate(writer.pages[1:], start=2):
        footer_overlay = temporary / f"footer-{page_number}.pdf"
        build_footer_overlay(footer_overlay, page_number)
        page.merge_page(PdfReader(str(footer_overlay)).pages[0], over=True)
    writer.add_metadata({"/Title": "easy yapping book", "/Author": "EXPERTENBUCH Akademie"})
    with OUT.open("wb") as stream:
        writer.write(stream)

print(f"Erstellt: {OUT}")
