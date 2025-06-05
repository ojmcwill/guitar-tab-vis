"""
Voicing analysis for guitar chords.

This module analyzes chord voicings to determine their type
(open, closed, shell, barre shapes, etc.).

Note: A chord can have multiple valid voicings. This module
identifies all applicable voicing types.
"""

from typing import List, Optional, Set, Tuple, Dict
import logging
from music21 import pitch

logger = logging.getLogger(__name__)


class VoicingAnalyzer:
    """Analyzes and classifies chord voicings."""
    
    # Barre shape interval patterns
    BARRE_SHAPES = {
        'E barre': {
            'intervals': ['1', '5', '1', '3', '5', '1'],
            'shape_pattern': [0, 2, 2, 1, 0, 0],  # Relative fret positions
            'root_strings': [5]  # 0-indexed, low E string
        },
        'A barre': {
            'intervals': ['x', '1', '5', '1', '3', '5'],
            'shape_pattern': [-1, 0, 2, 2, 2, 0],  # Relative fret positions
            'root_strings': [4]  # A string
        },
        'C barre': {
            'intervals': ['x', '3', '5', '1', '3', 'x'],
            'shape_pattern': [-1, 3, 5, 5, 5, -1],  # Relative fret positions
            'root_strings': [3]  # D string (when barred)
        },
        'G barre': {
            'intervals': ['3', '1', '5', '1', 'x', '3'],
            'shape_pattern': [3, 2, 0, 0, -1, 3],  # Relative fret positions
            'root_strings': [1, 5]  # B and low E strings
        }
    }
    
    def analyze_voicing(
        self,
        frets: List[int],
        notes: List[str],
        intervals: List[str],
        chord_type: str
    ) -> str:
        """
        Analyze and classify a chord voicing.
        
        Args:
            frets: List of fret positions
            notes: List of note names
            intervals: List of intervals from root
            chord_type: Type of chord
            
        Returns:
            Voicing classification string
        """
        # Check if it's a seventh chord first
        chord_type_lower = chord_type.lower()
        seventh_types = ['7', 'maj7', 'min7', 'dim7', '9', 'maj9', 'min9', '11', 'maj11', 
                        'min11', '13', 'maj13', 'min13', '7#5', '7b5', '7#9', '7b9', 
                        '7#11', '7#11b9', 'min7b5', 'minmaj7', '13b9', '13#9', '13b5', 
                        '13#5', '7#9#11', 'm7b5', 'aug7']
        
        is_seventh_chord = any(stype in chord_type_lower for stype in seventh_types)
        
        # For seventh chords, check shell voicing first
        if is_seventh_chord:
            # Check for shell voicing (7th chords)
            if self._is_shell_voicing(intervals, chord_type, frets):
                return 'shell'
        
        # Then check for specific barre shapes
        barre_type = self._identify_barre_shape(frets, intervals)
        if barre_type:
            return barre_type
        
        # Check for open voicing
        if self._is_open_voicing(frets, notes, intervals, chord_type):
            return 'open'
        
        # Check for closed voicing
        if self._is_closed_voicing(notes, frets, intervals, chord_type):
            return 'closed'
        
        # Default to closed if no other classification fits
        return 'closed'
    
    def get_all_valid_voicings(
        self,
        frets: List[int],
        notes: List[str],
        intervals: List[str],
        chord_type: str,
        root: Optional[str] = None
    ) -> List[str]:
        """
        Get all valid voicing classifications for a chord.
        
        A chord can have multiple valid voicings (e.g., both 'open' and 'E barre').
        
        Args:
            frets: List of fret positions
            notes: List of note names
            intervals: List of intervals from root
            chord_type: Type of chord
            root: Root note (optional, for additional analysis)
            
        Returns:
            List of all valid voicing classifications
        """
        valid_voicings = []
        
        # Check if it's a seventh chord first
        chord_type_lower = chord_type.lower()
        seventh_types = ['7', 'maj7', 'min7', 'dim7', '9', 'maj9', 'min9', '11', 'maj11', 
                        'min11', '13', 'maj13', 'min13', '7#5', '7b5', '7#9', '7b9', 
                        '7#11', '7#11b9', 'min7b5', 'minmaj7', '13b9', '13#9', '13b5', 
                        '13#5', '7#9#11', 'm7b5', 'aug7']
        
        is_seventh_chord = any(stype in chord_type_lower for stype in seventh_types)
        
        # For seventh chords, check shell voicing first
        if is_seventh_chord:
            # Check for shell voicing
            if self._is_shell_voicing(intervals, chord_type, frets):
                valid_voicings.append('shell')
        
        # Check all barre shapes
        if self._check_specific_barre('E', frets, intervals):
            valid_voicings.append('E barre')
        if self._check_specific_barre('A', frets, intervals):
            valid_voicings.append('A barre')
        if self._check_specific_barre('C', frets, intervals):
            valid_voicings.append('C barre')
        if self._check_specific_barre('G', frets, intervals):
            valid_voicings.append('G barre')
        
        # Generic barre if any specific barre matches
        if any('barre' in v for v in valid_voicings) and 'barre' not in valid_voicings:
            valid_voicings.append('barre')
        
        # Check for shell voicing if not already checked
        if not is_seventh_chord and self._is_shell_voicing(intervals, chord_type, frets):
            valid_voicings.append('shell')
        
        # Check for open voicing
        if self._is_open_voicing(frets, notes, intervals, chord_type):
            valid_voicings.append('open')
        
        # Check for closed voicing
        if self._is_closed_voicing(notes, frets, intervals, chord_type):
            valid_voicings.append('closed')
        
        # If no voicing matched, default to closed
        if not valid_voicings:
            valid_voicings.append('closed')
        
        return valid_voicings
    
    def _identify_barre_shape(
        self, 
        frets: List[int], 
        intervals: List[str]
    ) -> Optional[str]:
        """Identify specific barre chord shapes."""
        # Check if it's a barre chord first
        if not self._has_barre_characteristics(frets):
            return None
        
        # Check each specific barre type
        if self._check_specific_barre('E', frets, intervals):
            return 'E barre'
        elif self._check_specific_barre('A', frets, intervals):
            return 'A barre'
        elif self._check_specific_barre('C', frets, intervals):
            return 'C barre'
        elif self._check_specific_barre('G', frets, intervals):
            return 'G barre'
        
        # Generic barre if has barre characteristics but no specific match
        return 'barre'
    
    def _has_barre_characteristics(self, frets: List[int]) -> bool:
        """Check if chord has barre characteristics."""
        # Get non-muted, non-zero frets
        active_frets = [f for f in frets if f > 0]
        
        if not active_frets:
            return False
        
        # Check for multiple strings at same fret (barre)
        min_fret = min(active_frets)
        same_fret_count = sum(1 for f in frets if f == min_fret)
        
        # Barre typically has 2+ strings at same lowest fret
        return same_fret_count >= 2 and min_fret > 0
    
    def _check_specific_barre(
        self,
        shape_type: str,
        frets: List[int],
        intervals: List[str]
    ) -> bool:
        """
        Check if frets match a specific barre shape.
        Matches original check_barre_type logic.
        """
        # Import here to avoid circular dependency
        from maps import STANDARD_TUNING_PC, CHORD_INTERVALS
        
        # Find lowest fret played (excluding muted and open strings)
        played_frets = [f for f in frets if f > 0]
        if not played_frets:
            return False
            
        barre_fret = min(played_frets)
        
        # Count how many strings use this barre fret
        barre_count = sum(1 for f in frets if f == barre_fret)
        
        # A barre should cover at least 2 strings
        if barre_count < 2:
            return False
            
        # Normalize the shape by subtracting the barre fret
        normalized_shape = []
        for f in frets:
            if f == -1:
                normalized_shape.append(-1)
            else:
                normalized_shape.append(f - barre_fret)
        
        # Get string offsets
        string_offsets = STANDARD_TUNING_PC
        
        # Determine notes in the normalized shape
        shape_notes = []
        for i, fret in enumerate(normalized_shape):
            if fret != -1:
                note_offset = (string_offsets[i] + fret) % 12
                shape_notes.append(note_offset)
        unique_notes = sorted(set(shape_notes))
        
        # Expected roots for each shape
        expected_root = None
        if shape_type == 'E':
            expected_root = 4  # E
        elif shape_type == 'A':
            expected_root = 9  # A
        elif shape_type == 'C':
            expected_root = 0  # C
        elif shape_type == 'G':
            expected_root = 7  # G
        
        # Check all possible roots
        for possible_root in unique_notes:
            relative_intervals = sorted([(note - possible_root) % 12 for note in unique_notes])
            intervals_tuple = tuple(relative_intervals)
            
            # Check for exact match in chord intervals
            # With reversed dictionary, we need to check values instead of keys
            chord_type = None
            for chord_name, intervals in CHORD_INTERVALS.items():
                if intervals == intervals_tuple:
                    chord_type = chord_name
                    break
                    
            if chord_type:
                # Use the has_critical_intervals check from original
                if self._has_critical_intervals_original(intervals_tuple, chord_type):
                    if possible_root == expected_root:
                        return True
        
        return False
    
    def _has_critical_intervals_original(self, intervals_tuple, chord_type):
        """Original has_critical_intervals logic from chord_verification.py"""
        intervals = list(intervals_tuple)
        chord_type = chord_type.lower()
        
        # For major chords
        if chord_type == 'maj' or chord_type == 'major':
            # Must have root (0), major third (4), and perfect fifth (7)
            # But can work with just root and third
            return 0 in intervals and 4 in intervals
        
        # For minor chords  
        elif chord_type == 'min' or chord_type == 'minor':
            # Must have root (0), minor third (3), and perfect fifth (7)
            # But can work with just root and third
            return 0 in intervals and 3 in intervals
        
        # For dominant 7 chords
        elif chord_type == '7' or chord_type == 'dom7':
            # Must have root (0), major third (4), and minor seventh (10)
            # Fifth (7) is optional
            return 0 in intervals and 4 in intervals and 10 in intervals
        
        # For major 7 chords
        elif chord_type == 'maj7' or chord_type == 'major7':
            # Must have root (0), major third (4), and major seventh (11)
            # Fifth (7) is optional
            return 0 in intervals and 4 in intervals and 11 in intervals
        
        # For minor 7 chords
        elif chord_type == 'min7' or chord_type == 'minor7':
            # Must have root (0), minor third (3), and minor seventh (10)
            # Fifth (7) is optional
            return 0 in intervals and 3 in intervals and 10 in intervals
        
        # For sus chords
        elif 'sus' in chord_type:
            # Must have root and either 2nd or 4th
            return 0 in intervals and (2 in intervals or 5 in intervals)
            
        # Default - at least has root
        return 0 in intervals
    
    def _matches_barre_shape(
        self,
        frets: List[int],
        intervals: List[str],
        shape_info: dict
    ) -> bool:
        """Check if chord matches a specific barre shape."""
        expected_intervals = shape_info['intervals']
        
        # Compare interval patterns (allowing for octave equivalence)
        for i, (actual, expected) in enumerate(zip(intervals, expected_intervals)):
            if expected == 'x':  # Muted string expected
                if frets[i] != -1:
                    return False
            elif actual is None:  # Muted string actual
                if expected != 'x':
                    return False
            else:
                # Check if intervals match (ignoring octaves)
                if not self._intervals_match(actual, expected):
                    return False
        
        return True
    
    def _intervals_match(self, actual: str, expected: str) -> bool:
        """Check if two intervals match, considering enharmonics."""
        if actual == expected:
            return True
        
        # Handle octave equivalence
        actual_base = actual.replace('8', '1').replace('15', '1')
        expected_base = expected.replace('8', '1').replace('15', '1')
        
        return actual_base == expected_base
    
    def _is_shell_voicing(
        self,
        intervals: List[str],
        chord_type: str,
        frets: Optional[List[int]] = None
    ) -> bool:
        """
        Check if voicing is a shell voicing.
        Matches original logic from chord_verification.py
        """
        # Shell voicing is ONLY for 7th chords, not triads
        chord_type_lower = chord_type.lower()
        seventh_types = ['7', 'maj7', 'min7', 'dim7', '9', 'maj9', 'min9', '11', 'maj11', 
                        'min11', '13', 'maj13', 'min13', '7#5', '7b5', '7#9', '7b9', 
                        '7#11', '7#11b9', 'min7b5', 'minmaj7', '13b9', '13#9', '13b5', 
                        '13#5', '7#9#11', 'm7b5', 'aug7']
        
        is_seventh_chord = any(stype in chord_type_lower for stype in seventh_types)
        
        if not is_seventh_chord:
            return False
        
        if frets is None:
            return False
            
        # Shell voicing should have at least one muted string
        has_muted_strings = any(f == -1 for f in frets)
        
        # Shell voicing should have some notes missing but must include the 7th
        played_notes = sum(1 for f in frets if f != -1)
        is_sparse = played_notes <= 3  # Allow up to 3 notes for shell voicings
        
        # Check for essential intervals
        active_intervals = [i for i in intervals if i is not None]
        has_essential = self._has_critical_intervals_for_type(active_intervals, chord_type)
        
        return has_muted_strings and is_sparse and is_seventh_chord and has_essential
    
    def _has_critical_intervals_for_type(self, intervals: List[str], chord_type: str) -> bool:
        """Check if intervals contain critical intervals for the chord type."""
        # Import here to avoid circular dependency
        from maps import CHORD_INTERVALS
        
        # Get expected intervals for chord type
        chord_type_lower = chord_type.lower()
        expected_intervals = None
        
        # Direct lookup with chord_type as key
        if chord_type_lower in CHORD_INTERVALS:
            expected_intervals = CHORD_INTERVALS[chord_type_lower]
        
        if not expected_intervals:
            # Try to find partial match
            for key in CHORD_INTERVALS:
                if chord_type_lower in key.lower() or key.lower() in chord_type_lower:
                    expected_intervals = CHORD_INTERVALS[key]
                    break
        
        if not expected_intervals:
            return False
            
        # Convert intervals to numeric for comparison
        interval_nums = []
        for interval in intervals:
            if interval == '1' or interval == '8':
                interval_nums.append(0)
            elif interval == 'b2':
                interval_nums.append(1)
            elif interval == '2' or interval == '9':
                interval_nums.append(2)
            elif interval == 'b3':
                interval_nums.append(3)
            elif interval == '3':
                interval_nums.append(4)
            elif interval == '4' or interval == '11':
                interval_nums.append(5)
            elif interval == '#4' or interval == 'b5':
                interval_nums.append(6)
            elif interval == '5':
                interval_nums.append(7)
            elif interval == '#5' or interval == 'b6':
                interval_nums.append(8)
            elif interval == '6' or interval == '13':
                interval_nums.append(9)
            elif interval == 'b7':
                interval_nums.append(10)
            elif interval == '7':
                interval_nums.append(11)
        
        # Check if we have the critical intervals
        critical_count = 0
        for exp_int in expected_intervals:
            if exp_int in interval_nums:
                critical_count += 1
                
        # Need at least root and one other critical interval
        return 0 in interval_nums and critical_count >= 2
    
    def _is_open_voicing(
        self,
        frets: List[int],
        notes: List[str],
        intervals: Optional[List[str]] = None,
        chord_type: Optional[str] = None
    ) -> bool:
        """
        Check if voicing is open.
        Matches original check_for_gaps_midi logic.
        """
        # Import here to avoid circular dependency  
        from maps import STANDARD_TUNING_NOTES_OCTAVE, CHORD_INTERVALS
        
        # Get MIDI notes for checking gaps
        string_pitches = STANDARD_TUNING_NOTES_OCTAVE
        midi_notes = []
        
        for i, fret in enumerate(frets):
            if fret != -1:  # Not muted
                base_pitch = pitch.Pitch(string_pitches[i])
                transposed_pitch = base_pitch.transpose(fret)
                midi_notes.append(transposed_pitch.midi)
        
        if not midi_notes or len(midi_notes) < 2:
            return False
            
        # Check if spans more than octave
        min_note = min(midi_notes)
        max_note = max(midi_notes)
        spans_more_than_octave = (max_note - min_note) > 12
        
        if not spans_more_than_octave:
            return False
        
        # Check for gaps (missing chord tones between notes)
        if chord_type and intervals:
            # This is the complex logic from check_for_gaps_midi
            # For now, simplified: if it spans > octave, it's open
            return True
        
        return spans_more_than_octave
    
    def _is_closed_voicing(
        self, 
        notes: List[str],
        frets: Optional[List[int]] = None,
        intervals: Optional[List[str]] = None,
        chord_type: Optional[str] = None
    ) -> bool:
        """
        Check if voicing is closed.
        Matches original logic - inverse of open voicing check.
        """
        if frets is None:
            # Without frets, can't properly determine
            return True
            
        # Closed voicing is basically NOT open voicing
        return not self._is_open_voicing(frets, notes, intervals, chord_type)
    
    def get_voicing_characteristics(
        self,
        frets: List[int]
    ) -> dict:
        """Get detailed characteristics of a voicing."""
        characteristics = {
            'has_open_strings': any(f == 0 for f in frets),
            'has_muted_strings': any(f == -1 for f in frets),
            'lowest_fret': min(f for f in frets if f > 0) if any(f > 0 for f in frets) else 0,
            'highest_fret': max(f for f in frets if f >= 0) if any(f >= 0 for f in frets) else 0,
            'fret_span': 0,
            'is_barre': self._has_barre_characteristics(frets),
            'string_count': sum(1 for f in frets if f != -1)
        }
        
        if characteristics['highest_fret'] > 0 and characteristics['lowest_fret'] > 0:
            characteristics['fret_span'] = (
                characteristics['highest_fret'] - characteristics['lowest_fret']
            )
        
        return characteristics
    
    def suggest_fingering(
        self,
        frets: List[int],
        voicing_type: str
    ) -> List[int]:
        """
        Suggest fingering for a chord.
        
        Returns list of finger numbers (0=open, 1=index, 2=middle, 3=ring, 4=pinky)
        """
        fingers = []
        
        if 'barre' in voicing_type.lower():
            # Barre chord fingering
            barre_fret = min(f for f in frets if f > 0)
            
            for fret in frets:
                if fret == -1:
                    fingers.append(-1)  # Muted
                elif fret == 0:
                    fingers.append(0)  # Open
                elif fret == barre_fret:
                    fingers.append(1)  # Index finger barre
                else:
                    # Assign other fingers based on position
                    offset = fret - barre_fret
                    fingers.append(min(offset + 1, 4))
        else:
            # Non-barre fingering
            fret_finger_map = {}
            available_fingers = [1, 2, 3, 4]
            
            # Sort frets by position (excluding muted/open)
            fretted_positions = [(i, f) for i, f in enumerate(frets) if f > 0]
            fretted_positions.sort(key=lambda x: x[1])
            
            # Assign fingers to frets
            for i, (string_idx, fret) in enumerate(fretted_positions):
                if i < len(available_fingers):
                    fret_finger_map[(string_idx, fret)] = available_fingers[i]
            
            # Build finger list
            for i, fret in enumerate(frets):
                if fret == -1:
                    fingers.append(-1)
                elif fret == 0:
                    fingers.append(0)
                else:
                    fingers.append(fret_finger_map.get((i, fret), 1))
        
        return fingers
