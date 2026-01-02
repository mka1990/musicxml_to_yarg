# 🚀 Quick Start - MusicXML to YARG PyCharm Projekt

## Installation & Setup (5 Minuten)

### 1. Entpacken
```bash
# Windows
Rechtsklick → Alle extrahieren

# Mac/Linux
tar -xzf musicxml_to_yarg_project.tar.gz
```

### 2. In PyCharm öffnen
- **PyCharm Community** öffnen
- **File** → **Open**
- Ordner `musicxml_to_yarg` auswählen
- **OK** klicken

### 3. Python Interpreter prüfen (optional)
- **File** → **Settings** → **Project: musicxml_to_yarg** → **Python Interpreter**
- Python 3.10+ sollte ausgewählt sein
- Keine externen Packages nötig!

---

## 🎸 Erste Verwendung

### Schritt 1: MusicXML vorbereiten
Lege deine `.musicxml` Datei in den `input/` Ordner:
```
musicxml_to_yarg/
└── input/
    └── mein_song.musicxml  ← HIER!
```

### Schritt 2: Parameter anpassen
Öffne `run.py` in PyCharm und passe an:

```python
# Zeile 14-15: Pfad zur MusicXML-Datei
MUSICXML_FILE = "input/mein_song.musicxml"  # ← ÄNDERN!

# Zeile 21: Welche Instrumente?
INSTRUMENTS = ['guitar', 'bass', 'drums', 'vocals']  # oder nur ['drums']

# Zeile 24: Visualisierung erstellen?
CREATE_VISUALIZATION = True  # True = HTML wird erstellt
```

### Schritt 3: Ausführen
- **Rechtsklick** auf `run.py`
- **Run 'run'** klicken
- **ODER**: ▶️ Button oben rechts klicken

### Schritt 4: Ergebnisse prüfen
```
musicxml_to_yarg/
└── output/
    ├── mein_song.chart  ← .chart Datei für YARG
    └── mein_song.html   ← Visualisierung (in Chrome öffnen!)
```

---

## 📊 Was macht die HTML-Visualisierung?

Die HTML-Datei zeigt dir **grafisch**:
- ✅ Welche Instrumente konvertiert wurden
- 🎨 Welche instrument-names auf welche Farben/Lanes gemappt wurden
- 📊 Statistiken (Anzahl Noten pro Schwierigkeitsgrad)
- 🥁 Drum-Mapping Übersicht (z.B. "Crash → Blue Cymbal")

**Öffne die HTML-Datei einfach in Chrome und bewundere das Mapping!**

---

## 🎯 Beispiele

### Beispiel 1: Nur Drums konvertieren
```python
# In run.py
MUSICXML_FILE = "input/metal_song.musicxml"
INSTRUMENTS = ['drums']  # Nur Drums!
```

### Beispiel 2: Ohne Visualisierung
```python
# In run.py
CREATE_VISUALIZATION = False  # Keine HTML
```

### Beispiel 3: Custom Output-Pfad
```python
# In run.py
OUTPUT_CHART = "output/custom_name.chart"
VISUALIZATION_FILE = "output/custom_visualization.html"
```

---

## 🔧 Troubleshooting

### Problem: "MusicXML-Datei nicht gefunden"
**Lösung 1**: Prüfe ob die Datei wirklich im `input/` Ordner liegt
**Lösung 2**: Verwende absoluten Pfad:
```python
MUSICXML_FILE = "C:/Users/Kanni/Desktop/song.musicxml"
```

### Problem: "No module named 'config'"
**Lösung**: Du musst das Projekt als Ganzes öffnen (Ordner `musicxml_to_yarg`), nicht einzelne Dateien!

### Problem: "Keine Drum-Noten gefunden"
**Lösung**: Deine MusicXML hat keinen "Drums" Part. Prüfe mit:
```bash
python analyze_instruments.py input/song.musicxml
```

---

## 📁 Projektstruktur (vollständig)

```
musicxml_to_yarg/
├── run.py                          # ← AUSFÜHREN!
├── chart_generator.py              # Hauptlogik
├── legacy_converter.py             # Original-Script (Backup)
├── README.md                       # Dokumentation
│
├── config/
│   └── instrument_mapping.py       # Mapping-Konfiguration (anpassbar!)
│
├── core/                           # Wird noch generiert beim ersten Run
│   ├── musicxml_parser.py
│   ├── chart_generator.py
│   └── chart_writer.py
│
├── utils/                          # Wird noch generiert
│   └── visualizer.py
│
├── input/                          # Deine MusicXML-Dateien
│   └── (leer)
│
└── output/                         # Generierte .chart & .html
    └── (leer)
```

---

## 🎮 Vollständiger Workflow

```
1. klang.io
   └─→ Song transkribieren
       └─→ Als MusicXML exportieren

2. Dieses Tool (PyCharm)
   └─→ run.py ausführen
       └─→ .chart generiert

3. Moonscraper Chart Editor (optional)
   └─→ Chart verfeinern (HOPOs, Star Power, etc.)

4. YARG / Clone Hero
   └─→ Spielen! 🎸
```

---

## 💡 Pro-Tipps

1. **Visualisierung zuerst prüfen**: Schaue dir die HTML an BEVOR du die Chart in Moonscraper öffnest. So siehst du sofort ob das Mapping passt!

2. **Nur ein Instrument testen**: Starte mit `INSTRUMENTS = ['drums']` um schnell zu testen

3. **Legacy Converter**: Das originale `musicxml_to_chart.py` Script ist als `legacy_converter.py` vorhanden falls du es einzeln nutzen willst

4. **Mapping anpassen**: Öffne `config/instrument_mapping.py` um das Drum-Mapping anzupassen

---

## 🎉 Das war's!

Du bist bereit! Viel Spaß beim Charting! 🎸🥁🎤

Bei Fragen siehe `README.md` oder die Dokumentations-Dateien im Projekt.
