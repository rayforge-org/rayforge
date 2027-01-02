# Exportieren aus Rayforge

## Ruida-RD-Dateien exportieren

Wähle eine Ruida-RPA-Maschine und dann **Datei → Export Ruida RD (Experimental)...**. Die Datei
verwendet die Einstellungen der ausgewählten Maschine; es wird keine Verbindung zum Controller
hergestellt und keine Datei hochgeladen.

Der Export ist experimentell und wurde nicht an einem Controller überprüft. Prüfe Auftrag und
Maschineneinstellungen und beachte die Sicherheitsanweisungen des Herstellers. Der Export behebt
keinen „XY Frame over size“-Fehler.

## Ruida-RD-Dateien hochladen (experimentell)

Verbinde eine Ruida-RPA-Maschine direkt über UDP und trenne andere Ruida-Maschinen. Wähle **Machine
→ Upload Ruida RD (Experimental)...**, eine lokale `.rd`-Datei und einen unbenutzten
Controller-Dateinamen mit 1–9 druckbaren ASCII-Zeichen. Prüfe Maschine und IP-Adresse sowie den
Stillstand des Controllers und die vom Hersteller vorgeschriebenen Schutzmaßnahmen.

Wähle zum Trennen jede andere Maschine aus und verwende im Stillstand **Machine → Disconnect
Ruida...**. Zum späteren Verbinden wähle sie aus und verwende **Machine → Reconnect Ruida**.

Der Upload wurde nicht am Controller überprüft. Obwohl kein Startbefehl gesendet wird, kann die
Maschine unerwartet starten oder eine Datei überschreiben. Ein begonnener Upload lässt sich nicht
sicher abbrechen und behebt keine Rahmengrößenfehler. Prüfe den Controller vor einem manuellen
Start.

Nach einem unklaren oder unterbrochenen Upload blockiert Rayforge Ruida-Verbindungen. Sichere den
Laser und prüfe Controller, Warteschlange und Dateien. Erst wenn der Controller sicher und im
Stillstand ist, wähle **Machine → Recover Ruida Upload...** und bestätige. Falls eine Verbindung
nicht getrennt werden kann, starte Rayforge neu. Die Sperre gilt nur für Rayforge-Prozesse mit
demselben Konfigurationsverzeichnis, nicht für andere Programme.

Diese Entwicklungsumgebung benötigt das modifizierte `ruida-pa`-Checkout in Rayforge. Paketierte
Versionen enthalten die Upload-Implementierung noch nicht.

Rayforge unterstützt mehrere Exportoptionen für verschiedene Zwecke:

- **G-Code** - Maschinensteuerungsausgabe zum Ausführen von Aufträgen
- **HPGL** - Vektorausgabe für Stiftplotter und Schneideplotter
- **Objekt-Export** - Einzelne Werkstücke in Vektorformate exportieren
- **Dokument-Export** - Alle Werkstücke als einzelne Datei exportieren

---

## Objekte exportieren

Du kannst jedes Werkstück in Vektorformate exportieren zur Verwendung in Design-Software,
CAD-Anwendungen oder zur Archivierung.

### Wie man exportiert

1. **Werkstück auswählen** auf der Canvas
2. **Objekt → Objekt exportieren... wählen** (oder Rechtsklick → Objekt exportieren...)
3. **Format und** Speicherort auswählen

### Verfügbare Formate

| Format  | Erweiterung | Beschreibung                                                                                                                |
| ------- | ----------- | --------------------------------------------------------------------------------------------------------------------------- |
| **RFS** | `.rfs`      | Rayforge's natives parametrisches Skizzenformat. Bewahrt alle Bedingungen und kann zum Bearbeiten wieder importiert werden. |
| **SVG** | `.svg`      | Scalable Vector Graphics. Weit kompatibel mit Design-Software wie Inkscape, Illustrator und Webbrowsern.                    |
| **DXF** | `.dxf`      | Drawing Exchange Format. Kompatibel mit den meisten CAD-Anwendungen wie AutoCAD, FreeCAD und LibreCAD.                      |
| **CDR** | `.cdr`      | CorelDRAW-Zeichnung. Öffnet in CorelDRAW und anderen Vektoreditoren.                                                        |

### Export-Hinweise

- **SVG, DXF und CDR** exportieren die aufgelöste Geometrie (nicht parametrische Bedingungen)
- Exporte verwenden **Millimeter-Einheiten**
- Geometrie ist auf tatsächliche Abmessungen skaliert (Weltkoordinaten)
- Mehrere Teilpfade (getrennte Formen) werden als separate Elemente bewahrt

### Anwendungsfälle

**Designs teilen:**

- Nach SVG exportieren zum Teilen mit Inkscape-Benutzern
- Nach DXF exportieren für CAD-Software-Benutzer

**Weiterbearbeitung:**

- Nach SVG/DXF/CDR exportieren, in externer Software bearbeiten, wieder importieren

**Archivierung:**

- RFS für skizzenbasierte Designs verwenden um Bearbeitbarkeit zu bewahren
- SVG/DXF/CDR für langfristige Speicherung oder Nicht-Rayforge-Benutzer

---

## Dokumente exportieren

Du kannst alle Werkstücke in einem Dokument in eine einzelne Vektordatei exportieren. Dies ist
nützlich zum Teilen kompletter Projekte oder Erstellen von Backups in Standardformaten.

### Wie man exportiert

1. **Datei → Dokument exportieren... wählen**
2. **Format auswählen** (SVG, DXF oder CDR)
3. **Speicherort wählen**

### Verfügbare Formate

| Format  | Erweiterung | Beschreibung                                                                                             |
| ------- | ----------- | -------------------------------------------------------------------------------------------------------- |
| **SVG** | `.svg`      | Scalable Vector Graphics. Weit kompatibel mit Design-Software wie Inkscape, Illustrator und Webbrowsern. |
| **DXF** | `.dxf`      | Drawing Exchange Format. Kompatibel mit den meisten CAD-Anwendungen wie AutoCAD, FreeCAD und LibreCAD.   |
| **CDR** | `.cdr`      | CorelDRAW-Zeichnung. Öffnet in CorelDRAW und anderen Vektoreditoren.                                     |

### Export-Hinweise

- Alle Teile aus allen Workflows werden in einer einzigen Datei kombiniert
- Werkstückpositionen werden bewahrt
- Leere Werkstücke werden übersprungen
- Der Begrenzungsrahmen umfasst die gesamte Geometrie
- **CDR** schreibt eine CorelDRAW-Zeichnung (Version 12) mit der Geometrie als Kurven auf einer
  Ebene und einer schwarzen Haarlinien-Kontur

### Anwendungsfälle

- **Projekt-Teilung**: Gesamtes Projekt für Zusammenarbeit exportieren
- **Backup**: Visuelles Archiv deiner Arbeit erstellen
- **Weiterbearbeitung**: Das gesamte Design in Inkscape oder CAD-Software übernehmen

---

## G-Code exportieren

Generierter G-Code enthält alles genau so, wie es an die Maschine gesendet würde. Das genaue Format,
die Befehle, numerische Präzision usw. hängen von den Einstellungen der aktuell ausgewählten
Maschine und ihres G-Code-Dialekts ab.

---

### Export-Methoden

### Methode 1: Dateimenü

**Datei G-Code exportieren** (Strg+E)

- Öffnet Datei-Speichern-Dialog
- Speicherort und Dateinamen wählen
- G-Code wird generiert und gespeichert

### Methode 2: Kommandozeile

```bash
# Aus Kommandozeile exportieren (falls unterstützt)
rayforge --export ausgabe.gcode eingabe.svg
```

---

### G-Code-Ausgabe

Generierter G-Code enthält alles genau so, wie es an die Maschine gesendet würde. Das genaue Format,
die Befehle, numerische Präzision usw. hängen von den Einstellungen der aktuell ausgewählten
Maschine und ihres G-Code-Dialekts ab.

---

## HPGL exportieren

Für Stiftplotter und Schneideplotter, die HPGL unterstützen, wähle einen
**HPGL-Plotter/Schneideplotter**-Maschinentreiber und dann **Datei → G-Code exportieren...**
(Strg+E). Der Speichern-Dialog verwendet standardmäßig `.hpgl` und akzeptiert auch `.plt` und
`.hgl`.

Rayforge gibt Vektor-HPGL mit absoluten `PA`-Bewegungen, modalem `PU`/`PD`-Stiftstatus,
Werkzeug-/Stiftauswahl und optionalen Kraft-/Geschwindigkeitsbefehlen aus. Kraft wird pro Werkzeug
in den HPGL-Treibereinstellungen konfiguriert. Die Schnittgeschwindigkeit jedes Schritts wird über
die maximale Schnittgeschwindigkeit der Maschine und die Treibereinstellung Maximum VS auf HPGL `VS`
abgebildet; die Fahrgeschwindigkeit ist nicht separat steuerbar. Die Standardkalibrierung (maximale
Schnittgeschwindigkeit 1000 mm/min, Maximum VS 10) gibt bei 500 mm/min `VS5` aus.

- Werkzeug 0: Stift 1, `FS250`
- Werkzeug 1: Stift 2, `FS350`

Nur Vektoraufträge werden unterstützt; Raster-/Scanline-Operationen werden mit einem Fehler
abgelehnt. Rayforge schreibt nicht direkt auf `/dev/usb/lp0` oder andere Geräteknoten und
implementiert keine Drosselung. Gib die exportierte Datei mit dem normalen durchflussgesteuerten
Arbeitsablauf deines Schneideplotters aus, zum Beispiel:

```bash
pv -L 1k job.hpgl | sudo tee /dev/usb/lp0 > /dev/null
```

---

## Verwandte Seiten

- [Dateien importieren](importing) - Designs in Rayforge importieren
- [Unterstützte Formate](formats) - Dateiformat-Details
- [G-Code-Dialekte](../reference/gcode-dialects.md) - Dialekt-Unterschiede
- [Hooks & Makros](../machine/hooks-macros.md) - Ausgabe anpassen
- [3D-Vorschau](../ui/3d-preview.md) - Vor dem Export voranschauen
