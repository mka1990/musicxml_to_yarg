"""MusicXML Parser - alle Klassen aus legacy_converter"""
import sys
from pathlib import Path

# Füge Parent-Directory zum Path hinzu
sys.path.insert(0, str(Path(__file__).parent.parent))

# Importiere alle Klassen aus legacy_converter
from legacy_converter import (
    MusicXMLParser,
    ChordNote,
    CHART_RESOLUTION,
    DIFFICULTIES
)

__all__ = ['MusicXMLParser', 'ChordNote', 'CHART_RESOLUTION', 'DIFFICULTIES']
