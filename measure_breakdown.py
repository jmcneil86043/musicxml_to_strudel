#!/usr/bin/env python3
"""
Create a measure-by-measure breakdown to help verify accuracy.
"""

import sys
import os

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from musicxml_parser import MusicXMLParser
from strudel_generator import StrudelGenerator

def measure_by_measure_breakdown():
    """Show the violin part broken down by measures for easy verification."""
    parser = MusicXMLParser("sample_input/Collab with Skitter V2.musicxml")
    part_data = parser.parse_part("Violin")
    generator = StrudelGenerator()
    
    # Group notes by measure
    measures = {}
    for note in part_data.notes:
        if note.measure_number not in measures:
            measures[note.measure_number] = []
        measures[note.measure_number].append(note)
    
    print("VIOLIN PART - MEASURE BY MEASURE BREAKDOWN")
    print("=" * 70)
    print(f"Total measures: {max(measures.keys())}")
    print(f"Tempo: {part_data.tempo} BPM")
    print(f"Time signature: {part_data.time_signature.beats}/{part_data.time_signature.beat_type}")
    print(f"Divisions: {part_data.divisions} (per quarter note)")
    print()
    
    # Show first 20 measures in detail
    for measure_num in sorted(measures.keys())[:20]:
        notes_in_measure = measures[measure_num]
        
        # Convert to Strudel notation
        strudel_notes = []
        for note in notes_in_measure:
            if note.is_rest:
                strudel_notes.append("~")
            else:
                strudel_notes.append(generator._note_to_string(note))
        
        # Show durations and note names
        note_details = []
        for note in notes_in_measure:
            if note.is_rest:
                note_details.append(f"REST({note.duration})")
            else:
                accidental = ""
                if note.alter == -1:
                    accidental = "b"
                elif note.alter == 1:
                    accidental = "#"
                note_details.append(f"{note.step}{accidental}{note.octave}({note.duration})")
        
        strudel_pattern = " ".join(strudel_notes)
        note_detail_str = " + ".join(note_details)
        
        print(f"Measure {measure_num:2d}: {strudel_pattern:30} | {note_detail_str}")
    
    print("\nSTRUDEL COMPLETE PATTERN:")
    print("=" * 70)
    full_pattern = generator.generate_mini_notation(part_data)
    print(full_pattern)

if __name__ == "__main__":
    measure_by_measure_breakdown()
