# 🎼 MusicXML to Strudel Converter

Convert MusicXML files (exported from MuseScore, Sibelius, etc.) to [Strudel](https://strudel.cc/) mini notation format for live coding and algorithmic composition.

## ✨ Features

- **🎹 Multi-Staff Support**: Automatically separates piano parts into treble/bass staves
- **🎵 Chord Detection**: Simultaneous notes converted to proper chord notation `[c3,e3,g3]`
- **🎯 Musical Accuracy**: Preserves timing, duration, pitch, and harmonic content
- **⚡ Automatic Tempo**: Smart BPM to CPM conversion for proper Strudel playback
- **📝 Advanced Notation**: Duration weights, rests, and complex rhythms
- **🔧 CLI & API**: Command-line tool and Python API for integration
- **🎛️ Flexible Output**: Single parts, all parts, or custom combinations
- **🎼 Full Ensemble**: Ready-to-use `stack()` commands for multi-part playback

## Usage

### Command Line

```bash
# Quick conversion (saves to output/ folder automatically)
python src/converter.py --all-parts --advanced "path/to/score.musicxml"

# Custom output location
python src/converter.py --all-parts --advanced --output my_score.js "path/to/score.musicxml"

# Convert specific instrument part
python src/converter.py --part "Violin" --advanced "path/to/score.musicxml"

# Debug mode to see measure-by-measure breakdown
python src/converter.py --all-parts --advanced --debug "path/to/score.musicxml"
```

**💡 Output Files**: By default, converted files are saved to the `output/` folder with automatic naming (`filename_strudel.js`).

### 🎹 Multi-Staff Piano Example

The converter automatically detects and separates piano parts:

```javascript
// Generated output includes separate staves
const piano_treble = note(`<[melody_notes...]>`);
const piano_bass = note(`<[[chord1,chord2,chord3]@4 ...]>`);

// Play together for complete piano sound
setcpm(28).stack(piano_treble, piano_bass);

// Or include in full ensemble
setcpm(28).stack(violin, viola, piano_treble, piano_bass);
```

## 🚀 Installation

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/musicxml-to-strudel.git
cd musicxml-to-strudel

# Set up the environment
chmod +x setup.sh
./setup.sh

# Test with the sample file
python src/converter.py --all-parts --advanced "sample_input/Collab with Skitter V2.musicxml"
```

### Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (currently none required)
pip install -r requirements.txt

# Ready to use!
python src/converter.py --help
```

## 🎵 Example Output

Here's what the converter produces from a typical piano piece:

```javascript
// Piano Bass part - rich chord progressions
const piano_bass = note(`<[[f3,bb3,d4]@4 [d3,f3,bb3]@4 [e3,g3,c4]@4]
[[g2,bb2,d3]@4 [bb2,d3,g3]@4 [a2,c3,f3]@4]>`);

// Piano Treble part - melodic lines  
const piano_treble = note(`<[~@4 ~@4 a3@2 f4@1.5 g4@0.5]
[g4@2 ~@2 [f4,g4,f5,g5]@4]>`);

// Complete piano sound
setcpm(7).stack(piano_treble, piano_bass);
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

## 🎯 Supported Features

### ✅ Currently Supported
- **Multi-staff instruments** (Piano with treble/bass separation)
- **Chord notation** for simultaneous notes
- **Complex rhythms** with duration weights (`@2`, `@0.5`, etc.)  
- **All standard pitches** with flats/sharps (bb, #)
- **Rests and ties** properly handled
- **Multiple parts** in single file
- **Tempo markings** with automatic CPM conversion

### 🔄 Planned Features
- Percussion/drum notation
- Key signature transposition
- Time signature changes within pieces
- Grace notes and ornaments
- Dynamics and articulations

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### Development Setup
```bash
git clone https://github.com/yourusername/musicxml-to-strudel.git
cd musicxml-to-strudel
./setup.sh dev  # Includes development tools
```

## 📄 License

This project is licensed under the **Creative Commons Attribution 4.0 International License** (CC BY 4.0).

You are free to:
- ✅ **Share** — copy and redistribute the material in any medium or format
- ✅ **Adapt** — remix, transform, and build upon the material for any purpose, even commercially

**Attribution Required**: Please provide appropriate credit when using or sharing this work.

See the [LICENSE](LICENSE) file for full details.

## 🙏 Acknowledgments

- [Strudel](https://strudel.cc/) - The amazing live coding environment this converts to
- [MuseScore](https://musescore.org/) - For MusicXML export capabilities
- The live coding and algorithmic music communities

---

**Made with ❤️ for the live coding community**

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
