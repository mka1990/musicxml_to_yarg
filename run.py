"""
🎸 MusicXML to YARG Chart Generator - Main Entry Point

Dieses Script kann direkt in PyCharm ausgeführt werden.
Passe die Parameter unten an und klicke auf "Run" (▶️)
"""

from pathlib import Path
import sys

# Führe Setup beim ersten Run aus
try:
    from chart_generator import generate_chart
except ImportError:
    print("⚙️ Erstes Mal? Führe Setup aus...")
    import setup
    setup.setup_project()
    from chart_generator import generate_chart


# =====================================================================
# 📝 PARAMETER - HIER ANPASSEN!
# =====================================================================

# Pfad zur MusicXML-Datei
MUSICXML_FILE = "input/Fences.musicxml"  # ← HIER EINTRAGEN!

# Ausgabe-Pfad für .chart (optional, wenn None: gleicher Name wie Input)
OUTPUT_CHART = None  # oder z.B. "output/mein_song.chart"

# Welche Instrumente sollen konvertiert werden?
# Mögliche Werte: 'guitar', 'bass', 'drums', 'vocals'
INSTRUMENTS = ['guitar', 'bass', 'drums', 'vocals']  # Default: alle

# HTML-Visualisierung erstellen?
CREATE_VISUALIZATION = True

# Pfad für HTML-Visualisierung (optional, wenn None: gleicher Name wie Chart)
VISUALIZATION_FILE = None  # oder z.B. "output/mapping_visualization.html"


# =====================================================================
# 🚀 AUSFÜHRUNG
# =====================================================================

def main():
    """Hauptfunktion - wird beim Run ausgeführt"""
    
    try:
        # Überprüfe ob Input-Datei existiert
        input_path = Path(MUSICXML_FILE)
        if not input_path.exists():
            print("❌ FEHLER: MusicXML-Datei nicht gefunden!")
            print(f"   Gesucht: {input_path.absolute()}")
            print("\n💡 Tipp:")
            print("   1. Lege deine MusicXML-Datei in den 'input/' Ordner")
            print("   2. Oder passe MUSICXML_FILE oben im Code an")
            return
        
        # Generiere Chart
        stats = generate_chart(
            musicxml_path=MUSICXML_FILE,
            output_chart_path=OUTPUT_CHART,
            instruments=INSTRUMENTS,
            create_visualization=CREATE_VISUALIZATION,
            visualization_path=VISUALIZATION_FILE
        )
        
        # Zusammenfassung
        print("\n📊 ZUSAMMENFASSUNG:")
        print("-" * 80)
        for instrument, data in stats['instruments'].items():
            print(f"✓ {instrument.title()}: {data.get('total_notes', 0)} Noten konvertiert")
        
        print("\n🎉 Fertig! Öffne die .chart-Datei in Moonscraper oder YARG!")
        
    except FileNotFoundError as e:
        print(f"❌ Fehler: {e}")
    except Exception as e:
        print(f"❌ Unerwarteter Fehler: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
