#!/usr/bin/env python3
"""
Debug script to analyze note parsing and compare with MusicXML source.
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from musicxml_parser import MusicXMLParser

def debug_violin_part():
    """Debug the violin part parsing in detail."""
    parser = MusicXMLParser("sample_input/Collab with Skitter V2.musicxml")
    part_data = parser.parse_part("Violin")
    
    print(f"Total notes parsed: {len(part_data.notes)}")
    print(f"Divisions: {part_data.divisions}")
    print(f"Tempo: {part_data.tempo}")
    print(f"Time signature: {part_data.time_signature.beats}/{part_data.time_signature.beat_type}")
    print()
    
    # Show first 20 notes in detail
    print("First 20 notes with measure numbers:")
    for i, note in enumerate(part_data.notes[:20]):
        if note.is_rest:
            print(f"{i+1:2d}. Measure {note.measure_number:2d}: REST (duration={note.duration})")
        else:
            accidental = ""
            if note.alter == -1:
                accidental = "b"
            elif note.alter == 1:
                accidental = "#"
            print(f"{i+1:2d}. Measure {note.measure_number:2d}: {note.step}{accidental}{note.octave} (duration={note.duration})")
    
    print("\nLet's also look at measures 12-18 specifically:")
    measures_12_18 = [n for n in part_data.notes if 12 <= n.measure_number <= 18]
    for i, note in enumerate(measures_12_18):
        if note.is_rest:
            print(f"M{note.measure_number}: REST (duration={note.duration})")
        else:
            accidental = ""
            if note.alter == -1:
                accidental = "b"
            elif note.alter == 1:
                accidental = "#"
            print(f"M{note.measure_number}: {note.step}{accidental}{note.octave} (duration={note.duration})")

if __name__ == "__main__":
    debug_violin_part()
