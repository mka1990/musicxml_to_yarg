#!/usr/bin/env python3
"""
MusicXML zu YARG/Clone Hero .chart Konverter

Konvertiert MusicXML-Dateien (aus klang.io) in .chart-Dateien für YARG/Clone Hero.
Generiert automatisch 4 Schwierigkeitsgrade für Gitarre und Bass.
"""

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional
from enum import Enum
import sys
from pathlib import Path


# Konstanten für Chart-Format
CHART_RESOLUTION = 192  # Standard-Resolution (Ticks pro Beat)
DIFFICULTIES = ['Easy', 'Medium', 'Hard', 'Expert']

# Lane-Mapping für Guitar/Bass (5-Button)
# 0=Green, 1=Red, 2=Yellow, 3=Blue, 4=Orange
GUITAR_LANES = {
    'Green': 0,
    'Red': 1,
    'Yellow': 2,
    'Blue': 3,
    'Orange': 4
}


class GuitarLane(Enum):
    """5-Button Guitar/Bass Lanes"""
    GREEN = 0
    RED = 1
    YELLOW = 2
    BLUE = 3
    ORANGE = 4


# =====================================================================
# DRUM INSTRUMENT MAPPING (nur GOOD quality)
# Basiert auf <instrument-name> aus MusicXML, NICHT auf MIDI-Noten!
# =====================================================================

class EDrumPad(Enum):
    """Verfügbare Pads auf dem eDrum"""
    KICK_PEDAL = 0  # Lane 0
    SNARE = 1       # Lane 1
    TOM_1 = 2       # Lane 2 (Yellow)
    TOM_2 = 3       # Lane 3 (Blue)
    TOM_3 = 4       # Lane 4 (Green)


# Instrument-Name zu eDrum-Pad Mapping - NUR GOOD QUALITY MAPPINGS
# Key: instrument-name (lowercase), Value: (EDrumPad, is_cymbal)
INSTRUMENT_NAME_TO_EDRUM_GOOD = {
    # Kick Pedal (Lane 0)
    'acoustic bass drum': (EDrumPad.KICK_PEDAL, False),
    'kick drum': (EDrumPad.KICK_PEDAL, False),
    'bass drum': (EDrumPad.KICK_PEDAL, False),
    
    # Snare (Lane 1 - Red)
    'snare x-stick': (EDrumPad.SNARE, False),
    'snare drum': (EDrumPad.SNARE, False),
    'snare': (EDrumPad.SNARE, False),
    'side stick': (EDrumPad.SNARE, False),
    
    # Tom 1 (Lane 2 - Yellow)
    'high tom': (EDrumPad.TOM_1, False),
    
    # Tom 2 (Lane 3 - Blue) 
    'mid tom': (EDrumPad.TOM_2, False),
    'middle tom': (EDrumPad.TOM_2, False),
    
    # Tom 3 (Lane 4 - Green)
    'floor tom': (EDrumPad.TOM_3, False),
    'low tom': (EDrumPad.TOM_3, False),
    
    # Hi-Hat (Lane 2 - Yellow) mit Cymbal-Flag
    'closed hi-hat': (EDrumPad.TOM_1, True),
    'open hi-hat': (EDrumPad.TOM_1, True),
    'hi-hat': (EDrumPad.TOM_1, True),
    'hihat': (EDrumPad.TOM_1, True),
    'pedal hi-hat': (EDrumPad.TOM_1, True),
    
    # Crash (Lane 3 - Blue) mit Cymbal-Flag
    'crash': (EDrumPad.TOM_2, True),
    'crash cymbal 1': (EDrumPad.TOM_2, True),
    'crash 2': (EDrumPad.TOM_2, True),
    'crash cymbal 2': (EDrumPad.TOM_2, True),
    'splash': (EDrumPad.TOM_2, True),
    'splash cymbal': (EDrumPad.TOM_2, True),
    'chinese cymbal': (EDrumPad.TOM_2, True),
    
    # Ride (Lane 4 - Green) mit Cymbal-Flag
    'ride': (EDrumPad.TOM_3, True),
    'ride cymbal 1': (EDrumPad.TOM_3, True),
    'ride bell': (EDrumPad.TOM_3, True),
    'ride (edge)': (EDrumPad.TOM_3, True),
    'ride cymbal 2': (EDrumPad.TOM_3, True),
}

# Cymbal-Flag Mapping
CYMBAL_LANE_FLAGS = {
    EDrumPad.TOM_1: 66,  # Yellow Cymbal
    EDrumPad.TOM_2: 67,  # Blue Cymbal
    EDrumPad.TOM_3: 68   # Green Cymbal
}


@dataclass
class Note:
    """Repräsentiert eine einzelne Note im Chart"""
    tick: int           # Position in Ticks
    lane: int          # Lane 0-4 (oder 5=HOPO, 6=Tap, 7=Open)
    sustain: int = 0   # Sustain-Länge in Ticks


@dataclass
class ChordNote:
    """Eine Note mit ihrer Tonhöhe (für Chord-Erkennung)"""
    tick: int
    pitch: int  # MIDI-Pitch (oder MIDI-Drum-Note für unpitched)
    duration: int
    is_cymbal: bool = False  # Für Pro Drums
    lyric: str = None  # Für Vocals
    instrument_name: str = None  # Für Drums (aus <instrument-name>)
    

class MusicXMLParser:
    """Parser für MusicXML-Dateien"""
    
    def __init__(self, musicxml_path: str):
        self.tree = ET.parse(musicxml_path)
        self.root = self.tree.getroot()
        self.tempo = 120  # Default BPM
        self.divisions = 1  # Divisions pro Quarter Note
        
    def extract_metadata(self) -> Dict[str, str]:
        """Extrahiert Metadaten aus der MusicXML-Datei"""
        metadata = {
            'name': '',
            'artist': '',
            'album': '',
            'year': '',
            'genre': 'rock'
        }
        
        # Titel extrahieren
        movement_title = self.root.find('.//movement-title')
        if movement_title is not None:
            metadata['name'] = movement_title.text
            
        # Komponist/Artist extrahieren
        creator = self.root.find('.//creator[@type="composer"]')
        if creator is not None:
            metadata['artist'] = creator.text
            
        return metadata
    
    def extract_tempo(self) -> int:
        """Extrahiert das Tempo (BPM) aus der Datei"""
        # Suche nach Metronom-Angabe
        metronome = self.root.find('.//metronome/per-minute')
        if metronome is not None:
            try:
                return int(float(metronome.text))
            except ValueError:
                pass
        return 120  # Default
    
    def extract_notes_from_part(self, part_name: str) -> List[ChordNote]:
        """
        Extrahiert alle Noten aus einem bestimmten Part (z.B. "Guitar")
        """
        notes = []
        current_tick = 0
        
        # Finde den Part mit dem gesuchten Namen
        part_list = self.root.find('.//part-list')
        target_part_id = None
        
        if part_list is not None:
            for score_part in part_list.findall('score-part'):
                part_name_elem = score_part.find('part-name')
                if part_name_elem is not None and part_name in part_name_elem.text:
                    target_part_id = score_part.get('id')
                    break
        
        if target_part_id is None:
            print(f"Warnung: Part '{part_name}' nicht gefunden")
            return notes
        
        # Finde den entsprechenden Part
        part = self.root.find(f'.//part[@id="{target_part_id}"]')
        if part is None:
            return notes
        
        # Iteriere durch alle Measures
        for measure in part.findall('measure'):
            # Aktualisiere divisions wenn vorhanden
            divisions_elem = measure.find('.//divisions')
            if divisions_elem is not None:
                self.divisions = int(divisions_elem.text)
            
            # Verarbeite Noten in diesem Measure
            for note in measure.findall('note'):
                # Überspringe Pausen
                if note.find('rest') is not None:
                    duration = int(note.find('duration').text)
                    current_tick += duration
                    continue
                
                # Überspringe Chord-Folgenoten (werden separat behandelt)
                if note.find('chord') is not None:
                    # Chord-Note: nicht den Tick erhöhen
                    pass
                else:
                    # Normale Note oder erste Chord-Note
                    pass
                
                # Extrahiere Tonhöhe (pitched notes)
                pitch_elem = note.find('pitch')
                if pitch_elem is not None:
                    step = pitch_elem.find('step').text
                    octave = int(pitch_elem.find('octave').text)
                    alter_elem = pitch_elem.find('alter')
                    alter = int(alter_elem.text) if alter_elem is not None else 0
                    
                    # Konvertiere zu MIDI-Pitch
                    note_values = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
                    midi_pitch = (octave + 1) * 12 + note_values[step] + alter
                    
                    duration = int(note.find('duration').text)
                    
                    notes.append(ChordNote(
                        tick=current_tick,
                        pitch=midi_pitch,
                        duration=duration
                    ))
                
                # Extrahiere unpitched notes (Drums)
                unpitched_elem = note.find('unpitched')
                if unpitched_elem is not None:
                    # Hole MIDI-Note UND instrument-name aus instrument
                    instrument_id = note.find('instrument')
                    if instrument_id is not None:
                        inst_id = instrument_id.get('id')
                        
                        # Finde instrument-name aus score-instrument
                        score_instrument = self.root.find(f'.//score-instrument[@id="{inst_id}"]')
                        instrument_name = None
                        if score_instrument is not None:
                            name_elem = score_instrument.find('instrument-name')
                            if name_elem is not None:
                                instrument_name = name_elem.text
                        
                        # Finde MIDI-Note für dieses Instrument
                        midi_instrument = self.root.find(f'.//midi-instrument[@id="{inst_id}"]')
                        if midi_instrument is not None:
                            midi_unpitched = midi_instrument.find('midi-unpitched')
                            if midi_unpitched is not None:
                                midi_note = int(midi_unpitched.text)
                                duration = int(note.find('duration').text)
                                
                                # Cymbal-Erkennung erfolgt später über instrument-name
                                is_cymbal = False
                                
                                notes.append(ChordNote(
                                    tick=current_tick,
                                    pitch=midi_note,
                                    duration=duration,
                                    is_cymbal=is_cymbal,
                                    instrument_name=instrument_name
                                ))
                
                # Erhöhe Tick nur wenn es keine Chord-Note ist
                if note.find('chord') is None:
                    duration = int(note.find('duration').text)
                    current_tick += duration
        
        return notes
    
    def extract_lyrics(self) -> List[ChordNote]:
        """
        Extrahiert Lyrics/Vocals aus dem Vocals-Part
        """
        lyrics = []
        current_tick = 0
        
        # Finde Vocals Part
        part_list = self.root.find('.//part-list')
        vocals_part_id = None
        
        if part_list is not None:
            for score_part in part_list.findall('score-part'):
                part_name_elem = score_part.find('part-name')
                if part_name_elem is not None and 'vocal' in part_name_elem.text.lower():
                    vocals_part_id = score_part.get('id')
                    break
        
        if vocals_part_id is None:
            return lyrics
        
        # Finde den Vocals Part
        part = self.root.find(f'.//part[@id="{vocals_part_id}"]')
        if part is None:
            return lyrics
        
        # Iteriere durch Measures
        for measure in part.findall('measure'):
            # Aktualisiere divisions
            divisions_elem = measure.find('.//divisions')
            if divisions_elem is not None:
                self.divisions = int(divisions_elem.text)
            
            # Verarbeite Noten
            for note in measure.findall('note'):
                # Überspringe Pausen
                if note.find('rest') is not None:
                    duration = int(note.find('duration').text)
                    current_tick += duration
                    continue
                
                # Überspringe Chord-Noten
                if note.find('chord') is not None:
                    continue
                
                # Extrahiere Pitch
                pitch_elem = note.find('pitch')
                midi_pitch = 60  # Default C4
                
                if pitch_elem is not None:
                    step = pitch_elem.find('step').text
                    octave = int(pitch_elem.find('octave').text)
                    alter_elem = pitch_elem.find('alter')
                    alter = int(alter_elem.text) if alter_elem is not None else 0
                    
                    note_values = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
                    midi_pitch = (octave + 1) * 12 + note_values[step] + alter
                
                duration = int(note.find('duration').text)
                
                # Extrahiere Lyric
                lyric_elem = note.find('.//lyric/text')
                lyric_text = lyric_elem.text if lyric_elem is not None else ""
                
                lyrics.append(ChordNote(
                    tick=current_tick,
                    pitch=midi_pitch,
                    duration=duration,
                    lyric=lyric_text
                ))
                
                current_tick += duration
        
        return lyrics


class ChartGenerator:
    """Generiert .chart Dateien aus geparsten Noten"""
    
    def __init__(self, tempo: int = 120, resolution: int = CHART_RESOLUTION):
        self.tempo = tempo
        self.resolution = resolution
        
    def convert_to_chart_ticks(self, musicxml_ticks: int, divisions: int) -> int:
        """
        Konvertiert MusicXML-Ticks zu Chart-Ticks
        MusicXML divisions = Unterteilungen pro Quarter Note
        Chart resolution = Ticks pro Quarter Note
        """
        return int((musicxml_ticks / divisions) * self.resolution)
    
    def pitch_to_lane(self, pitch: int, difficulty: str = 'Expert') -> int:
        """
        Mappt MIDI-Pitch zu Guitar-Lane (0-4)
        Vereinfachte Logik - kann erweitert werden
        """
        # Basis: Verwende Pitch modulo 5 für Lane-Verteilung
        # Expert: Volle Range
        # Hard: Weniger Noten
        # Medium: Noch weniger
        # Easy: Nur einfache Patterns
        
        if difficulty == 'Expert':
            # Pitch-basiertes Mapping auf 5 Lanes
            relative_pitch = pitch % 12
            if relative_pitch in [0, 1]:  # C, C#
                return 0  # Green
            elif relative_pitch in [2, 3]:  # D, D#
                return 1  # Red
            elif relative_pitch in [4, 5]:  # E, F
                return 2  # Yellow
            elif relative_pitch in [6, 7, 8]:  # F#, G, G#
                return 3  # Blue
            else:  # A, A#, B
                return 4  # Orange
        else:
            # Für niedrigere Schwierigkeiten: vereinfachtes Mapping
            return pitch % 3  # Nur Green, Red, Yellow
    
    def detect_chords(self, notes: List[ChordNote], tolerance: int = 10) -> List[List[ChordNote]]:
        """
        Gruppiert gleichzeitige Noten zu Chords
        tolerance: Tick-Toleranz für gleichzeitige Noten
        """
        if not notes:
            return []
        
        sorted_notes = sorted(notes, key=lambda n: n.tick)
        chords = []
        current_chord = [sorted_notes[0]]
        
        for note in sorted_notes[1:]:
            if abs(note.tick - current_chord[0].tick) <= tolerance:
                current_chord.append(note)
            else:
                chords.append(current_chord)
                current_chord = [note]
        
        if current_chord:
            chords.append(current_chord)
        
        return chords
    
    def simplify_for_difficulty(self, notes: List[Note], difficulty: str) -> List[Note]:
        """
        Vereinfacht Noten für niedrigere Schwierigkeitsgrade
        """
        if difficulty == 'Expert':
            return notes
        
        # Reduziere Noten-Dichte basierend auf Schwierigkeit
        keep_ratio = {
            'Hard': 0.8,    # 80% der Noten behalten
            'Medium': 0.5,  # 50% der Noten behalten
            'Easy': 0.3     # 30% der Noten behalten
        }
        
        ratio = keep_ratio.get(difficulty, 1.0)
        simplified = []
        
        for i, note in enumerate(notes):
            # Behalte jede n-te Note basierend auf ratio
            if i % max(1, int(1 / ratio)) == 0:
                # Vereinfache auch die Lane-Auswahl
                if difficulty == 'Medium' and note.lane > 2:
                    note.lane = note.lane % 3  # Nur Green, Red, Yellow
                elif difficulty == 'Easy':
                    note.lane = min(note.lane, 1)  # Nur Green und Red
                simplified.append(note)
        
        return simplified
    
    def generate_chart_notes(self, chord_notes: List[ChordNote], 
                           divisions: int, difficulty: str) -> List[Note]:
        """
        Konvertiert ChordNotes zu Chart Notes für einen Schwierigkeitsgrad
        """
        chords = self.detect_chords(chord_notes)
        chart_notes = []
        
        for chord in chords:
            tick = self.convert_to_chart_ticks(chord[0].tick, divisions)
            
            # Für jeden Pitch im Chord eine Lane zuweisen
            for note in chord:
                lane = self.pitch_to_lane(note.pitch, difficulty)
                sustain = self.convert_to_chart_ticks(note.duration, divisions)
                
                # Sustain nur wenn länger als ein 16tel
                sustain = sustain if sustain > self.resolution // 4 else 0
                
                chart_notes.append(Note(tick=tick, lane=lane, sustain=sustain))
        
        # Vereinfache für Schwierigkeit
        chart_notes = self.simplify_for_difficulty(chart_notes, difficulty)
        
        # Entferne Duplikate (mehrere Noten auf gleicher Lane zur gleichen Zeit)
        unique_notes = {}
        for note in chart_notes:
            key = (note.tick, note.lane)
            if key not in unique_notes or unique_notes[key].sustain < note.sustain:
                unique_notes[key] = note
        
        return sorted(unique_notes.values(), key=lambda n: n.tick)
    
    def generate_drum_notes(self, chord_notes: List[ChordNote], 
                          divisions: int, difficulty: str, 
                          pro_drums: bool = True) -> List[Note]:
        """
        Konvertiert ChordNotes zu Drum Chart Notes
        Verwendet nur GOOD quality Mappings aus INSTRUMENT_NAME_TO_EDRUM_GOOD
        Basiert auf <instrument-name>, NICHT auf MIDI-Noten!
        
        Args:
            chord_notes: Liste von Drum-Noten (mit instrument_name)
            divisions: MusicXML divisions
            difficulty: Schwierigkeitsgrad
            pro_drums: Wenn True, füge Cymbal-Markierungen hinzu
        """
        chart_notes = []
        
        for note in chord_notes:
            # Verwende instrument-name für Mapping (case-insensitive)
            if not note.instrument_name:
                continue
            
            instrument_name_lower = note.instrument_name.lower()
            
            # Prüfe ob instrument-name im GOOD Mapping vorhanden ist
            if instrument_name_lower not in INSTRUMENT_NAME_TO_EDRUM_GOOD:
                continue  # Überspringe Instrumente mit questionable/should_not_map
            
            tick = self.convert_to_chart_ticks(note.tick, divisions)
            
            # Mappe instrument-name zu eDrum-Pad und Cymbal-Flag
            edrum_pad, is_cymbal = INSTRUMENT_NAME_TO_EDRUM_GOOD[instrument_name_lower]
            lane = edrum_pad.value  # Enum value ist die Lane-Nummer
            
            # Keine Sustains für Drums
            sustain = 0
            
            chart_notes.append(Note(tick=tick, lane=lane, sustain=sustain))
            
            # Pro Drums: Füge Cymbal-Markierung hinzu
            if pro_drums and is_cymbal:
                # Bestimme Cymbal-Flag basierend auf eDrum-Pad
                if edrum_pad in CYMBAL_LANE_FLAGS:
                    cymbal_lane = CYMBAL_LANE_FLAGS[edrum_pad]
                    chart_notes.append(Note(tick=tick, lane=cymbal_lane, sustain=0))
        
        # Vereinfache für Schwierigkeit
        chart_notes = self.simplify_drums_for_difficulty(chart_notes, difficulty)
        
        # Sortiere und entferne exakte Duplikate
        unique_notes = {}
        for note in chart_notes:
            key = (note.tick, note.lane)
            if key not in unique_notes:
                unique_notes[key] = note
        
        return sorted(unique_notes.values(), key=lambda n: n.tick)
    
    def simplify_drums_for_difficulty(self, notes: List[Note], difficulty: str) -> List[Note]:
        """
        Vereinfacht Drum-Noten für niedrigere Schwierigkeitsgrade
        """
        if difficulty == 'Expert':
            return notes
        
        # Entferne Cymbal-Flags für niedrigere Schwierigkeiten
        if difficulty in ['Easy', 'Medium']:
            notes = [n for n in notes if n.lane < 66]
        
        # Reduziere Komplexität
        keep_ratio = {
            'Hard': 0.85,
            'Medium': 0.6,
            'Easy': 0.4
        }
        
        ratio = keep_ratio.get(difficulty, 1.0)
        
        # Behalte immer Kick und Snare, reduziere Toms/Hi-Hat
        simplified = []
        for i, note in enumerate(notes):
            # Kick (0) und Snare (1) immer behalten
            if note.lane in [0, 1]:
                simplified.append(note)
            # Andere Noten nach Ratio filtern
            elif i % max(1, int(1 / ratio)) == 0:
                simplified.append(note)
        
        return simplified
    
    def generate_star_power(self, notes: List[Note]) -> List[Tuple[int, int]]:
        """
        Generiert Star Power Phrases (vereinfacht: jede 8 Takte)
        Returns: List of (tick, duration) tuples
        """
        if not notes:
            return []
        
        star_power = []
        measures_per_phrase = 8
        ticks_per_measure = self.resolution * 4  # 4/4 Takt
        phrase_duration = ticks_per_measure * 2  # 2 Takte Länge
        
        # Platziere Star Power alle 8 Takte
        for i in range(0, int(notes[-1].tick / ticks_per_measure), measures_per_phrase):
            sp_tick = i * ticks_per_measure
            star_power.append((sp_tick, phrase_duration))
        
        return star_power


class ChartWriter:
    """Schreibt .chart Dateien"""
    
    @staticmethod
    def write_chart(output_path: str, metadata: Dict[str, str], 
                   tempo: int, resolution: int,
                   guitar_tracks: Dict[str, List[Note]] = None,
                   bass_tracks: Dict[str, List[Note]] = None,
                   drum_tracks: Dict[str, List[Note]] = None,
                   vocals_events: List[Tuple[int, int, str]] = None,  # (tick, pitch, lyric)
                   star_power: List[Tuple[int, int]] = None,
                   pro_drums: bool = False):
        """
        Schreibt die komplette .chart Datei
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            # Song Section
            f.write('[Song]\n')
            f.write('{\n')
            f.write(f'  Name = "{metadata.get("name", "Unknown")}"\n')
            f.write(f'  Artist = "{metadata.get("artist", "Unknown")}"\n')
            f.write(f'  Album = "{metadata.get("album", "")}"\n')
            f.write(f'  Year = "{metadata.get("year", "")}"\n')
            f.write(f'  Genre = "{metadata.get("genre", "rock")}"\n')
            f.write('  Charter = "Auto-Generated by musicxml_to_chart"\n')
            f.write(f'  Offset = 0\n')
            f.write(f'  Resolution = {resolution}\n')
            f.write('  Player2 = bass\n')
            f.write('  Difficulty = 0\n')
            f.write('  PreviewStart = 0\n')
            f.write('  PreviewEnd = 0\n')
            f.write('  MusicStream = "song.ogg"\n')
            if pro_drums:
                f.write('  pro_drums = True\n')
            f.write('}\n')
            
            # SyncTrack (Tempo und Time Signature)
            f.write('[SyncTrack]\n')
            f.write('{\n')
            f.write('  0 = TS 4\n')  # 4/4 Time Signature
            f.write(f'  0 = B {tempo * 1000}\n')  # BPM in Mikrosekunden
            f.write('}\n')
            
            # Events (Sections und Lyrics)
            f.write('[Events]\n')
            f.write('{\n')
            f.write('  0 = E "section Intro"\n')
            
            # Füge Lyrics hinzu wenn vorhanden
            if vocals_events:
                # Gruppiere Lyrics in Phrases
                phrase_start = None
                for i, (tick, pitch, lyric) in enumerate(vocals_events):
                    if phrase_start is None:
                        f.write(f'  {tick} = E "phrase_start"\n')
                        phrase_start = tick
                    
                    # Schreibe Lyric
                    if lyric:
                        # Escape Anführungszeichen im Lyric
                        lyric_escaped = lyric.replace('"', '\\"')
                        f.write(f'  {tick} = E "lyric {lyric_escaped}"\n')
                    
                    # Phrase Ende nach Lücke oder am Ende
                    if i < len(vocals_events) - 1:
                        next_tick = vocals_events[i + 1][0]
                        # Wenn Lücke > 2 Takte, beende Phrase
                        if next_tick - tick > resolution * 8:
                            f.write(f'  {tick + resolution} = E "phrase_end"\n')
                            phrase_start = None
                    else:
                        # Letzte Phrase
                        f.write(f'  {tick + resolution} = E "phrase_end"\n')
            
            f.write('}\n')
            
            # Guitar Tracks für jeden Schwierigkeitsgrad
            if guitar_tracks:
                for difficulty in DIFFICULTIES:
                    track_name = f'{difficulty}Single'
                    if difficulty in guitar_tracks:
                        ChartWriter._write_track(f, track_name, 
                                               guitar_tracks[difficulty], 
                                               star_power)
            
            # Bass Tracks (optional)
            if bass_tracks:
                for difficulty in DIFFICULTIES:
                    track_name = f'{difficulty}DoubleBass'
                    if difficulty in bass_tracks:
                        ChartWriter._write_track(f, track_name, 
                                               bass_tracks[difficulty], 
                                               star_power)
            
            # Drum Tracks (optional)
            if drum_tracks:
                for difficulty in DIFFICULTIES:
                    track_name = f'{difficulty}Drums'
                    if difficulty in drum_tracks:
                        ChartWriter._write_track(f, track_name, 
                                               drum_tracks[difficulty], 
                                               star_power)
    
    @staticmethod
    def _write_track(f, track_name: str, notes: List[Note], 
                    star_power: List[Tuple[int, int]] = None):
        """Schreibt einen einzelnen Instrument-Track"""
        f.write(f'[{track_name}]\n')
        f.write('{\n')
        
        # Sortiere Noten nach Tick
        sorted_notes = sorted(notes, key=lambda n: n.tick)
        
        # Schreibe Star Power Phrases
        if star_power:
            for sp_tick, sp_duration in star_power:
                f.write(f'  {sp_tick} = S 2 {sp_duration}\n')
        
        # Schreibe Noten
        for note in sorted_notes:
            f.write(f'  {note.tick} = N {note.lane} {note.sustain}\n')
        
        f.write('}\n')


def convert_musicxml_to_chart(musicxml_path: str, output_path: str = None, 
                             instrument: str = 'Guitar'):
    """
    Hauptfunktion zur Konvertierung
    
    Args:
        musicxml_path: Pfad zur MusicXML-Datei
        output_path: Ausgabepfad für .chart (optional)
        instrument: Instrument zum Extrahieren ('Guitar', 'Bass', 'Drums', 'Vocals')
    """
    print(f"Parsing MusicXML: {musicxml_path}")
    
    # Parse MusicXML
    parser = MusicXMLParser(musicxml_path)
    metadata = parser.extract_metadata()
    tempo = parser.extract_tempo()
    
    print(f"Song: {metadata['name']} by {metadata['artist']}")
    print(f"Tempo: {tempo} BPM")
    
    # Generiere Chart basierend auf Instrument
    generator = ChartGenerator(tempo=tempo)
    
    guitar_tracks = None
    bass_tracks = None
    drum_tracks = None
    vocals_events = None
    pro_drums = False
    
    if instrument.lower() == 'drums':
        # Extrahiere Drum-Noten
        chord_notes = parser.extract_notes_from_part('Drums')
        print(f"Gefunden: {len(chord_notes)} Drum-Hits")
        
        if not chord_notes:
            print(f"FEHLER: Keine Drum-Noten gefunden!")
            return
        
        # Analysiere welche instrument-names verwendet werden
        instrument_names_found = set(
            note.instrument_name.lower() 
            for note in chord_notes 
            if note.instrument_name
        )
        instrument_names_good = set(INSTRUMENT_NAME_TO_EDRUM_GOOD.keys())
        instrument_names_ignored = instrument_names_found - instrument_names_good
        
        if instrument_names_ignored:
            print(f"\n📋 Instrument-Filterung (nur GOOD quality):")
            print(f"   ✅ Verwendet: {len(instrument_names_good & instrument_names_found)} Instrumente")
            print(f"   ⚠️  Ignoriert: {len(instrument_names_ignored)} Instrumente (questionable/should_not_map)")
            
            # Zähle ignorierte Hits
            ignored_hit_count = sum(
                1 for note in chord_notes 
                if note.instrument_name and note.instrument_name.lower() in instrument_names_ignored
            )
            print(f"   📊 Ignorierte Hits: {ignored_hit_count} von {len(chord_notes)} ({ignored_hit_count/len(chord_notes)*100:.1f}%)")
            
            # Zeige welche Instrumente ignoriert werden
            print(f"   🔍 Ignorierte Instrumente:")
            for name in sorted(instrument_names_ignored):
                print(f"      - {name.title()}")
        
        # Generiere Drum-Tracks
        drum_tracks = {}
        pro_drums = True  # Aktiviere Pro Drums mit Cymbal-Markierungen
        
        for difficulty in DIFFICULTIES:
            print(f"Generiere Drums {difficulty}...")
            notes = generator.generate_drum_notes(
                chord_notes,
                parser.divisions,
                difficulty,
                pro_drums=pro_drums
            )
            drum_tracks[difficulty] = notes
            print(f"  -> {len(notes)} Noten")
        
        # Generiere Star Power für Drums
        star_power = generator.generate_star_power(drum_tracks['Expert'])
        
    elif instrument.lower() == 'vocals':
        # Extrahiere Vocals
        lyrics = parser.extract_lyrics()
        print(f"Gefunden: {len(lyrics)} Vocal-Noten mit Lyrics")
        
        if not lyrics:
            print(f"FEHLER: Keine Vocals gefunden!")
            return
        
        # Konvertiere zu Events-Format
        vocals_events = []
        for lyric_note in lyrics:
            tick = generator.convert_to_chart_ticks(lyric_note.tick, parser.divisions)
            vocals_events.append((tick, lyric_note.pitch, lyric_note.lyric))
        
        print(f"Vocals Events generiert: {len(vocals_events)}")
        star_power = []
        
    elif instrument.lower() == 'bass':
        # Extrahiere Bass-Noten
        chord_notes = parser.extract_notes_from_part('Bass')
        print(f"Gefunden: {len(chord_notes)} Noten in Bass")
        
        if not chord_notes:
            print(f"FEHLER: Keine Bass-Noten gefunden!")
            return
        
        # Generiere Bass-Tracks
        bass_tracks = {}
        for difficulty in DIFFICULTIES:
            print(f"Generiere Bass {difficulty}...")
            notes = generator.generate_chart_notes(
                chord_notes,
                parser.divisions,
                difficulty
            )
            bass_tracks[difficulty] = notes
            print(f"  -> {len(notes)} Noten")
        
        # Generiere Star Power
        star_power = generator.generate_star_power(bass_tracks['Expert'])
        
    else:  # Guitar (default)
        # Extrahiere Gitarren-Noten
        chord_notes = parser.extract_notes_from_part(instrument)
        print(f"Gefunden: {len(chord_notes)} Noten in {instrument}")
        
        if not chord_notes:
            print(f"FEHLER: Keine Noten für {instrument} gefunden!")
            return
        
        # Generiere Guitar-Tracks
        guitar_tracks = {}
        for difficulty in DIFFICULTIES:
            print(f"Generiere {difficulty}...")
            notes = generator.generate_chart_notes(
                chord_notes,
                parser.divisions,
                difficulty
            )
            guitar_tracks[difficulty] = notes
            print(f"  -> {len(notes)} Noten")
        
        # Generiere Star Power
        star_power = generator.generate_star_power(guitar_tracks['Expert'])
    
    if star_power:
        print(f"Generiert: {len(star_power)} Star Power Phrases")
    
    # Bestimme Output-Pfad
    if output_path is None:
        output_path = Path(musicxml_path).with_suffix('.chart')
    
    # Schreibe Chart-Datei
    print(f"Schreibe Chart: {output_path}")
    ChartWriter.write_chart(
        str(output_path),
        metadata,
        tempo,
        CHART_RESOLUTION,
        guitar_tracks=guitar_tracks,
        bass_tracks=bass_tracks,
        drum_tracks=drum_tracks,
        vocals_events=vocals_events,
        star_power=star_power,
        pro_drums=pro_drums
    )
    
    print("✓ Konvertierung abgeschlossen!")


def main():
    """CLI Entry Point"""
    if len(sys.argv) < 2:
        print("Usage: python musicxml_to_chart.py <input.musicxml> [output.chart] [instrument]")
        print("\nExample:")
        print("  python musicxml_to_chart.py song.musicxml")
        print("  python musicxml_to_chart.py song.musicxml output.chart Bass")
        sys.exit(1)
    
    musicxml_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    instrument = sys.argv[3] if len(sys.argv) > 3 else 'Guitar'
    
    try:
        convert_musicxml_to_chart(musicxml_path, output_path, instrument)
    except Exception as e:
        print(f"FEHLER: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
