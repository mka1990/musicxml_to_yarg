# 📦 MusicXML to YARG - Projekt-Übersicht

## ✅ Was ist alles enthalten?

### 📄 Hauptdateien
- **`run.py`** ← HIER STARTEN! Ausführbares Hauptfile
- **`chart_generator.py`** - Generierungsmethode (alle 4 Instrumente)
- **`legacy_converter.py`** - Komplettes Original-Script (Backup)
- **`setup.py`** - Automatisches Setup beim ersten Run

### 📚 Dokumentation
- **`README.md`** - Vollständige Projektdokumentation
- **`QUICK_START.md`** - 5-Minuten-Schnellstart-Anleitung
- **`PROJECT_OVERVIEW.md`** - Diese Datei

### ⚙️ Konfiguration (anpassbar!)
- **`config/instrument_mapping.py`** - Instrument-Name zu Lane/Farbe Mapping
  - DRUM_MAPPING - Alle Drum-Instrumente
  - GUITAR_LANE_COLORS - Guitar Farben
  - BASS_LANE_COLORS - Bass Farben

### 🔧 Core-Module
- **`core/musicxml_parser.py`** - MusicXML Parser
- **`core/chart_generator.py`** - Chart Generator mit allen Features
- **`core/chart_writer.py`** - .chart Writer

### 🎨 Utilities
- **`utils/visualizer.py`** - HTML-Visualisierung Generator

### 📁 Arbeitsverzeichnisse
- **`input/`** - Lege deine MusicXML-Dateien hier ab
- **`output/`** - Generierte .chart und .html Dateien

---

## 🎯 Wichtigste Funktionen

### 1. Generierungsmethode (`chart_generator.py`)
```python
generate_chart(
    musicxml_path: str,                    # Pfad zur MusicXML
    output_chart_path: str = None,        # Optional: Output-Pfad
    instruments: List[str] = None,         # ['guitar', 'bass', 'drums', 'vocals']
    create_visualization: bool = True,     # HTML erstellen?
    visualization_path: str = None         # Optional: HTML-Pfad
) -> dict  # Returns: Statistiken
```

**Standard-Verhalten:**
- Alle 4 Instrumente werden konvertiert
- HTML-Visualisierung wird erstellt
- Output-Pfad = Input-Pfad mit .chart Endung

### 2. Instrument Mapping (`config/instrument_mapping.py`)

**Drum-Mapping:**
```python
DRUM_MAPPING = {
    'snare drum': (DrumPad.SNARE, False, 'Red', 'Snare Drum'),
    'closed hi-hat': (DrumPad.TOM_1, True, 'Yellow', 'Closed Hi-Hat 🥁'),
    # ... 34 weitere Mappings
}
```

**Struktur:** `instrument_name: (Pad, is_cymbal, farbe, beschreibung)`

### 3. HTML-Visualisierung (`utils/visualizer.py`)

Erstellt automatisch eine grafische Darstellung:
- ✅ Konvertierte Instrumente
- 🎨 Farb-kodiertes Mapping
- 📊 Noten-Statistiken
- 🥁 Drum-Pad-Zuordnung

---

## 🎸 Verwendung in PyCharm

### Methode 1: run.py (Empfohlen)
1. Öffne `run.py`
2. Passe Parameter an (Zeile 14-25):
   ```python
   MUSICXML_FILE = "input/mein_song.musicxml"
   INSTRUMENTS = ['guitar', 'bass', 'drums', 'vocals']
   ```
3. Klicke ▶️ **Run 'run'**

### Methode 2: Als Bibliothek
```python
from chart_generator import generate_chart

stats = generate_chart(
    musicxml_path="input/song.musicxml",
    instruments=['drums'],  # Nur Drums
    create_visualization=True
)

print(f"Konvertiert: {stats['instruments'].keys()}")
```

### Methode 3: Command Line
```bash
python run.py

# Oder mit dem Legacy-Converter:
python legacy_converter.py input/song.musicxml output.chart Drums
```

---

## 🔧 Anpassungen

### Drum-Mapping ändern

**Datei:** `config/instrument_mapping.py`

**Beispiel:** Tambourine als GOOD markieren
```python
DRUM_MAPPING = {
    # ... existing mappings ...
    'tambourine': (DrumPad.TOM_1, False, 'Yellow', 'Tambourine'),
}
```

### Neue Instrumente hinzufügen

```python
# In config/instrument_mapping.py
DRUM_MAPPING = {
    'cowbell': (DrumPad.TOM_3, False, 'Green', 'Cowbell'),  # Neu!
}
```

### Guitar Pitch-Mapping ändern

**Datei:** `legacy_converter.py` (Zeile ~350)

```python
def pitch_to_lane(self, pitch: int, difficulty: str = 'Expert') -> int:
    relative_pitch = pitch % 12
    # HIER anpassen:
    if relative_pitch in [0, 1]:
        return 0  # Green
    # ...
```

---

## 📊 Dateigrößen

```
Gesamt: ~50 KB (komprimiert: ~19 KB)

legacy_converter.py:  35 KB  (komplettes Original-Script)
chart_generator.py:    9 KB  (Hauptlogik)
instrument_mapping.py: 6 KB  (Mapping-Konfiguration)
visualizer.py:        10 KB  (HTML-Generator)
Andere:                5 KB
```

---

## 🎮 Workflow

```
┌─────────────┐
│  klang.io   │  Song transkribieren
└──────┬──────┘
       │ Export als MusicXML
       ▼
┌─────────────┐
│  run.py     │  Konvertieren (alle Instrumente)
└──────┬──────┘
       │ .chart + .html
       ▼
┌─────────────┐
│  Chrome     │  HTML-Visualisierung prüfen
└──────┬──────┘
       │ Mapping OK?
       ▼
┌─────────────┐
│ Moonscraper │  Chart verfeinern (optional)
└──────┬──────┘
       │ HOPOs, Star Power, etc.
       ▼
┌─────────────┐
│ YARG/Clone  │  Spielen! 🎸
│   Hero      │
└─────────────┘
```

---

## 🐛 Häufige Probleme

### "No module named 'config'"
**Ursache:** Projekt nicht als Ganzes geöffnet
**Lösung:** Öffne den **Ordner** `musicxml_to_yarg`, nicht einzelne Dateien

### "MusicXML-Datei nicht gefunden"
**Ursache:** Falscher Pfad in `run.py`
**Lösung:** 
1. Lege Datei in `input/` Ordner
2. Oder verwende absoluten Pfad: `C:/Users/.../song.musicxml`

### "Keine Drum-Noten gefunden"
**Ursache:** MusicXML hat keinen "Drums" Part
**Lösung:** Prüfe mit Analyze-Tool oder öffne MusicXML in einem Editor

### Core-Module leer?
**Ursache:** Setup noch nicht ausgeführt
**Lösung:** `python setup.py` ausführen (passiert automatisch beim ersten Run)

---

## 💡 Pro-Tipps

1. **Visualisierung zuerst!** 
   Schaue dir IMMER zuerst die HTML-Datei an, bevor du die Chart öffnest

2. **Schrittweise testen**
   Starte mit `INSTRUMENTS = ['drums']` für schnelles Feedback

3. **Mapping anpassen**
   `config/instrument_mapping.py` ist deine zentrale Konfiguration

4. **Legacy-Script**
   `legacy_converter.py` kann auch standalone verwendet werden

5. **Git-Versionierung**
   Projekt ist Git-ready! Erstelle ein Repo für deine Anpassungen

---

## 📋 Checklist für neue Songs

- [ ] MusicXML in `input/` Ordner kopieren
- [ ] `run.py` öffnen → Pfad anpassen
- [ ] ▶️ Run klicken
- [ ] HTML-Visualisierung prüfen
- [ ] .chart in Moonscraper öffnen (optional)
- [ ] song.ogg hinzufügen
- [ ] In YARG testen

---

## 🎉 Das war's!

Projekt ist **vollständig und sofort einsatzbereit**!

Bei Fragen siehe:
- `README.md` - Vollständige Doku
- `QUICK_START.md` - 5-Minuten-Start
- `config/instrument_mapping.py` - Mapping-Details

**Happy Charting! 🎸🥁🎤**
