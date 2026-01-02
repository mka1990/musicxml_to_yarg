"""Chart Generator - alle Generator-Klassen aus legacy_converter"""
import sys
from pathlib import Path

# Füge Parent-Directory zum Path hinzu
sys.path.insert(0, str(Path(__file__).parent.parent))

# Importiere alle Generator-Klassen
from legacy_converter import (
    ChartGenerator,
    Note,
    EDrumPad,
    INSTRUMENT_NAME_TO_EDRUM_GOOD,
    CYMBAL_LANE_FLAGS,
    GuitarLane
)

# Erweitere ChartGenerator um Helper-Methoden für stats
class ChartGeneratorExtended(ChartGenerator):
    """Erweiterte Version mit zusätzlichen Analyse-Methoden"""
    
    def generate_all_difficulties(self, chord_notes, divisions):
        """Generiert alle 4 Schwierigkeitsgrade für Guitar/Bass"""
        from legacy_converter import DIFFICULTIES
        tracks = {}
        for difficulty in DIFFICULTIES:
            tracks[difficulty] = self.generate_chart_notes(chord_notes, divisions, difficulty)
        return tracks
    
    def generate_drum_all_difficulties(self, chord_notes, divisions, pro_drums=True):
        """Generiert alle 4 Schwierigkeitsgrade für Drums"""
        from legacy_converter import DIFFICULTIES
        tracks = {}
        for difficulty in DIFFICULTIES:
            tracks[difficulty] = self.generate_drum_notes(chord_notes, divisions, difficulty, pro_drums)
        return tracks
    
    def generate_vocal_events(self, lyrics, divisions):
        """Konvertiert Lyrics zu Events-Format"""
        events = []
        for lyric_note in lyrics:
            tick = self.convert_to_chart_ticks(lyric_note.tick, divisions)
            events.append((tick, lyric_note.pitch, lyric_note.lyric))
        return events
    
    def get_guitar_mapping_info(self, chord_notes, divisions):
        """Hole Mapping-Info für Visualisierung"""
        # Sammle welche Pitches auf welche Lanes gemappt werden
        mapping = {}
        for note in chord_notes[:100]:  # Sample
            pitch = note.pitch % 12
            lane = self.pitch_to_lane(pitch, 'Expert')
            if pitch not in mapping:
                mapping[pitch] = {'lane': lane, 'count': 0}
            mapping[pitch]['count'] += 1
        return mapping
    
    def get_drum_mapping_info(self, chord_notes):
        """Hole Drum-Mapping-Info für Visualisierung"""
        mapping = {}
        for note in chord_notes:
            if note.instrument_name:
                name_lower = note.instrument_name.lower()
                if name_lower in INSTRUMENT_NAME_TO_EDRUM_GOOD:
                    pad, is_cymbal = INSTRUMENT_NAME_TO_EDRUM_GOOD[name_lower]
                    if name_lower not in mapping:
                        mapping[name_lower] = {
                            'pad': pad.value,
                            'is_cymbal': is_cymbal,
                            'count': 0
                        }
                    mapping[name_lower]['count'] += 1
        return mapping
    
    def analyze_drum_instruments(self, chord_notes):
        """Analysiert welche Drum-Instrumente verwendet/ignoriert werden"""
        used = set()
        ignored = set()
        ignored_count = 0
        
        for note in chord_notes:
            if note.instrument_name:
                name_lower = note.instrument_name.lower()
                if name_lower in INSTRUMENT_NAME_TO_EDRUM_GOOD:
                    used.add(note.instrument_name)
                else:
                    ignored.add(note.instrument_name)
                    ignored_count += 1
        
        return {
            'used_instruments': sorted(used),
            'ignored_instruments': sorted(ignored),
            'ignored_hit_count': ignored_count
        }


# Ersetze die Standard-Klasse durch die erweiterte
ChartGenerator = ChartGeneratorExtended

__all__ = ['ChartGenerator', 'Note', 'EDrumPad', 'INSTRUMENT_NAME_TO_EDRUM_GOOD']
