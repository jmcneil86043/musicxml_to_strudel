# MusicXML to Strudel Converter

This project converts MusicXML files (exported from MuseScore 4) to Strudel mini notation format for use with the [Strudel](https://strudel.cc/) live coding environment.

## Features

- Parse MusicXML files and extract musical data
- Convert monophonic parts to Strudel mini notation
- Support for notes, rests, durations, and basic rhythm
- **Automatic tempo matching** with `setcpm()` function calls
- Convert single parts or all parts at once
- Command-line interface for easy usage
- Advanced rhythm notation with duration weights
- Currently optimized for monophonic parts (like Violin)

## Usage

### Command Line

```bash
# Convert the Violin part (default)
python src/converter.py "sample_input/Collab with Skitter V2.musicxml"

# Convert a specific part
python src/converter.py "sample_input/Collab with Skitter V2.musicxml" --part "Piano"

# Convert ALL parts at once
python src/converter.py "sample_input/Collab with Skitter V2.musicxml" --all-parts

# Save output to file
python src/converter.py "sample_input/Collab with Skitter V2.musicxml" --output violin_pattern.js

# Use advanced rhythm notation
python src/converter.py "sample_input/Collab with Skitter V2.musicxml" --advanced

# Convert all parts with advanced notation and save to file
python src/converter.py "sample_input/Collab with Skitter V2.musicxml" --all-parts --advanced --output complete_score.js
```

### Python API

```python
from src.converter import convert_part_to_strudel, convert_all_parts_to_strudel

# Convert single part to Strudel notation
violin_code = convert_part_to_strudel("sample_input/Collab with Skitter V2.musicxml", "Violin")
print(f"note({violin_code})")

# Convert all parts to Strudel notation
all_parts = convert_all_parts_to_strudel("sample_input/Collab with Skitter V2.musicxml", advanced=True)
for part_name, notation in all_parts.items():
    print(f"// {part_name}")
    print(f"note({notation})")
```

## Project Structure

```
muse_to_strudl/
├── src/
│   ├── musicxml_parser.py       # MusicXML parsing logic
│   ├── strudel_generator.py     # Strudel mini notation generation
│   └── converter.py             # Main converter script and CLI
├── sample_input/
│   └── Collab with Skitter V2.musicxml
├── venv/                        # Virtual environment (created by setup)
├── requirements.txt             # Production dependencies (currently none)
├── requirements-dev.txt         # Development dependencies
├── setup.sh                     # Setup script for development environment
├── .gitignore                   # Git ignore file
└── README.md
```

## Setup

### Quick Setup
```bash
# Clone or navigate to the project directory
cd muse_to_strudl

# Run the setup script
./setup.sh

# Or for development with additional tools:
./setup.sh dev
```

### Manual Setup
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies (optional)
pip install -r requirements-dev.txt
```

## Requirements

- Python 3.7+
- No external dependencies for basic functionality (uses only standard library)
- Optional development dependencies listed in `requirements-dev.txt`

## Strudel Mini Notation

The generated patterns use [Strudel mini notation](https://strudel.cc/learn/mini-notation/) syntax:

- Notes: `c4 d4 e4 f4` (note names with octave numbers)
- Rests: `~` 
- Sequences: `"c4 d4 e4 f4"` (space-separated)
- Complex rhythms: `"<c4@2 d4 e4>"` (with duration weights)

## Example Output

### Single Part
```javascript
// Generated from sample_input/Collab with Skitter V2.musicxml
// Time signature: 4/4
// Tempo: 112 BPM

// Set the tempo to match the original score
setcpm(112).note(`<d5 g5 bb5 g5 d6 ~ d6 bb5 d6 c6 ~ c6 e6 d6 bb5 f5 d5 f5
g5 ~ bb5 c6 e6 bb5 ~ d6 e6 c6 e6 c6 a5 g5 e5 d5>`);
```

### All Parts
```javascript
// Generated from sample_input/Collab with Skitter V2.musicxml
// Time signature: 4/4
// Tempo: 112 BPM

// Set the tempo to match the original score
setcpm(112);

// Violin part
const violin = note(`<d5 g5 bb5 g5 d6 ~ d6 bb5 d6 c6>`);

// Viola part  
const viola = note(`<f4 e4 c4 a3 ~ e4 g4 e4 ~ e4>`);

// Piano part
const piano = note(`<f3 bb3 d4 ~ d3 f3 bb3 ~ e3 g3 c4>`);

// Example: Play all parts together
setcpm(112).stack(violin, viola, piano);
```

## Current Limitations

- Optimized for monophonic parts (single melody lines)
- Basic rhythm support (advanced rhythm patterns coming soon)
- No chord support yet (planned for Piano parts)
- Limited to note pitch and basic duration information

## Future Enhancements

- Full polyphonic support for Piano parts
- Advanced rhythm pattern generation
- Chord notation support
- Articulation and dynamics mapping
- Multiple output format options
