#!/usr/bin/env python3
"""
More detailed debug script showing the conversion process step by step.
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from musicxml_parser import MusicXMLParser
from strudel_generator import StrudelGenerator

def detailed_conversion_debug():
    """Show step-by-step conversion process."""
    parser = MusicXMLParser("sample_input/Collab with Skitter V2.musicxml")
    part_data = parser.parse_part("Violin")
    generator = StrudelGenerator()
    
    print("STEP 1: Raw note sequence (first 30 notes)")
    print("=" * 60)
    for i, note in enumerate(part_data.notes[:30]):
        if note.is_rest:
            print(f"{i+1:2d}. M{note.measure_number:2d}: ~ (REST, dur={note.duration})")
        else:
            accidental = ""
            if note.alter == -1:
                accidental = "b"
            elif note.alter == 1:
                accidental = "#"
            strudel_note = generator._note_to_string(note)
            print(f"{i+1:2d}. M{note.measure_number:2d}: {note.step}{accidental}{note.octave} → {strudel_note} (dur={note.duration})")
    
    print("\n\nSTEP 2: Generated Strudel pattern")
    print("=" * 60)
    pattern = generator.generate_mini_notation(part_data)
    print(pattern)
    
    print("\n\nSTEP 3: Let's manually check the expected sequence from MusicXML:")
    print("=" * 60)
    print("Based on the MusicXML structure:")
    print("- Measures 1-10: whole measure rests")
    print("- Measure 11: two half rests")
    print("- Measure 12: D5 (whole note)")
    print("- Measure 13: G5 (half), Bb5 (quarter), G5 (quarter)")
    print("- Measure 14: D6 (quarter), rest, D6 Bb5 D6 (triplet)")
    print("- etc.")
    
    print("\nOur generated sequence should be:")
    print("~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ ~ d5 g5 bb5 g5 d6 ~ d6 bb5 d6...")
    
    # Let's extract just the note symbols from the pattern
    import re
    # Extract content between backticks or angle brackets
    if pattern.startswith('`<') and pattern.endswith('>`'):
        content = pattern[2:-2]  # Remove `< and >`
    elif pattern.startswith('`') and pattern.endswith('`'):
        content = pattern[1:-1]  # Remove backticks
    else:
        content = pattern
    
    print(f"\nExtracted pattern: {content}")

if __name__ == "__main__":
    detailed_conversion_debug()
