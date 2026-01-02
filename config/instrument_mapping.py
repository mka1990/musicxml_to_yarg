"""
Instrument Mapping Configuration
Definiert das Mapping von MusicXML instrument-names zu YARG/Clone Hero Lanes
"""

from enum import Enum
from typing import Tuple


# =====================================================================
# GUITAR / BASS LANES
# =====================================================================

class GuitarLane(Enum):
    """5-Button Guitar/Bass Lanes"""
    GREEN = 0
    RED = 1
    YELLOW = 2
    BLUE = 3
    ORANGE = 4


# =====================================================================
# DRUM PADS
# =====================================================================

class DrumPad(Enum):
    """5-Lane Drum Pads für eDrum-Setup"""
    KICK_PEDAL = 0  # Lane 0
    SNARE = 1       # Lane 1 (Red)
    TOM_1 = 2       # Lane 2 (Yellow) - auch Hi-Hat
    TOM_2 = 3       # Lane 3 (Blue) - auch Crash
    TOM_3 = 4       # Lane 4 (Green) - auch Ride


# Cymbal-Flag Lanes für Pro Drums
CYMBAL_FLAGS = {
    DrumPad.TOM_1: 66,  # Yellow Cymbal (Hi-Hat)
    DrumPad.TOM_2: 67,  # Blue Cymbal (Crash)
    DrumPad.TOM_3: 68   # Green Cymbal (Ride)
}


# =====================================================================
# DRUM MAPPING (nur GOOD quality)
# Key: instrument-name (lowercase)
# Value: (DrumPad, is_cymbal, color_name, description)
# =====================================================================

DRUM_MAPPING = {
    # Kick Pedal
    'acoustic bass drum': (DrumPad.KICK_PEDAL, False, 'Kick', 'Bass Drum (Pedal)'),
    'kick drum': (DrumPad.KICK_PEDAL, False, 'Kick', 'Kick Drum'),
    'bass drum': (DrumPad.KICK_PEDAL, False, 'Kick', 'Bass Drum'),
    
    # Snare (Red)
    'snare x-stick': (DrumPad.SNARE, False, 'Red', 'Snare (X-Stick)'),
    'snare drum': (DrumPad.SNARE, False, 'Red', 'Snare Drum'),
    'snare': (DrumPad.SNARE, False, 'Red', 'Snare'),
    'side stick': (DrumPad.SNARE, False, 'Red', 'Side Stick'),
    
    # Tom 1 (Yellow)
    'high tom': (DrumPad.TOM_1, False, 'Yellow', 'High Tom'),
    
    # Tom 2 (Blue)
    'mid tom': (DrumPad.TOM_2, False, 'Blue', 'Mid Tom'),
    'middle tom': (DrumPad.TOM_2, False, 'Blue', 'Middle Tom'),
    
    # Tom 3 (Green)
    'floor tom': (DrumPad.TOM_3, False, 'Green', 'Floor Tom'),
    'low tom': (DrumPad.TOM_3, False, 'Green', 'Low Tom'),
    
    # Hi-Hat (Yellow + Cymbal)
    'closed hi-hat': (DrumPad.TOM_1, True, 'Yellow', 'Closed Hi-Hat 🥁'),
    'open hi-hat': (DrumPad.TOM_1, True, 'Yellow', 'Open Hi-Hat 🥁'),
    'hi-hat': (DrumPad.TOM_1, True, 'Yellow', 'Hi-Hat 🥁'),
    'hihat': (DrumPad.TOM_1, True, 'Yellow', 'Hi-Hat 🥁'),
    'pedal hi-hat': (DrumPad.TOM_1, True, 'Yellow', 'Pedal Hi-Hat 🥁'),
    
    # Crash (Blue + Cymbal)
    'crash': (DrumPad.TOM_2, True, 'Blue', 'Crash Cymbal 🥁'),
    'crash cymbal 1': (DrumPad.TOM_2, True, 'Blue', 'Crash Cymbal 1 🥁'),
    'crash 2': (DrumPad.TOM_2, True, 'Blue', 'Crash 2 🥁'),
    'crash cymbal 2': (DrumPad.TOM_2, True, 'Blue', 'Crash Cymbal 2 🥁'),
    'splash': (DrumPad.TOM_2, True, 'Blue', 'Splash 🥁'),
    'splash cymbal': (DrumPad.TOM_2, True, 'Blue', 'Splash Cymbal 🥁'),
    'chinese cymbal': (DrumPad.TOM_2, True, 'Blue', 'Chinese Cymbal 🥁'),
    
    # Ride (Green + Cymbal)
    'ride': (DrumPad.TOM_3, True, 'Green', 'Ride Cymbal 🥁'),
    'ride cymbal 1': (DrumPad.TOM_3, True, 'Green', 'Ride Cymbal 1 🥁'),
    'ride bell': (DrumPad.TOM_3, True, 'Green', 'Ride Bell 🥁'),
    'ride (edge)': (DrumPad.TOM_3, True, 'Green', 'Ride Edge 🥁'),
    'ride cymbal 2': (DrumPad.TOM_3, True, 'Green', 'Ride Cymbal 2 🥁'),
}


# =====================================================================
# GUITAR MAPPING (Pitch-basiert über Modulo 12)
# =====================================================================

# Mapping wird dynamisch in der ChartGenerator-Klasse berechnet
# Hier definieren wir nur die Farb-Namen für die Visualisierung

GUITAR_LANE_COLORS = {
    GuitarLane.GREEN: ('Green', '#22c55e'),
    GuitarLane.RED: ('Red', '#ef4444'),
    GuitarLane.YELLOW: ('Yellow', '#eab308'),
    GuitarLane.BLUE: ('Blue', '#3b82f6'),
    GuitarLane.ORANGE: ('Orange', '#f97316'),
}


# =====================================================================
# BASS MAPPING (Gleich wie Guitar)
# =====================================================================

BASS_LANE_COLORS = GUITAR_LANE_COLORS  # Bass nutzt gleiche Lanes


# =====================================================================
# DRUM FARBEN FÜR VISUALISIERUNG
# =====================================================================

DRUM_PAD_COLORS = {
    DrumPad.KICK_PEDAL: ('Kick', '#1e293b'),
    DrumPad.SNARE: ('Red', '#ef4444'),
    DrumPad.TOM_1: ('Yellow', '#eab308'),
    DrumPad.TOM_2: ('Blue', '#3b82f6'),
    DrumPad.TOM_3: ('Green', '#22c55e'),
}


# =====================================================================
# HELPER FUNCTIONS
# =====================================================================

def get_drum_mapping(instrument_name: str) -> Tuple[DrumPad, bool, str, str] | None:
    """
    Hole Drum-Mapping für einen instrument-name
    
    Returns:
        (DrumPad, is_cymbal, color_name, description) oder None
    """
    if not instrument_name:
        return None
    return DRUM_MAPPING.get(instrument_name.lower())


def get_drum_color(drum_pad: DrumPad) -> Tuple[str, str]:
    """
    Hole Farb-Namen und Hex-Code für ein Drum-Pad
    
    Returns:
        (color_name, hex_code)
    """
    return DRUM_PAD_COLORS[drum_pad]


def is_good_drum_instrument(instrument_name: str) -> bool:
    """Prüft ob ein Instrument im GOOD Mapping ist"""
    if not instrument_name:
        return False
    return instrument_name.lower() in DRUM_MAPPING


def get_all_good_drum_instruments() -> list:
    """Gibt alle gemappten Drum-Instrumente zurück"""
    return list(DRUM_MAPPING.keys())
