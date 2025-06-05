"""
Music theory calculations for chord analysis.

This module handles all music theory related calculations including
note identification, interval calculation, and chord analysis.
"""

from typing import List, Dict, Set, Optional, Tuple
import logging
from music21 import pitch, interval, note

logger = logging.getLogger(__name__)


class TheoryCalculator:
    """Handles music theory calculations for chords."""
    
    def __init__(self):
        """Initialize with required mappings."""
        # Import maps lazily to avoid circular imports
        from maps import (
            CHORD_INTERVALS,
            NOTE_TO_NUM,
            NUM_TO_NOTE,
            STANDARD_TUNING_NOTES_OCTAVE
        )
        
        self.chord_intervals = CHORD_INTERVALS
        self.note_to_num = NOTE_TO_NUM
        self.num_to_note = NUM_TO_NOTE
        self.tuning = STANDARD_TUNING_NOTES_OCTAVE
    
    def calculate_notes_from_frets(
        self, 
        frets: List[int], 
        root: Optional[str] = None
    ) -> List[str]:
        """
        Calculate the notes produced by given fret positions.
        
        Args:
            frets: List of fret positions (-1 for muted, 0 for open)
            root: Root note for reference (optional)
            
        Returns:
            List of note names
        """
        if len(frets) != 6:
            raise ValueError(f"Expected 6 frets, got {len(frets)}")
        
        notes = []
        
        for i, fret in enumerate(frets):
            if fret == -1:  # Muted string
                notes.append(None)
            else:
                # Get the open string note
                open_note = pitch.Pitch(self.tuning[i])
                # Calculate the fretted note
                fretted_note = open_note.transpose(fret)
                notes.append(fretted_note.name)
        
        logger.debug(f"Calculated notes from frets {frets}: {notes}")
        return notes
    
    def calculate_intervals(
        self, 
        notes: List[str], 
        root: str
    ) -> List[str]:
        """
        Calculate intervals of notes relative to a root note.
        
        Args:
            notes: List of note names (None for muted strings)
            root: Root note
            
        Returns:
            List of interval names
        """
        intervals = []
        
        # Define semitone mapping (C=0)
        note_to_semitone = {
            'C': 0, 'C#': 1, 'Db': 1, 
            'D': 2, 'D#': 3, 'Eb': 3,
            'E': 4, 
            'F': 5, 'F#': 6, 'Gb': 6, 
            'G': 7, 'G#': 8, 'Ab': 8,
            'A': 9, 'A#': 10, 'Bb': 10, 
            'B': 11
        }
        
        # Map from semitone difference to interval name
        semitone_to_interval = {
            0: '1',    # Root/Octave
            1: 'b2',   # Minor second
            2: '2',    # Major second
            3: 'b3',   # Minor third
            4: '3',    # Major third
            5: '4',    # Perfect fourth
            6: 'b5',   # Diminished fifth / Tritone
            7: '5',    # Perfect fifth
            8: '#5',   # Augmented fifth
            9: '6',    # Major sixth
            10: 'b7',  # Minor seventh
            11: '7'    # Major seventh
        }
        
        # Get root semitone value
        root_base = root.rstrip('0123456789')
        if root_base not in note_to_semitone:
            # For rare cases, use the music21 approach
            root_pitch = pitch.Pitch(root)
            
            for note_name in notes:
                if note_name is None:  # Muted string
                    intervals.append(None)
                else:
                    note_pitch = pitch.Pitch(note_name)
                    # Calculate interval from root
                    intv = interval.Interval(root_pitch, note_pitch)
                    intervals.append(self._simplify_interval(intv))
        else:
            # Use the semitone-based approach for better handling of enharmonics
            root_semitone = note_to_semitone[root_base]
            
            for note_name in notes:
                if note_name is None:  # Muted string
                    intervals.append(None)
                else:
                    # Extract the note name without octave
                    base_note = note_name.rstrip('0123456789')
                    if base_note in note_to_semitone:
                        note_semitone = note_to_semitone[base_note]
                        
                        # Calculate interval in semitones (normalized to 0-11)
                        semitone_diff = (note_semitone - root_semitone) % 12
                        interval_name = semitone_to_interval[semitone_diff]
                        intervals.append(interval_name)
                    else:
                        # Fallback to music21 for unusual notes
                        note_pitch = pitch.Pitch(note_name)
                        root_pitch = pitch.Pitch(root)
                        intv = interval.Interval(root_pitch, note_pitch)
                        intervals.append(self._simplify_interval(intv))
        
        logger.debug(f"Calculated intervals from {root}: {intervals}")
        return intervals
    
    def get_chord_intervals(self, chord_type: str) -> Set[str]:
        """
        Get the expected intervals for a chord type.
        
        Args:
            chord_type: The chord type (e.g., 'maj', 'min7')
            
        Returns:
            Set of interval names
        """
        chord_type_lower = chord_type.lower()
        
        # Direct lookup with chord_type as key
        if chord_type_lower in self.chord_intervals:
            return set(self.chord_intervals[chord_type_lower])
        
        # Try to find a close match
        for key in self.chord_intervals:
            if key in chord_type_lower or chord_type_lower in key:
                logger.warning(f"Using approximate match: {key} for {chord_type}")
                return set(self.chord_intervals[key])
        
        logger.warning(f"No intervals found for chord type: {chord_type}")
        return set()
    
    def has_critical_intervals(
        self, 
        actual_intervals: List[str], 
        chord_type: str
    ) -> bool:
        """
        Check if a chord has the critical intervals for its type.
        
        Args:
            actual_intervals: List of actual intervals in the chord
            chord_type: The expected chord type
            
        Returns:
            True if chord has critical intervals
        """
        # Get non-None intervals
        actual = {i for i in actual_intervals if i is not None}
        
        # Define critical intervals for each chord type
        critical_intervals = {
            'maj': {'1', '3', '5'},
            'min': {'1', 'b3', '5'},
            'dim': {'1', 'b3', 'b5'},
            'aug': {'1', '3', '#5'},
            'maj7': {'1', '3', '7'},
            'min7': {'1', 'b3', 'b7'},
            '7': {'1', '3', 'b7'},
            'dim7': {'1', 'b3', 'b5', 'bb7'},
        }
        
        chord_type_lower = chord_type.lower()
        
        # Find matching critical intervals
        for chord_key, required in critical_intervals.items():
            if chord_key in chord_type_lower:
                # Check if we have at least the critical intervals
                missing = required - actual
                if len(missing) <= 1:  # Allow one missing interval
                    return True
        
        # Default check: root and at least one other chord tone
        return '1' in actual and len(actual) >= 2
    
    def identify_chord(
        self, 
        notes: List[str], 
        expected_root: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Identify a chord from its notes.
        
        Args:
            notes: List of note names
            expected_root: Expected root note (optional)
            
        Returns:
            Dictionary with root, type, and quality
        """
        # Get unique non-None notes
        unique_notes = list({n for n in notes if n is not None})
        
        if not unique_notes:
            return {'root': None, 'type': 'unknown', 'quality': 'unknown'}
        
        # Try each note as potential root
        best_match = None
        best_score = 0
        
        for potential_root in unique_notes:
            intervals = self.calculate_intervals(notes, potential_root)
            interval_set = {i for i in intervals if i is not None}
            
            # Score based on how well intervals match known chord types
            for chord_type, expected_intervals in self.chord_intervals.items():
                expected_set = set(expected_intervals)
                
                # Calculate match score
                common = interval_set & expected_set
                score = len(common) / max(len(interval_set), len(expected_set))
                
                # Bonus for matching expected root
                if expected_root and potential_root == expected_root:
                    score += 0.2
                
                if score > best_score:
                    best_score = score
                    best_match = {
                        'root': potential_root,
                        'type': chord_type,
                        'quality': self._get_chord_quality(chord_type),
                        'intervals': list(interval_set),
                        'score': score
                    }
        
        return best_match or {'root': unique_notes[0], 'type': 'unknown', 'quality': 'unknown'}
    
    def _simplify_interval(self, intv: interval.Interval) -> str:
        """Convert music21 interval to simple interval notation."""
        # Get the simple interval (within an octave)
        simple = intv.simpleName
        
        # Convert to our notation
        interval_map = {
            'P1': '1',
            'm2': 'b2',
            'M2': '2',
            'm3': 'b3',
            'M3': '3',
            'P4': '4',
            'A4': '#4',
            'd5': 'b5',
            'P5': '5',
            'A5': '#5',
            'm6': 'b6',
            'M6': '6',
            'd7': 'bb7',
            'm7': 'b7',
            'M7': '7',
            'P8': '1'  # Octave = root
        }
        
        return interval_map.get(simple, simple)
    
    def _get_chord_quality(self, chord_type: str) -> str:
        """Determine the quality of a chord from its type."""
        chord_type_lower = chord_type.lower()
        
        if 'min' in chord_type_lower:
            return 'minor'
        elif 'maj' in chord_type_lower or chord_type_lower == 'maj':
            return 'major'
        elif 'dim' in chord_type_lower:
            return 'diminished'
        elif 'aug' in chord_type_lower:
            return 'augmented'
        elif chord_type_lower == '7' or 'dom' in chord_type_lower:
            return 'dominant'
        else:
            return 'other'
    
    def transpose_chord(
        self, 
        chord_intervals: Set[str], 
        semitones: int
    ) -> Set[str]:
        """
        Transpose chord intervals by a number of semitones.
        
        This doesn't actually change intervals (they're relative),
        but provided for API completeness.
        """
        # Intervals don't change with transposition
        return chord_intervals
    
    def get_enharmonic_equivalent(self, note_name: str) -> str:
        """Get the enharmonic equivalent of a note."""
        p = pitch.Pitch(note_name)
        enharmonic = p.getEnharmonic()
        return enharmonic.name if enharmonic else note_name
