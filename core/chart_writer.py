"""Chart Writer - ChartWriter Klasse aus legacy_converter"""
import sys
from pathlib import Path

# Füge Parent-Directory zum Path hinzu
sys.path.insert(0, str(Path(__file__).parent.parent))

# Importiere ChartWriter
from legacy_converter import ChartWriter, DIFFICULTIES

__all__ = ['ChartWriter', 'DIFFICULTIES']
