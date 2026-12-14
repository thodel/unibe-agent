---
name: unibe-ci
description: Erstellt Word-Dokumente (.docx) im Corporate Design der Universität Bern – Briefe und Berichte mit UniBE-Logo, Absender- und Empfängerblock, UB-Formatvorlagen (Arial 10 pt) und Fusszeile. Verwenden, sobald ein Brief, Antrag, Bericht, Gesuch, eine Stellungnahme oder ein anderes Word-Dokument für die Universität Bern, ein Institut, das Walter Benjamin Kolleg oder die Digital Humanities entstehen soll, oder wenn nach "UniBE-Vorlage", "CI der Uni Bern" oder "Corporate Design" gefragt wird. Liefert auch Farben und Logos für andere Formate und prüft PowerPoint-Präsentationen (.pptx) vor der Abgabe.
---

# UniBE Corporate Design (Word)

Dieser Skill füllt zwei geprüfte Vorlagen, die aus der offiziellen UniBE-Briefvorlage
abgeleitet sind. Seitenformat, Ränder, Logo, Formatvorlagen und Fusszeile stammen aus der
Vorlage – **baue das Layout nie selbst nach**, sondern liefere nur Inhalt als JSON.

Pfade (im Container):

- Skript: `~/.openhands/skills/unibe-ci/scripts/unibe_docx.py`
- Vorlagen: `~/.openhands/skills/unibe-ci/templates/unibe-brief.docx`, `unibe-bericht.docx`
- Beispiele: `~/.openhands/skills/unibe-ci/examples/brief.json`, `bericht.json`
- Logos: `~/.openhands/skills/unibe-ci/assets/logo-unibe.png`, `logo-dh.png`

## Ablauf

1. Kläre, ob ein **Brief** (an jemanden adressiert) oder ein **Bericht** (Titel, Kapitel)
   gebraucht wird. Fehlen Absender, Empfänger oder Einheit, frage nach – erfinde keine
   Adressen, Telefonnummern oder Namen.
2. Schreibe den Inhalt als JSON-Datei in den Workspace, z. B. `/projects/brief-xy.json`.
   Nimm das passende Beispiel als Ausgangspunkt (`cat` es zuerst).
3. Erzeuge das Dokument:

   ```bash
   python3 ~/.openhands/skills/unibe-ci/scripts/unibe_docx.py /projects/brief-xy.json /projects/brief-xy.docx
   ```

4. Meldet das Skript `Achtung, nicht gefüllt: …`, ergänze das genannte Feld und starte neu.
5. Sag der Person, wo die Datei liegt. Eine PDF-Umwandlung ist im Container nicht
   installiert; die Person öffnet die .docx in Word und exportiert dort.

## JSON-Felder

| Feld | Brief | Bericht | Inhalt |
|---|---|---|---|
| `vorlage` | `"brief"` | `"bericht"` | Pflicht |
| `absenderzeile` | ✓ | – | eine Zeile über der Adresse: „Einheit, Strasse, PLZ Ort, Schweiz“ |
| `empfaenger` | ✓ | – | Liste von Zeilen |
| `datum` | ✓ | – | z. B. `"Bern, 15.10.2026"` |
| `betreff` | ✓ | – | fett, eine Zeile |
| `anrede` | ✓ | – | z. B. `"Sehr geehrte Frau Muster"` |
| `titel`, `untertitel` | – | ✓ | Titel des Berichts |
| `einheit_oben` | ✓ | ✓ | rechte Spalte, normal (z. B. übergeordnete Einheit) |
| `einheit` | ✓ | ✓ | rechte Spalte, fett (eigene Einheit) |
| `absender_adresse` | ✓ | ✓ | Fusszeile Seite 1, links: Liste (Name/Einheit, Strasse, PLZ Ort, Schweiz) |
| `kontakt` | ✓ | ✓ | Fusszeile Seite 1, rechts: Liste (Telefon, E-Mail, Website) |
| `text` | ✓ | ✓ | Liste von Blöcken, siehe unten |
| `gruss` | ✓ | – | z. B. `"Freundliche Grüsse"` |
| `unterschrift` | ✓ | – | Liste von Personen, je eine Liste von Zeilen: `[["Name", "Funktion"], …]` |
| `autor` | optional | optional | Dokumenteigenschaft |

Blöcke in `text`:

- `"Absatz"` – Grundtext; `**fett**` innerhalb des Texts ist erlaubt
- `""` – Leerzeile
- `{"titel1": "1 Kapitel"}`, `{"titel2": "1.1 Abschnitt"}` – Zwischentitel
- `{"liste": ["Punkt", "Punkt"]}` – Aufzählung mit Gedankenstrich
- `{"tabelle": [["Kopf", "Kopf"], ["Wert", "Wert"]], "summenzeile": true}` – erste Zeile
  ist Kopfzeile, letzte Spalte rechtsbündig; `summenzeile` macht die letzte Zeile fett mit Linie
- `{"seitenumbruch": true}`

## Regeln des Corporate Designs

- Schrift **Arial**; Grundtext 10 pt mit festem Zeilenabstand, Betreff fett. Keine anderen
  Schriften, keine Farbe im Fliesstext.
- Das Logo steht immer oben rechts auf Seite 1 und wird **nicht** verändert, verzerrt,
  eingefärbt oder ersetzt. Kein zweites Logo in den Briefkopf.
- Keine Unterschriften als Bild einfügen. Unterschrieben wird von Hand oder digital durch
  die Person selbst.
- Schweizer Rechtschreibung: „ss“ statt „ß“, Datum `TT.MM.JJJJ`, Beträge `2040 CHF`.
- Ändere die Vorlagen in `templates/` nicht. Wenn etwas fehlt, sag es der Person.

## Präsentationen (.pptx): vor der Abgabe prüfen (Pflicht)

Für Folien gibt es hier keine Vorlage. Arbeitest du mit einer UniBE-PowerPoint-Vorlage der Person
(z. B. mit python-pptx), gilt beim Erzeugen:

1. Nur die Platzhalter des Layouts verwenden. Eine Position nie teilweise ändern: entweder gar
   nicht oder alle vier Werte (`left`, `top`, `width`, `height`). Nur `shape.width` zu setzen
   macht die übrigen Werte 0 – die Box landet oben links mit Höhe 0.
2. Zweispaltige Layouts (zwei `half`-Platzhalter) beide füllen oder ein einspaltiges Layout nehmen,
   statt eine Spalte aufzuziehen.
3. Keine Markdown-Zeichen als Text: `*x*` → kursiver Run (`run.font.italic = True`),
   `**x**` → fett, Links als Hyperlink.
4. Sprechernotizen in der Sprache der Folien, ausser die Person verlangt ausdrücklich etwas anderes.
   Auch wenn eine Vorlage oder ein altes JSON deutsche Notizen enthält: übersetzen. Zitierte Werktitel
   bleiben in ihrer Sprache.
5. Platzhalter ohne Inhalt löschen; kein Vorlagentext („Titel A …“, „1. Ebene 20pt.“) stehen lassen.

Nach **jedem** Speichern:

```bash
python3 -I ~/.openhands/skills/unibe-ci/scripts/check_pptx.py /projects/folien.pptx
```

`OK` (Exit 0): fertig. Sonst jede gemeldete Zeile beheben, speichern, erneut prüfen. Erst abgeben,
wenn die Prüfung nichts mehr meldet; bleibt nach zwei Runden etwas übrig, sag es der Person.

| Meldung | Ursache | Behebung |
|---|---|---|
| `Breite/Höhe 0` | Platzhalter nur teilweise verschoben | alle vier Werte setzen oder Layout-Position lassen |
| `unvollständige Position auf der Folie` | nur Grösse (`<a:ext>`) ohne Position gesetzt, oder umgekehrt | alle vier Werte setzen oder die Position ganz dem Layout überlassen |
| `ragt über den Folienrand` | Position + Grösse grösser als die Folie | innerhalb der Layout-Ränder bleiben |
| `Text läuft vermutlich über` | zu viel Text für die Box (Schätzung) | kürzen oder auf zwei Folien verteilen, Schrift nicht verkleinern |
| `Markdown nicht umgewandelt` | `*…*`, `**…**`, `#`, `` `…` ``, `[…](…)` als Text | in Formatierung umwandeln |
| `Vorlagentext stehengeblieben` | Platzhaltertext der Vorlage | füllen oder Platzhalter löschen |
| `Notizen in anderer Sprache als die Folien` | Notizen und Folien in verschiedenen Sprachen | Notizen in der Folien-Sprache schreiben |

Die Prüfung braucht nur Python (kein python-pptx) und schaut nicht ins Bild: Sag der Person,
dass sie die Folien in PowerPoint kurz durchsehen soll.

## Andere Formate (HTML, Grafiken, Folien)

Für Webseiten, Diagramme oder Präsentationen gibt es hier keine Vorlage. Halte dich dann an:

- Schwarz `#000000` für Text, Weiss als Fläche, Rot nur als Akzent.
- UniBE-Rot aus dem Logo: `#FF0033` (aus der Logo-Datei gemessen, nicht aus einem
  CI-Handbuch – für Druck den offiziellen Wert erfragen).
- Digital Humanities (Logo `logo-dh.png`): Türkis `#36B5B6`, Rot `#E6002E`.
- Schrift Arial bzw. eine serifenlose Systemschrift.
- Logos nur als ganze Datei aus `assets/` verwenden, mit Freiraum ringsum.
