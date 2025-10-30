"""
Main converter script for MusicXML to Strudel mini notation.
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime

from musicxml_parser import MusicXMLParser, PartData
from strudel_generator import StrudelGenerator


def main():
    """Main function to handle command-line arguments and perform conversion."""
    parser = argparse.ArgumentParser(description='Convert MusicXML to Strudel notation')
    parser.add_argument('file', help='Path to MusicXML file')
    parser.add_argument('--part', help='Name of the part to convert (e.g., "Violin", "Piano")')
    parser.add_argument('--output', help='Output file path (optional)')
    parser.add_argument('--all-parts', action='store_true', help='Convert all parts in the file')
    parser.add_argument('--advanced', action='store_true', help='Use advanced pattern generation with rhythm info')
    parser.add_argument('--debug', action='store_true', help='Show measure-by-measure breakdown for verification')
    
    args = parser.parse_args()
    
    try:
        # Parse the MusicXML file
        print(f"Parsing MusicXML file: {args.file}")
        parser_obj = MusicXMLParser(args.file)
        
        # List available parts
        available_parts = parser_obj.get_part_names()
        print(f"Available parts: {', '.join(available_parts)}")
        
        # Determine which parts to convert
        if args.all_parts:
            parts_to_convert = available_parts
            print(f"Converting all {len(parts_to_convert)} parts...")
        else:
            # Check if requested part exists
            if args.part not in available_parts:
                print(f"Error: Part '{args.part}' not found.")
                print(f"Available parts are: {', '.join(available_parts)}")
                return 1
            parts_to_convert = [args.part]
            print(f"Converting single part: {args.part}")
        
        # Convert each part
        all_results = []
        for part_name in parts_to_convert:
            print(f"\n--- Processing part: {part_name} ---")
            
            # Parse the specified part
            part_data = parser_obj.parse_part(part_name)
            
            # Show debug info if requested
            if args.debug:
                print(f"\n--- MEASURE-BY-MEASURE BREAKDOWN FOR {part_name.upper()} ---")
                generator_debug = StrudelGenerator()
                show_measure_breakdown(part_data, generator_debug)
            
            print(f"Found {len(part_data.notes)} notes/rests")
            print(f"Time signature: {part_data.time_signature.beats}/{part_data.time_signature.beat_type}")
            print(f"Tempo: {part_data.tempo} BPM")
            print(f"Divisions: {part_data.divisions}")
            
            # Check if this part has multiple staves (like piano)
            staves = set(note.staff for note in part_data.notes if not note.is_rest)
            
            if len(staves) > 1:
                # Multi-staff part - create separate patterns for each staff
                print(f"Detected {len(staves)} staves, creating separate patterns...")
                
                for staff_num in sorted(staves):
                    # Create a new PartData with only notes from this staff
                    staff_notes = [note for note in part_data.notes if note.staff == staff_num]
                    staff_part_data = PartData(
                        part_name=f"{part_name} Staff {staff_num}",
                        notes=staff_notes,
                        time_signature=part_data.time_signature,
                        divisions=part_data.divisions,
                        tempo=part_data.tempo
                    )
                    
                    # Generate Strudel mini notation for this staff
                    generator = StrudelGenerator()
                    if args.advanced:
                        mini_notation = generator.generate_advanced_pattern(staff_part_data)
                    else:
                        mini_notation = generator.generate_mini_notation(staff_part_data)
                    
                    # Determine staff name (treble/bass for piano)
                    if part_name.lower() == 'piano':
                        staff_name = f"{part_name} {'Treble' if staff_num == 1 else 'Bass'}"
                    else:
                        staff_name = f"{part_name} Staff {staff_num}"
                    
                    # Store result for this staff
                    staff_result = {
                        'name': staff_name,
                        'notation': mini_notation,
                        'data': staff_part_data
                    }
                    all_results.append(staff_result)
            else:
                # Single staff part - use original logic
                generator = StrudelGenerator()
                if args.advanced:
                    mini_notation = generator.generate_advanced_pattern(part_data)
                else:
                    mini_notation = generator.generate_mini_notation(part_data)
                
                # Store result for this part
                part_result = {
                    'name': part_name,
                    'notation': mini_notation,
                    'data': part_data
                }
                all_results.append(part_result)
            
            # Output the result for this part
            print("\n" + "="*50)
            print(f"STRUDEL MINI NOTATION - {part_name.upper()}:")
            print("="*50)
            print(f"// {part_name}")
            print(f"note({mini_notation})")
            print("="*50)
        
        # Determine output file path
        output_path = args.output
        if not output_path:
            # Auto-generate output filename in output folder
            input_name = Path(args.file).stem
            output_dir = Path("output")
            output_dir.mkdir(exist_ok=True)  # Create output directory if it doesn't exist
            output_path = output_dir / f"{input_name}_strudel.js"
        
        # Save to file
        with open(output_path, 'w') as f:
                f.write(f"// Generated from {args.file}\n")
                f.write(f"// Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"// Parts converted: {', '.join([r['name'] for r in all_results])}\n\n")
                
                if args.all_parts:
                    # Get global tempo and time signature from first part (they should be the same)
                    global_part_data = all_results[0]['data']
                    # Calculate correct CPM for Strudel - divide by 4 to account for cycle timing
                    adjusted_cpm = global_part_data.tempo / 4
                    f.write(f"// Time signature: {global_part_data.time_signature.beats}/{global_part_data.time_signature.beat_type}\n")
                    f.write(f"// Tempo: {global_part_data.tempo} BPM (adjusted to {adjusted_cpm} CPM for Strudel)\n\n")
                    f.write(f"// Set the tempo to match the original score\n")
                    f.write(f"setcpm({adjusted_cpm});\n\n")
                    
                    # Multiple parts - create separate variables for each
                    for result in all_results:
                        part_name = result['name']
                        mini_notation = result['notation']
                        
                        # Create a safe variable name
                        var_name = part_name.lower().replace(' ', '_').replace('-', '_')
                        
                        f.write(f"// {part_name} part\n")
                        
                        # Split the notation to handle the pattern and comments separately
                        if "/*" in mini_notation:
                            pattern_part, comment_part = mini_notation.split("/*", 1)
                            f.write(f"const {var_name} = note({pattern_part.strip()});")
                            f.write(f"\n\n/*{comment_part}")
                        else:
                            f.write(f"const {var_name} = note({mini_notation});\n\n")
                    
                    # Add a combined pattern suggestion
                    f.write("// Example: Play all parts together\n")
                    part_vars = [r['name'].lower().replace(' ', '_').replace('-', '_') for r in all_results]
                    f.write(f"setcpm({adjusted_cpm}).stack({', '.join(part_vars)});\n\n")
                    
                    # Add individual pattern suggestions
                    f.write("// Example: Play parts individually\n")
                    for result in all_results:
                        var_name = result['name'].lower().replace(' ', '_').replace('-', '_')
                        f.write(f"// {var_name};\n")
                else:
                    # Single part - use original format
                    result = all_results[0]
                    part_data = result['data']
                    mini_notation = result['notation']
                    # Calculate correct CPM for Strudel - divide by 4 to account for cycle timing
                    adjusted_cpm = part_data.tempo / 4
                    f.write(f"// Time signature: {part_data.time_signature.beats}/{part_data.time_signature.beat_type}\n")
                    f.write(f"// Tempo: {part_data.tempo} BPM (adjusted to {adjusted_cpm} CPM for Strudel)\n\n")
                    f.write(f"// Set the tempo to match the original score\n")
                    f.write(f"setcpm({adjusted_cpm}).note({mini_notation})\n")
                    
        print(f"\nOutput saved to: {output_path}")
        
        return 0
        
    except Exception as e:
        print(f"Error: {e}")
        return 1


def convert_part_to_strudel(musicxml_file: str, part_name: str = "Violin") -> str:
    """
    Utility function to convert a MusicXML part to Strudel notation.
    
    Args:
        musicxml_file: Path to the MusicXML file
        part_name: Name of the part to convert
    
    Returns:
        String containing the Strudel mini notation
    """
    try:
        parser = MusicXMLParser(musicxml_file)
        part_data = parser.parse_part(part_name)
        generator = StrudelGenerator()
        return generator.generate_mini_notation(part_data)
    except Exception as e:
        raise ValueError(f"Failed to convert {part_name}: {e}")


def convert_all_parts_to_strudel(musicxml_file: str, advanced: bool = False) -> dict:
    """
    Utility function to convert all parts in a MusicXML file to Strudel notation.
    
    Args:
        musicxml_file: Path to the MusicXML file
        advanced: Whether to use advanced rhythm notation
    
    Returns:
        Dictionary mapping part names to their Strudel mini notation
    """
    try:
        parser = MusicXMLParser(musicxml_file)
        available_parts = parser.get_part_names()
        generator = StrudelGenerator()
        
        results = {}
        for part_name in available_parts:
            part_data = parser.parse_part(part_name)
            if advanced:
                notation = generator.generate_advanced_pattern(part_data)
            else:
                notation = generator.generate_mini_notation(part_data)
            results[part_name] = notation
            
        return results
    except Exception as e:
        raise ValueError(f"Failed to convert parts: {e}")


def show_measure_breakdown(part_data, generator):
    """Show measure-by-measure breakdown for verification."""
    from collections import defaultdict
    
    # Group notes by measure
    measures = defaultdict(list)
    for note in part_data.notes:
        measures[note.measure_number].append(note)
    
    print(f"Total measures: {max(measures.keys()) if measures else 0}")
    print(f"First 20 measures:")
    print("-" * 80)
    
    for measure_num in sorted(measures.keys())[:20]:
        notes_in_measure = measures[measure_num]
        
        # Convert to Strudel notation
        strudel_notes = []
        note_details = []
        
        for note in notes_in_measure:
            if note.is_rest:
                strudel_notes.append("~")
                note_details.append(f"REST({note.duration})")
            else:
                strudel_notes.append(generator._note_to_string(note))
                accidental = ""
                if note.alter == -1:
                    accidental = "b"
                elif note.alter == 1:
                    accidental = "#"
                note_details.append(f"{note.step}{accidental}{note.octave}({note.duration})")
        
        strudel_pattern = " ".join(strudel_notes)
        note_detail_str = " + ".join(note_details)
        
        print(f"M{measure_num:2d}: {strudel_pattern:35} | {note_detail_str}")
    
    print("-" * 80)


if __name__ == "__main__":
    sys.exit(main())
