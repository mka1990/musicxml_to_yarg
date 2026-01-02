"""
Chart Generator - Hauptgenerierungsfunktion
Konvertiert MusicXML zu .chart mit allen oder spezifischen Instrumenten
"""

import sys
from pathlib import Path
from typing import List, Optional

# Import der Core-Module (werden später erstellt)
from core.musicxml_parser import MusicXMLParser
from core.chart_generator import ChartGenerator
from core.chart_writer import ChartWriter
from utils.visualizer import create_mapping_visualization


def generate_chart(
    musicxml_path: str,
    output_chart_path: str = None,
    instruments: List[str] = None,
    create_visualization: bool = True,
    visualization_path: str = None
) -> dict:
    """
    Generiert eine .chart-Datei aus einer MusicXML-Datei
    
    Args:
        musicxml_path: Pfad zur MusicXML-Eingabedatei
        output_chart_path: Pfad zur .chart-Ausgabedatei (optional, default: gleicher Name wie Input)
        instruments: Liste der zu konvertierenden Instrumente (default: alle)
                    Mögliche Werte: ['guitar', 'bass', 'drums', 'vocals']
        create_visualization: Ob eine HTML-Visualisierung erstellt werden soll
        visualization_path: Pfad zur HTML-Visualisierungsdatei (optional)
    
    Returns:
        Dictionary mit Statistiken und Informationen über die Generierung
    """
    
    # Standardwerte setzen
    if instruments is None:
        instruments = ['guitar', 'bass', 'drums', 'vocals']
    
    # Pfade vorbereiten
    input_path = Path(musicxml_path)
    if not input_path.exists():
        raise FileNotFoundError(f"MusicXML-Datei nicht gefunden: {musicxml_path}")
    
    if output_chart_path is None:
        output_chart_path = input_path.with_suffix('.chart')
    else:
        output_chart_path = Path(output_chart_path)
    
    if visualization_path is None:
        visualization_path = output_chart_path.with_suffix('.html')
    else:
        visualization_path = Path(visualization_path)
    
    # Normalisiere Instrument-Namen
    instruments = [inst.lower() for inst in instruments]
    
    print("=" * 80)
    print("🎸 MusicXML to YARG Chart Generator")
    print("=" * 80)
    print(f"📁 Input:  {input_path}")
    print(f"📁 Output: {output_chart_path}")
    print(f"🎵 Instrumente: {', '.join(instruments)}")
    print("=" * 80)
    
    # Parse MusicXML
    print("\n📖 Parsing MusicXML...")
    parser = MusicXMLParser(str(input_path))
    metadata = parser.extract_metadata()
    tempo = parser.extract_tempo()
    
    print(f"✓ Song: {metadata['name']} by {metadata['artist']}")
    print(f"✓ Tempo: {tempo} BPM")
    
    # Initialisiere Generator
    generator = ChartGenerator(tempo=tempo)
    
    # Sammle Statistiken für Visualisierung
    stats = {
        'metadata': metadata,
        'tempo': tempo,
        'instruments': {},
        'mappings': {}
    }
    
    # Tracks für jedes Instrument
    guitar_tracks = None
    bass_tracks = None
    drum_tracks = None
    vocals_events = None
    star_power_guitar = None
    star_power_bass = None
    star_power_drums = None
    pro_drums = False
    
    # Guitar
    if 'guitar' in instruments:
        print("\n🎸 Konvertiere Gitarre...")
        chord_notes = parser.extract_notes_from_part('Guitar')
        
        if chord_notes:
            print(f"   Gefunden: {len(chord_notes)} Noten")
            guitar_tracks = generator.generate_all_difficulties(chord_notes, parser.divisions)
            star_power_guitar = generator.generate_star_power(guitar_tracks['Expert'])
            
            # Statistiken
            stats['instruments']['guitar'] = {
                'total_notes': len(chord_notes),
                'tracks': {diff: len(notes) for diff, notes in guitar_tracks.items()}
            }
            stats['mappings']['guitar'] = generator.get_guitar_mapping_info(chord_notes, parser.divisions)
            
            print(f"   ✓ Expert: {len(guitar_tracks['Expert'])} Noten")
        else:
            print("   ⚠️ Keine Gitarren-Noten gefunden")
    
    # Bass
    if 'bass' in instruments:
        print("\n🎸 Konvertiere Bass...")
        chord_notes = parser.extract_notes_from_part('Bass')
        
        if chord_notes:
            print(f"   Gefunden: {len(chord_notes)} Noten")
            bass_tracks = generator.generate_all_difficulties(chord_notes, parser.divisions)
            star_power_bass = generator.generate_star_power(bass_tracks['Expert'])
            
            # Statistiken
            stats['instruments']['bass'] = {
                'total_notes': len(chord_notes),
                'tracks': {diff: len(notes) for diff, notes in bass_tracks.items()}
            }
            stats['mappings']['bass'] = generator.get_guitar_mapping_info(chord_notes, parser.divisions)
            
            print(f"   ✓ Expert: {len(bass_tracks['Expert'])} Noten")
        else:
            print("   ⚠️ Keine Bass-Noten gefunden")
    
    # Drums
    if 'drums' in instruments:
        print("\n🥁 Konvertiere Drums...")
        chord_notes = parser.extract_notes_from_part('Drums')
        
        if chord_notes:
            print(f"   Gefunden: {len(chord_notes)} Drum-Hits")
            
            # Analysiere Instrument-Namen
            drum_info = generator.analyze_drum_instruments(chord_notes)
            if drum_info['ignored_instruments']:
                print(f"   📋 Verwendet: {len(drum_info['used_instruments'])} Instrumente (GOOD)")
                print(f"   ⚠️  Ignoriert: {len(drum_info['ignored_instruments'])} Instrumente")
                print(f"   📊 Ignorierte Hits: {drum_info['ignored_hit_count']} von {len(chord_notes)}")
            
            drum_tracks = generator.generate_drum_all_difficulties(
                chord_notes, 
                parser.divisions,
                pro_drums=True
            )
            star_power_drums = generator.generate_star_power(drum_tracks['Expert'])
            pro_drums = True
            
            # Statistiken
            stats['instruments']['drums'] = {
                'total_notes': len(chord_notes),
                'tracks': {diff: len(notes) for diff, notes in drum_tracks.items()},
                'used_instruments': drum_info['used_instruments'],
                'ignored_instruments': drum_info['ignored_instruments']
            }
            stats['mappings']['drums'] = generator.get_drum_mapping_info(chord_notes)
            
            print(f"   ✓ Expert: {len(drum_tracks['Expert'])} Noten (inkl. Cymbal-Flags)")
        else:
            print("   ⚠️ Keine Drum-Noten gefunden")
    
    # Vocals
    if 'vocals' in instruments:
        print("\n🎤 Konvertiere Vocals...")
        lyrics = parser.extract_lyrics()
        
        if lyrics:
            print(f"   Gefunden: {len(lyrics)} Vocal-Noten")
            vocals_events = generator.generate_vocal_events(lyrics, parser.divisions)
            
            # Statistiken
            stats['instruments']['vocals'] = {
                'total_notes': len(lyrics),
                'phrases': len(vocals_events) // 2  # Rough estimate
            }
            
            print(f"   ✓ {len(vocals_events)} Events generiert")
        else:
            print("   ⚠️ Keine Vocals gefunden")
    
    # Schreibe Chart
    print("\n💾 Schreibe .chart Datei...")
    
    # Bestimme Star Power (nutze Guitar falls vorhanden, sonst Bass, sonst Drums)
    star_power = star_power_guitar or star_power_bass or star_power_drums or []
    
    ChartWriter.write_chart(
        str(output_chart_path),
        metadata,
        tempo,
        192,  # Resolution
        guitar_tracks=guitar_tracks,
        bass_tracks=bass_tracks,
        drum_tracks=drum_tracks,
        vocals_events=vocals_events,
        star_power=star_power,
        pro_drums=pro_drums
    )
    
    print(f"✓ Chart gespeichert: {output_chart_path}")
    
    # Erstelle Visualisierung
    if create_visualization:
        print("\n🎨 Erstelle Mapping-Visualisierung...")
        create_mapping_visualization(
            stats,
            str(visualization_path)
        )
        print(f"✓ Visualisierung gespeichert: {visualization_path}")
        print(f"   → Öffne in Chrome: file://{visualization_path.absolute()}")
    
    print("\n" + "=" * 80)
    print("✅ FERTIG!")
    print("=" * 80)
    
    return stats


if __name__ == '__main__':
    # Test-Aufruf
    if len(sys.argv) > 1:
        generate_chart(sys.argv[1])
    else:
        print("Usage: python chart_generator.py <musicxml_file>")
