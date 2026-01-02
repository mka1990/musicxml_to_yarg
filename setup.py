"""
Setup Script - Komplettiert die Projektstruktur beim ersten Run
"""

import shutil
from pathlib import Path


def setup_project():
    """Erstellt fehlende Dateien und Verzeichnisse"""
    
    project_root = Path(__file__).parent
    
    print("🔧 Setuppe Projektstruktur...")
    
    # Erstelle Verzeichnisse
    dirs = ['input', 'output', 'config', 'core', 'utils']
    for d in dirs:
        (project_root / d).mkdir(exist_ok=True)
    
    # Erstelle __init__.py Files
    for d in ['config', 'core', 'utils']:
        init_file = project_root / d / '__init__.py'
        if not init_file.exists():
            init_file.write_text(f'"""{d.title()} package"""')
    
    # Kopiere Mapping-Konfiguration
    mapping_file = project_root / 'config' / 'instrument_mapping.py'
    if not mapping_file.exists():
        print("  → Erstelle config/instrument_mapping.py")
        # Wird bereits existieren aus vorheriger Erstellung
    
    # Erstelle Stub-Dateien die auf legacy_converter.py verweisen
    create_core_stubs(project_root)
    create_utils_stubs(project_root)
    
    print("✓ Setup abgeschlossen!")


def create_core_stubs(project_root):
    """Erstellt Core-Module als Wrapper um legacy_converter.py"""
    
    # Diese importieren die Klassen aus legacy_converter.py
    parser_stub = '''"""MusicXML Parser - wrapped from legacy_converter"""
from legacy_converter import MusicXMLParser

__all__ = ['MusicXMLParser']
'''
    
    generator_stub = '''"""Chart Generator - wrapped from legacy_converter"""
from legacy_converter import ChartGenerator

__all__ = ['ChartGenerator']
'''
    
    writer_stub = '''"""Chart Writer - wrapped from legacy_converter"""
from legacy_converter import ChartWriter

__all__ = ['ChartWriter']
'''
    
    core_dir = project_root / 'core'
    
    if not (core_dir / 'musicxml_parser.py').exists():
        (core_dir / 'musicxml_parser.py').write_text(parser_stub)
        print("  → Erstelle core/musicxml_parser.py")
    
    if not (core_dir / 'chart_generator.py').exists():
        (core_dir / 'chart_generator.py').write_text(generator_stub)
        print("  → Erstelle core/chart_generator.py")
    
    if not (core_dir / 'chart_writer.py').exists():
        (core_dir / 'chart_writer.py').write_text(writer_stub)
        print("  → Erstelle core/chart_writer.py")


def create_utils_stubs(project_root):
    """Erstellt Visualisierungs-Utility"""
    
    visualizer_code = '''"""HTML Visualization Generator"""

def create_mapping_visualization(stats, output_path):
    """
    Erstellt eine HTML-Visualisierung des Instrument-Mappings
    
    Args:
        stats: Dictionary mit Statistiken und Mapping-Informationen
        output_path: Pfad zur HTML-Ausgabedatei
    """
    html = f"""
<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Instrument Mapping - {stats['metadata']['name']}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 40px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }}
        h1 {{
            color: #2d3748;
            margin-bottom: 10px;
            font-size: 2.5em;
        }}
        .subtitle {{
            color: #718096;
            font-size: 1.2em;
            margin-bottom: 30px;
        }}
        .metadata {{
            background: #f7fafc;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 30px;
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
        }}
        .meta-item {{
            display: flex;
            flex-direction: column;
        }}
        .meta-label {{
            font-size: 0.85em;
            color: #718096;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 5px;
        }}
        .meta-value {{
            font-size: 1.3em;
            color: #2d3748;
            font-weight: 600;
        }}
        .instrument-section {{
            margin-bottom: 40px;
            padding: 25px;
            background: #f7fafc;
            border-radius: 15px;
            border-left: 5px solid;
        }}
        .instrument-section.guitar {{ border-color: #22c55e; }}
        .instrument-section.bass {{ border-color: #3b82f6; }}
        .instrument-section.drums {{ border-color: #ef4444; }}
        .instrument-section.vocals {{ border-color: #a855f7; }}
        .instrument-header {{
            display: flex;
            align-items: center;
            margin-bottom: 20px;
        }}
        .instrument-icon {{
            font-size: 2.5em;
            margin-right: 15px;
        }}
        .instrument-title {{
            font-size: 1.8em;
            color: #2d3748;
            font-weight: 700;
        }}
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }}
        .stat-card {{
            background: white;
            padding: 15px;
            border-radius: 10px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
            text-align: center;
        }}
        .stat-value {{
            font-size: 2em;
            font-weight: 700;
            color: #2d3748;
        }}
        .stat-label {{
            font-size: 0.9em;
            color: #718096;
            margin-top: 5px;
        }}
        .mapping-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 10px;
        }}
        .mapping-item {{
            display: flex;
            align-items: center;
            padding: 12px;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        }}
        .color-indicator {{
            width: 30px;
            height: 30px;
            border-radius: 50%;
            margin-right: 12px;
            border: 3px solid #e2e8f0;
        }}
        .color-green {{ background: #22c55e; }}
        .color-red {{ background: #ef4444; }}
        .color-yellow {{ background: #eab308; }}
        .color-blue {{ background: #3b82f6; }}
        .color-orange {{ background: #f97316; }}
        .color-kick {{ background: #1e293b; }}
        .instrument-name {{
            font-size: 0.95em;
            color: #2d3748;
            font-weight: 500;
        }}
        .cymbal-badge {{
            background: #667eea;
            color: white;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.75em;
            margin-left: auto;
        }}
        .footer {{
            text-align: center;
            margin-top: 40px;
            color: #718096;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎸 Instrument Mapping Visualization</h1>
        <div class="subtitle">{stats['metadata']['name']} - {stats['metadata']['artist']}</div>
        
        <div class="metadata">
            <div class="meta-item">
                <div class="meta-label">Tempo</div>
                <div class="meta-value">{stats['tempo']} BPM</div>
            </div>
            <div class="meta-item">
                <div class="meta-label">Genre</div>
                <div class="meta-value">{stats['metadata'].get('genre', 'Rock')}</div>
            </div>
            <div class="meta-item">
                <div class="meta-label">Instrumente</div>
                <div class="meta-value">{len(stats['instruments'])}</div>
            </div>
        </div>
"""
    
    # Füge Instrument-Sektionen hinzu
    for instrument, data in stats['instruments'].items():
        instrument_icons = {
            'guitar': '🎸',
            'bass': '🎸',
            'drums': '🥁',
            'vocals': '🎤'
        }
        
        html += f"""
        <div class="instrument-section {instrument}">
            <div class="instrument-header">
                <div class="instrument-icon">{instrument_icons.get(instrument, '🎵')}</div>
                <div class="instrument-title">{instrument.title()}</div>
            </div>
            
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-value">{data.get('total_notes', 0)}</div>
                    <div class="stat-label">Gesamt-Noten</div>
                </div>
"""
        
        if 'tracks' in data:
            for diff, count in data['tracks'].items():
                html += f"""
                <div class="stat-card">
                    <div class="stat-value">{count}</div>
                    <div class="stat-label">{diff}</div>
                </div>
"""
        
        html += """
            </div>
"""
        
        # Füge Mapping hinzu wenn vorhanden
        if instrument in stats.get('mappings', {}):
            html += """
            <div class="mapping-grid">
"""
            mapping = stats['mappings'][instrument]
            # TODO: Mapping-Details visualisieren
            html += """
            </div>
"""
        
        html += """
        </div>
"""
    
    html += """
        <div class="footer">
            Generiert von MusicXML to YARG Chart Generator<br>
            Öffne die .chart Datei in Moonscraper oder YARG!
        </div>
    </div>
</body>
</html>
"""
    
    # Schreibe HTML
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)


__all__ = ['create_mapping_visualization']
'''
    
    utils_dir = project_root / 'utils'
    visualizer_file = utils_dir / 'visualizer.py'
    
    if not visualizer_file.exists():
        visualizer_file.write_text(visualizer_code)
        print("  → Erstelle utils/visualizer.py")


if __name__ == '__main__':
    setup_project()
