"""
MusicXML Parser for extracting musical data from MusicXML files.
Focuses on extracting notes, durations, and timing information.
"""

import xml.etree.ElementTree as ET
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass


@dataclass
class Note:
    """Represents a musical note with pitch and duration information."""
    step: str  # C, D, E, F, G, A, B
    octave: int
    alter: int = 0  # -1 for flat, 1 for sharp, 0 for natural
    duration: int = 0  # Duration in MusicXML divisions
    is_rest: bool = False
    measure_number: int = 1
    is_chord: bool = False  # True if this note is part of a chord
    chord_position: int = 0  # Position within the measure (for grouping simultaneous notes)
    staff: int = 1  # Staff number (1 = treble/right hand, 2 = bass/left hand for piano)


@dataclass
class TimeSignature:
    """Represents time signature information."""
    beats: int = 4
    beat_type: int = 4


@dataclass
class PartData:
    """Contains all musical data for a specific part."""
    part_name: str
    notes: List[Note]
    time_signature: TimeSignature
    divisions: int = 1  # Quarter note divisions per measure
    tempo: int = 120  # BPM


class MusicXMLParser:
    """Parser for extracting musical information from MusicXML files."""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.tree = None
        self.root = None
        self._load_file()
    
    def _load_file(self):
        """Load and parse the MusicXML file."""
        try:
            self.tree = ET.parse(self.file_path)
            self.root = self.tree.getroot()
        except ET.ParseError as e:
            raise ValueError(f"Failed to parse MusicXML file: {e}")
        except FileNotFoundError:
            raise FileNotFoundError(f"MusicXML file not found: {self.file_path}")
    
    def get_part_names(self) -> List[str]:
        """Extract all part names from the score."""
        part_names = []
        part_list = self.root.find('part-list')
        if part_list is not None:
            for score_part in part_list.findall('score-part'):
                part_name_elem = score_part.find('part-name')
                if part_name_elem is not None:
                    part_names.append(part_name_elem.text)
        return part_names
    
    def get_part_id_by_name(self, part_name: str) -> Optional[str]:
        """Get the part ID for a given part name."""
        part_list = self.root.find('part-list')
        if part_list is not None:
            for score_part in part_list.findall('score-part'):
                part_name_elem = score_part.find('part-name')
                if part_name_elem is not None and part_name_elem.text == part_name:
                    return score_part.get('id')
        return None
    
    def parse_part(self, part_name: str) -> PartData:
        """Parse a specific part and extract its musical data."""
        part_id = self.get_part_id_by_name(part_name)
        if not part_id:
            raise ValueError(f"Part '{part_name}' not found in the score")
        
        # Find the part element
        part_elem = self.root.find(f"part[@id='{part_id}']")
        if part_elem is None:
            raise ValueError(f"Part data for '{part_name}' not found")
        
        # Initialize part data
        part_data = PartData(
            part_name=part_name,
            notes=[],
            time_signature=TimeSignature(),
            divisions=1,
            tempo=120
        )
        
        # Parse measures
        for measure in part_elem.findall('measure'):
            measure_number = int(measure.get('number', 1))
            
            # Parse attributes (time signature, divisions, etc.)
            attributes = measure.find('attributes')
            if attributes is not None:
                self._parse_attributes(attributes, part_data)
            
            # Parse tempo information
            self._parse_tempo(measure, part_data)
            
            # Parse notes
            for note_elem in measure.findall('note'):
                note = self._parse_note(note_elem, measure_number, part_data.divisions)
                if note:
                    part_data.notes.append(note)
        
        return part_data
    
    def _parse_attributes(self, attributes: ET.Element, part_data: PartData):
        """Parse attributes like time signature and divisions."""
        # Parse divisions
        divisions_elem = attributes.find('divisions')
        if divisions_elem is not None:
            part_data.divisions = int(divisions_elem.text)
        
        # Parse time signature
        time_elem = attributes.find('time')
        if time_elem is not None:
            beats_elem = time_elem.find('beats')
            beat_type_elem = time_elem.find('beat-type')
            if beats_elem is not None and beat_type_elem is not None:
                part_data.time_signature.beats = int(beats_elem.text)
                part_data.time_signature.beat_type = int(beat_type_elem.text)
    
    def _parse_tempo(self, measure: ET.Element, part_data: PartData):
        """Parse tempo information from direction elements."""
        for direction in measure.findall('direction'):
            direction_type = direction.find('direction-type')
            if direction_type is not None:
                metronome = direction_type.find('metronome')
                if metronome is not None:
                    per_minute = metronome.find('per-minute')
                    if per_minute is not None:
                        part_data.tempo = int(per_minute.text)
    
    def _parse_note(self, note_elem: ET.Element, measure_number: int, divisions: int) -> Optional[Note]:
        """Parse a single note element."""
        # Check if this note is part of a chord
        chord_elem = note_elem.find('chord')
        is_chord = chord_elem is not None
        
        # Parse staff information (for piano with multiple staves)
        staff_elem = note_elem.find('staff')
        staff = int(staff_elem.text) if staff_elem is not None else 1
        
        # Check if it's a rest
        rest_elem = note_elem.find('rest')
        if rest_elem is not None:
            duration_elem = note_elem.find('duration')
            duration = int(duration_elem.text) if duration_elem is not None else 0
            return Note(
                step="",
                octave=0,
                duration=duration,
                is_rest=True,
                measure_number=measure_number,
                is_chord=is_chord,
                staff=staff
            )
        
        # Parse pitch information
        pitch_elem = note_elem.find('pitch')
        if pitch_elem is None:
            return None  # Skip notes without pitch (like grace notes)
        
        step_elem = pitch_elem.find('step')
        octave_elem = pitch_elem.find('octave')
        alter_elem = pitch_elem.find('alter')
        
        if step_elem is None or octave_elem is None:
            return None
        
        step = step_elem.text
        octave = int(octave_elem.text)
        alter = int(alter_elem.text) if alter_elem is not None else 0
        
        # Parse duration
        duration_elem = note_elem.find('duration')
        duration = int(duration_elem.text) if duration_elem is not None else 0
        
        return Note(
            step=step,
            octave=octave,
            alter=alter,
            duration=duration,
            is_rest=False,
            measure_number=measure_number,
            is_chord=is_chord,
            staff=staff
        )
