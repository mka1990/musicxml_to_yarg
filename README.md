# 🎸 MusicXML to YARG Chart Generator

PyCharm-Projekt zur Konvertierung von MusicXML-Dateien zu YARG/Clone Hero .chart-Dateien.

## 🚀 Quick Start

### 1. Projekt in PyCharm öffnen
- **File** → **Open** → Wähle den `musicxml_to_yarg` Ordner

### 2. MusicXML-Datei vorbereiten
- Lege deine `.musicxml` Datei in den `input/` Ordner
- Oder passe den Pfad in `run.py` an

### 3. Parameter anpassen (in `run.py`)
```python
MUSICXML_FILE = "input/song.musicxml"  # Pfad zur MusicXML
INSTRUMENTS = ['guitar', 'bass', 'drums', 'vocals']  # Welche Instrumente?
CREATE_VISUALIZATION = True  # HTML-Visualisierung erstellen?
```

### 4. Ausführen
- Öffne `run.py` in PyCharm
- Klicke auf ▶️ **Run 'run'**
- Fertig! 🎉

## 📁 Projektstruktur

```
musicxml_to_yarg/
├── run.py                      # ← HAUPTDATEI ZUM AUSFÜHREN
├── chart_generator.py          # Hauptgenerierungs-Logik
├── config/
│   └── instrument_mapping.py   # Instrument-Mappings
├── core/
│   ├── musicxml_parser.py      # MusicXML Parser
│   ├── chart_generator.py      # Chart Generator
│   └── chart_writer.py         # Chart Writer
├── utils/
│   └── visualizer.py           # HTML-Visualisierung
├── input/                       # Deine MusicXML-Dateien hier
├── output/                      # Generierte Charts & Visualisierungen
└── README.md                   # Diese Datei
```

## 🎵 Unterstützte Instrumente

- **🎸 Gitarre**: 5-Lane (Green/Red/Yellow/Blue/Orange)
- **🎸 Bass**: 5-Lane (DoubleBass Track)
- **🥁 Drums**: 5-Lane mit Pro Drums (Cymbal-Flags)
- **🎤 Vocals**: Lyrics mit Phrase-Erkennung

## 🥁 Drum-Mapping (eDrum-Setup)

| Instrument | eDrum-Pad | Lane | Farbe |
|------------|-----------|------|-------|
| Kick Drum | Kick Pedal | 0 | - |
| Snare | Snare | 1 | Red |
| High Tom / Hi-Hat | Tom 1 | 2 | Yellow |
| Mid Tom / Crash | Tom 2 | 3 | Blue |
| Floor Tom / Ride | Tom 3 | 4 | Green |

**Cymbals werden automatisch mit Flags markiert!** 🥁

## 📊 HTML-Visualisierung

Nach der Generierung wird automatisch ein HTML-File erstellt, das zeigt:
- Welche Instrumente konvertiert wurden
- Welche instrument-names auf welche Lanes gemappt wurden
- Farb-Kodierung für jedes Instrument
- Statistiken (Anzahl Noten, Schwierigkeitsgrade, etc.)

**Öffne die HTML-Datei in Chrome!**

## 🔧 Erweiterte Nutzung

### Nur bestimmte Instrumente generieren
```python
# Nur Gitarre
INSTRUMENTS = ['guitar']

# Nur Drums und Vocals
INSTRUMENTS = ['drums', 'vocals']
```

### Eigenen Output-Pfad festlegen
```python
OUTPUT_CHART = "output/mein_super_song.chart"
VISUALIZATION_FILE = "output/mein_super_song_mapping.html"
```

### Als Bibliothek nutzen
```python
from chart_generator import generate_chart

stats = generate_chart(
    musicxml_path="input/song.musicxml",
    instruments=['guitar', 'drums'],
    create_visualization=True
)
```

## 📋 Requirements

- Python 3.10+
- Keine externen Dependencies! (nur Standard-Library)

## 🎮 Workflow

1. **klang.io**: Song transkribieren → MusicXML exportieren
2. **Dieses Tool**: MusicXML → .chart konvertieren
3. **Moonscraper**: Chart verfeinern (optional)
4. **YARG/Clone Hero**: Spielen! 🎸

## 💡 Tipps

- **Visualisierung prüfen**: Schaue dir die HTML-Datei an um zu sehen welche Instrumente erkannt wurden
- **Moonscraper**: Öffne die .chart und optimiere HOPOs, Star Power, etc.
- **song.ogg**: Vergiss nicht die Audio-Datei hinzuzufügen!

## 🐛 Troubleshooting

**Problem**: "MusicXML-Datei nicht gefunden"
→ **Lösung**: Prüfe den Pfad in `MUSICXML_FILE`, verwende absolute oder relative Pfade

**Problem**: "Keine Drum-Noten gefunden"
→ **Lösung**: Stelle sicher, dass die MusicXML einen "Drums" Part enthält

**Problem**: "Wenige Noten in Chart"
→ **Lösung**: Schaue dir die Visualisierung an - evtl. werden viele Instrumente ignoriert (nur GOOD quality wird gemappt)

## 📞 Support

Siehe die Dokumentation im `docs/` Ordner für Details zu:
- Drum-Instrument-Mapping
- Pitch-to-Lane-Logik für Guitar/Bass
- GOOD Quality Filtering

---

**Viel Spaß beim Charting! 🎸🥁🎤**
