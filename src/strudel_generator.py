"""
Strudel Mini Notation Generator
Converts musical data to Strudel mini notation format.
"""

from typing import List, Dict, Tuple
from musicxml_parser import Note, PartData, TimeSignature


class StrudelGenerator:
    """Generates Strudel mini notation from parsed musical data."""
    
    # Note mapping from MusicXML to Strudel notation
    NOTE_MAPPING = {
        'C': 'c',
        'D': 'd',
        'E': 'e',
        'F': 'f',
        'G': 'g',
        'A': 'a',
        'B': 'b'
    }
    
    # Accidental mapping
    ACCIDENTAL_MAPPING = {
        -1: 'b',  # flat
        0: '',    # natural
        1: '#'    # sharp
    }
    
    def __init__(self):
        pass
    
    def _format_mini_notation(self, pattern: str) -> str:
        """Format mini notation with backticks and line breaks for readability."""
        # Use backticks instead of quotes for multi-line strings
        if len(pattern) <= 80:
            return f'`{pattern}`'
        
        # Split into lines of approximately 80 characters
        lines = []
        current_line = ""
        words = pattern.split(' ')
        
        for word in words:
            # If adding this word would exceed 80 characters, start a new line
            if len(current_line) + len(word) + 1 > 80:
                if current_line:  # Don't add empty lines
                    lines.append(current_line)
                current_line = word
            else:
                if current_line:
                    current_line += " " + word
                else:
                    current_line = word
        
        # Add the last line if it has content
        if current_line:
            lines.append(current_line)
        
        # Join lines with proper indentation for multi-line backtick strings
        if len(lines) <= 1:
            return f'`{pattern}`'
        else:
            formatted_lines = ['`' + lines[0]]
            for line in lines[1:-1]:
                formatted_lines.append(line)
            formatted_lines.append(lines[-1] + '`')
            return '\n'.join(formatted_lines)
    
    def generate_mini_notation(self, part_data: PartData) -> str:
        """Generate Strudel mini notation from part data."""
        if not part_data.notes:
            return '`~`'  # Empty pattern
        
        # Group notes by measure
        measures = self._group_notes_by_measure(part_data.notes)
        
        # Convert each measure to mini notation
        measure_patterns = []
        for measure_num in sorted(measures.keys()):
            measure_notes = measures[measure_num]
            pattern = self._convert_measure_to_pattern(
                measure_notes, 
                part_data.divisions, 
                part_data.time_signature
            )
            measure_patterns.append(pattern)
        
        # Join measures with appropriate spacing - each measure will get square brackets
        if len(measure_patterns) == 1:
            return self._format_mini_notation(f"{measure_patterns[0]}")
        else:
            # For multiple measures, join them (brackets added later per measure group)
            full_pattern = ' '.join(measure_patterns)
            return self._format_mini_notation(full_pattern)
    
    def _group_notes_by_measure(self, notes: List[Note]) -> Dict[int, List[Note]]:
        """Group notes by their measure number."""
        measures = {}
        for note in notes:
            if note.measure_number not in measures:
                measures[note.measure_number] = []
            measures[note.measure_number].append(note)
        return measures
    
    def _convert_measure_to_pattern(self, notes: List[Note], divisions: int, 
                                  time_signature: TimeSignature) -> str:
        """Convert notes in a measure to mini notation pattern."""
        if not notes:
            return '~'
        
        # Calculate total duration of the measure in divisions
        total_measure_duration = divisions * time_signature.beats
        
        # Convert notes to notation elements
        notation_elements = []
        for note in notes:
            if note.is_rest:
                notation_elements.append('~')
            else:
                note_str = self._note_to_string(note)
                notation_elements.append(note_str)
        
        # For now, create a simple sequence
        # TODO: Add sophisticated rhythm handling based on durations
        if len(notation_elements) == 1:
            return notation_elements[0]
        else:
            return ' '.join(notation_elements)
    
    def _note_to_string(self, note: Note) -> str:
        """Convert a Note object to Strudel notation string."""
        if note.is_rest:
            return '~'
        
        # Get base note name
        base_note = self.NOTE_MAPPING.get(note.step, 'c').lower()
        
        # Add accidental
        accidental = self.ACCIDENTAL_MAPPING.get(note.alter, '')
        
        # Add octave
        octave_str = str(note.octave)
        
        return f"{base_note}{accidental}{octave_str}"
    
    def _calculate_duration_weight(self, duration: int, divisions: int) -> str:
        """Calculate duration weight for mini notation (using @n syntax)."""
        # Calculate relative weight based on quarter note
        quarter_note_duration = divisions
        relative_weight = duration / quarter_note_duration
        
        if relative_weight == 1.0:
            return ""  # Default weight (quarter note)
        elif relative_weight == 4.0:
            return "@4"  # Whole note
        elif relative_weight == 2.0:
            return "@2"  # Half note
        elif relative_weight == 0.5:
            return "@0.5"  # Eighth note
        elif relative_weight == 0.25:
            return "@0.25"  # Sixteenth note
        elif abs(relative_weight - (2/3)) < 0.01:
            return "@0.67"  # Triplet quarter note (2/3 of quarter)
        elif abs(relative_weight - (4/3)) < 0.01:
            return "@1.33"  # Triplet half note
        elif relative_weight == 3.0:
            return "@3"  # Dotted half note
        elif relative_weight == 1.5:
            return "@1.5"  # Dotted quarter note
        else:
            # Round to 2 decimal places for readability
            return f"@{round(relative_weight, 2)}"
    
    def generate_advanced_pattern(self, part_data: PartData) -> str:
        """Generate sequential measure-by-measure pattern for easy playback tracking."""
        if not part_data.notes:
            return '`~`'
        
        # Group notes by measure
        measures = self._group_notes_by_measure(part_data.notes)
        
        # Convert each measure and create a sequential pattern
        measure_patterns = []
        for measure_num in sorted(measures.keys()):
            measure_notes = measures[measure_num]
            pattern = self._convert_measure_with_rhythm(
                measure_notes, 
                part_data.divisions, 
                part_data.time_signature
            )
            
            # Create a measure entry with comment
            measure_patterns.append({
                'number': measure_num,
                'pattern': pattern,
                'notes': len([n for n in measure_notes if not n.is_rest])
            })
        
        # Format as sequential Strudel pattern
        return self._format_sequential_measures(measure_patterns)
    
    def _group_simultaneous_notes(self, notes: List[Note]) -> List[List[Note]]:
        """Group notes that should be played simultaneously (chords)."""
        if not notes:
            return []
        
        groups = []
        current_group = [notes[0]]
        
        for i in range(1, len(notes)):
            note = notes[i]
            # If this note is marked as a chord, add it to the current group
            if note.is_chord:
                current_group.append(note)
            else:
                # Start a new group
                if current_group:
                    groups.append(current_group)
                current_group = [note]
        
        # Add the last group
        if current_group:
            groups.append(current_group)
        
        return groups
    
    def _convert_measure_with_rhythm(self, notes: List[Note], divisions: int, 
                                   time_signature: TimeSignature) -> str:
        """Convert measure with rhythm information using brackets and weights."""
        if not notes:
            return '~'
        
        # Group simultaneous notes into chords
        note_groups = self._group_simultaneous_notes(notes)
        elements = []
        
        for group in note_groups:
            if len(group) == 1:
                # Single note
                note = group[0]
                note_str = self._note_to_string(note)
                
                # Add duration weight if different from quarter note
                weight = self._calculate_duration_weight(note.duration, divisions)
                if weight:
                    note_str += weight
                
                elements.append(note_str)
            else:
                # Chord - multiple simultaneous notes
                chord_notes = []
                for note in group:
                    chord_notes.append(self._note_to_string(note))
                
                # Use the duration of the first note for the whole chord
                weight = self._calculate_duration_weight(group[0].duration, divisions)
                chord_str = f"[{','.join(chord_notes)}]"
                if weight:
                    chord_str += weight
                
                elements.append(chord_str)
        
        # Return notes as sequential pattern (not simultaneous)
        return ' '.join(elements)
    
    def _format_sequential_measures(self, measure_patterns: List[dict]) -> str:
        """Format measures with line breaks every 4 measures for easy reading."""
        if not measure_patterns:
            return '`~`'
        
        # Create pattern with line breaks every 4 measures
        all_patterns = []
        measure_comments = []
        
        for measure_data in measure_patterns:
            measure_num = measure_data['number']
            pattern = measure_data['pattern']
            note_count = measure_data['notes']
            
            # Add to the pattern list
            all_patterns.append(pattern)
            
            # Create a comment line for reference
            if note_count > 0:
                measure_comments.append(f"// Measure {measure_num}: {pattern} ({note_count} notes)")
            else:
                measure_comments.append(f"// Measure {measure_num}: {pattern} (rest)")
        
        # Group patterns into lines of 4 measures each
        pattern_lines = []
        measure_comments = []
        
        for i in range(0, len(all_patterns), 4):
            group = all_patterns[i:i+4]
            measure_start = i + 1
            measure_end = min(i + 4, len(all_patterns))
            
            # Create the pattern line without inline comments
            line_pattern = ' '.join(group)
            pattern_lines.append(line_pattern)
            
            # Create measure range comment for above the line
            if measure_start == measure_end:
                comment = f"// Measures {measure_start}"
            else:
                comment = f"// Measures {measure_start}-{measure_end}"
            measure_comments.append(comment)
        
        # Create pattern with angle brackets around whole thing, square brackets around each measure
        if len(pattern_lines) == 1:
            main_pattern = f"`<[{pattern_lines[0]}]>`"
        else:
            # Multi-line format with angle brackets around whole pattern
            formatted_lines = [f"`<[{pattern_lines[0]}]"]
            
            # Add middle lines with square brackets around each 4-measure group
            for i in range(1, len(pattern_lines) - 1):
                formatted_lines.append(f"[{pattern_lines[i]}]")
            
            # Add last line
            if len(pattern_lines) > 1:
                formatted_lines.append(f"[{pattern_lines[-1]}]>`")
            
            main_pattern = '\n'.join(formatted_lines)
        
        # Create separate comment section showing measure groupings
        comment_section = []
        for i, comment in enumerate(measure_comments):
            measure_start = i * 4 + 1
            measure_end = min((i + 1) * 4, len(all_patterns))
            if measure_start == measure_end:
                comment_section.append(f"// Measure {measure_start}")
            else:
                comment_section.append(f"// Measures {measure_start}-{measure_end}")
        comments_text = '\n'.join(comment_section)
        
        # Add measure breakdown as comments
        comments = '\n'.join(measure_comments)
        
        # Return formatted pattern with breakdown
        return f"""{main_pattern}

/*
4-measure groupings:
{comments_text}

Individual measures:
{comments}
*/"""
