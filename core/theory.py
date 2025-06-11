"""
Improved Music theory calculations for chord analysis.

This module handles all music theory related calculations including
note identification, interval calculation, and chord analysis with
improved support for partial chords and better chord recognition.
"""

from typing import List, Dict, Set, Optional, Tuple
import logging
from music21 import pitch, interval, note

logger = logging.getLogger(__name__)


class TheoryCalculator:
    """Improved chord analysis with better partial chord support."""
    
    # Critical intervals required for each chord type
    CRITICAL_INTERVALS = {
        'maj': {'3', '5'},      # Need 3rd and 5th
        'min': {'b3', '5'},     # Need b3rd and 5th  
        'dim': {'b3', 'b5'},    # Need b3rd and b5th
        'aug': {'3', '#5'},     # Need 3rd and #5th
        '7': {'3', 'b7'},       # Need 3rd and b7th
        'maj7': {'3', '7'},     # Need 3rd and 7th
        'min7': {'b3', 'b7'},   # Need b3rd and b7th
        'aug7': {'3', '#5', '7'},     # Need 3rd and #5th and 7th
        'dim7': {'b3', 'b5', 'bb7'},   # Need b3rd and b5th and bb7th
        'min7b5': {'b3', 'b5', 'b7'},   # Need b3rd and b5th and bb7th
        'minMaj7': {'b3', '7'},   # Need b3rd and 7th
        '9': {'3', '7', '9'},     # Need 3rd and 7th and 9th
        'maj9': {'3', '7', '9'},     # Need 3rd and 7th and 9th
        'min9': {'b3', '7', '9'},   # Need b3rd and 7th and 9th
        '11': {'3', 'b7', '11'},     # Need 3rd and 7th and 9th and 11th
        'maj11': {'3', '7', '11'},     # Need 3rd and 7th and 9th and 11th
        'min11': {'b3', 'b7', '11'},   # Need b3rd and b7th and 11th
        '13': {'3', 'b7', '13'},     # Need 3rd and b7th and 13th
        'maj13': {'3', '7', '13'},     # Need 3rd and 7th and 13th
        'min13': {'b3', '7', '13'},   # Need b3rd and 7th and 13th
        '6': {'3', '6'},     # Need 3rd and 6th
        '6/9': {'3', '6', '9'},     # Need 3rd and 6th and 9th
        '7b5': {'3', 'b5', 'b7'},   # Need 3rd and b5th and b7th
        '7#5': {'3', '#5', 'b7'},   # Need 3rd and #5th and 7th
        '7b9': {'3', 'b9', 'b7'},   # Need 3rd and b9th and b7th
        '7#9': {'3', '#9', 'b7'},   # Need 3rd and #9th and 7th
        '7#11': {'3', '#11', 'b7'},   # Need 3rd and #11th and 7th
        '7b13': {'3', 'b13', 'b7'},   # Need 3rd and b13th and b7th
        '7b9#11': {'3', 'b9', '#11', 'b7'},   # Need 3rd and b9th and #11th and b7th
        '7#9#11': {'3', '#9', '#11', 'b7'},   # Need 3rd and #9th and #11th and 7th
        '9#11': {'3', '#9', '11', 'b7'},   # Need 3rd and #9th and 11th and 7th
        '9b13': {'3', 'b9', '13', 'b7'},   # Need 3rd and b9th and 13th and 7th
        '9#11b13': {'3', '9', '#11', 'b13', 'b7'},   # Need 3rd and #9th and 11th and 13th and 7th
        '11b9': {'3', '11', 'b9', 'b7'},   # Need 3rd and b11th and 9th and 7th
        '11#9': {'3', '11', '#9', 'b7'},   # Need 3rd and #11th and 9th and 7th
        '11b13': {'3', '11', 'b13', 'b7'},   # Need 3rd and b11th and 13th and 7th
        '13b9': {'3', '13', 'b9', 'b7'},   # Need 3rd and b13th and 9th and 7th
        '13#9': {'3', '13', '#9', 'b7'},   # Need 3rd and #13th and 9th and 7th
        '13#11': {'3', '13', '#11', 'b7'},   # Need 3rd and #13th and 11th and 7th
        '13#9#11': {'3', '13', '#9', '#11', 'b7'},   # Need 3rd and #13th and 9th and #11th and 7th
        '13b9#11': {'3', '13', 'b9', '#11', 'b7'},   # Need 3rd and b13th and 9th and #11th and 7th
    }
    
    def __init__(self):
        """Initialize with required mappings."""
        # Import maps lazily to avoid circular imports
        from maps import (
            CHORD_INTERVALS,
            NOTE_TO_NUM,
            NUM_TO_NOTE,
            STANDARD_TUNING_NOTES_OCTAVE
        )
        
        self.chord_intervals_semitones = CHORD_INTERVALS
        self.note_to_num = NOTE_TO_NUM
        self.num_to_note = NUM_TO_NOTE
        self.tuning = STANDARD_TUNING_NOTES_OCTAVE
        
        # Convert semitone intervals to interval names for consistency
        self.chord_intervals = self._convert_intervals_to_names()
        
        # Create a reverse lookup for chord matching
        self.chord_priorities = self._create_chord_priorities()
    
    def _convert_intervals_to_names(self) -> Dict[str, List[str]]:
        """Convert semitone intervals to interval names."""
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
        
        converted = {}
        for chord_type, semitones in self.chord_intervals_semitones.items():
            intervals = []
            for semitone in semitones:
                interval_name = semitone_to_interval.get(semitone % 12)
                if interval_name:
                    intervals.append(interval_name)
            converted[chord_type] = intervals
        
        return converted
    
    def _create_chord_priorities(self) -> Dict[str, int]:
        """Create priority rankings for chord types."""
        # Higher numbers = higher priority for common chords
        priorities = {
            # Basic triads (highest priority)
            'maj': 100,
            'min': 100,
            'dim': 90,
            'aug': 85,
            'power': 80,
            
            # Suspended chords
            'sus2': 85,
            'sus4': 85,
            
            # 7th chords
            '7': 95,
            'maj7': 95,
            'min7': 95,
            'dim7': 80,
            'min7b5': 80,
            'aug7': 75,
            'sus7': 75,
            'minMaj7': 70,
            
            # 6th chords
            '6': 85,
            '6/9': 75,
            
            # Extended chords (lower priority)
            '9': 70,
            'maj9': 70,
            'min9': 70,
            '11': 65,
            'maj11': 65,
            'min11': 65,
            '13': 60,
            'maj13': 60,
            'min13': 60,
            
            # Add chords
            'add9': 75,
            'add11': 70,
            'add13': 70,
            
            # Altered chords (lowest priority for basic identification)
            '7b5': 50,
            '7#5': 50,
            '7b9': 45,
            '7#9': 45,
            '7#11': 40,
            '7b13': 40,
        }
        
        # Default priority for unlisted chords
        for chord_type in self.chord_intervals.keys():
            if chord_type not in priorities:
                priorities[chord_type] = 30
        
        return priorities
    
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
    
    def identify_chord(
        self, 
        notes: List[str], 
        expected_root: Optional[str] = None,
        lowest_tone: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Improved chord identification that handles partial chords better.
        
        Args:
            notes: List of note names
            expected_root: Expected root note (optional)
            lowest_tone: The lowest sounding note in the chord (helps with bass note identification)
            
        Returns:
            Dictionary with root, type, and quality
        """
        # Get unique non-None notes
        unique_notes = list({n for n in notes if n is not None})
        
        if not unique_notes:
            return {'root': None, 'type': 'unknown', 'quality': 'unknown'}
        
        if len(unique_notes) == 1:
            # Single note - likely a root or octave
            return {
                'root': unique_notes[0], 
                'type': 'single_note', 
                'quality': 'unison'
            }
        
        # Try each note as potential root
        candidates = []
        
        for potential_root in unique_notes:
            intervals = self.calculate_intervals(notes, potential_root)
            interval_set = {i for i in intervals if i is not None}
            
            # Score against all known chord types
            for chord_type, expected_intervals in self.chord_intervals.items():
                expected_set = set(expected_intervals)
                
                # Calculate various scoring metrics
                score_data = self._calculate_chord_score(
                    interval_set, expected_set, chord_type, 
                    potential_root, expected_root, lowest_tone
                )
                
                if score_data['total_score'] > 0:
                    candidates.append({
                        'root': potential_root,
                        'type': chord_type,
                        'quality': self._get_chord_quality(chord_type),
                        'intervals': list(interval_set),
                        'expected_intervals': list(expected_set),
                        'score': score_data['total_score'],
                        'match_details': score_data
                    })
        
        if not candidates:
            return {
                'root': unique_notes[0], 
                'type': 'unknown', 
                'quality': 'unknown'
            }
        
        # Sort by score (descending)
        candidates.sort(key=lambda x: x['score'], reverse=True)
        
        # Additional filtering for better results
        best_candidates = self._filter_best_candidates(candidates)
        # Get the best match
        best = best_candidates[0]

        if len(best_candidates) >= 2:
            # Catch ambiguous sus2 and sus4 chords using lowest tone
            if (best_candidates[0]['type'] == 'sus2' and best_candidates[1]['type'] == 'sus4') or \
                (best_candidates[0]['type'] == 'sus4' and best_candidates[1]['type'] == 'sus2'):
                if lowest_tone:
                    if lowest_tone == best_candidates[0]['root']:
                        best = [best_candidates[0]]
                    elif lowest_tone == best_candidates[1]['root']:
                        best = [best_candidates[1]]

        if len(best_candidates) >= 3:
            # Catch ambiguous augmented chords using lowest tone
            if (best_candidates[0]['type'] == 'aug' and best_candidates[1]['type'] == 'aug' and \
                best_candidates[2]['type'] == 'aug'):
                if lowest_tone:
                    if lowest_tone == best_candidates[0]['root']:
                        best = [best_candidates[0]]
                    elif lowest_tone == best_candidates[1]['root']:
                        best = [best_candidates[1]]
                    elif lowest_tone == best_candidates[2]['root']:
                        best = [best_candidates[2]]

        if len(best_candidates) >= 2:
            # Catch ambiguous 6 and min7 chords using lowest tone
            if (best_candidates[0]['type'] == '6' and best_candidates[1]['type'] == 'min7') or \
                (best_candidates[0]['type'] == 'min7' and best_candidates[1]['type'] == '6'):
                if lowest_tone:
                    if lowest_tone == best_candidates[0]['root']:
                        best = [best_candidates[0]]
                    elif lowest_tone == best_candidates[1]['root']:
                        best = [best_candidates[1]]

        # Catch ambiguous upper extension chords using lowest tone
        if len(best_candidates) >= 4:
            if '13' in [c['type'] for c in best_candidates[0:4]]:
                if lowest_tone:
                    if lowest_tone == best_candidates[0]['root']:
                        best = [best_candidates[0]]
                    elif lowest_tone == best_candidates[1]['root']:
                        best = [best_candidates[1]]
                    elif lowest_tone == best_candidates[2]['root']:
                        best = [best_candidates[2]]
                    elif lowest_tone == best_candidates[3]['root']:
                        best = [best_candidates[3]]
            if '11' in [c['type'] for c in best_candidates[0:4]]:
                if lowest_tone:
                    if lowest_tone == best_candidates[0]['root']:
                        best = [best_candidates[0]]
                    elif lowest_tone == best_candidates[1]['root']:
                        best = [best_candidates[1]]
                    elif lowest_tone == best_candidates[2]['root']:
                        best = [best_candidates[2]]
                    elif lowest_tone == best_candidates[3]['root']:
                        best = [best_candidates[3]]
        
        return {
            'root': best['root'],
            'type': best['type'],
            'quality': best['quality'],
            'intervals': best['intervals'],
            'score': best['score']
        }
    
    def _calculate_chord_score(
        self, 
        actual_intervals: Set[str], 
        expected_intervals: Set[str],
        chord_type: str,
        potential_root: str,
        expected_root: Optional[str],
        lowest_tone: Optional[str] = None
    ) -> Dict[str, float]:
        """Calculate a comprehensive score for chord matching."""
        
        # Basic overlap scoring
        common = actual_intervals & expected_intervals
        extra = actual_intervals - expected_intervals
        missing = expected_intervals - actual_intervals
        
        # Base score from intersection
        if len(expected_intervals) == 0:
            overlap_score = 0
        else:
            overlap_score = len(common) / len(expected_intervals)
        
        # Penalty for missing critical intervals
        critical_missing_penalty = self._get_missing_penalty(missing, chord_type)
        
        # Penalty for extra intervals (less severe)
        extra_penalty = len(extra) * 0.1
        
        # Bonus for complete matches
        completeness_bonus = 0.3 if missing == set() else 0
        
        # Bonus for expected root
        root_bonus = 0.2 if expected_root and potential_root == expected_root else 0
        
        # Priority bonus based on chord type
        priority_bonus = self.chord_priorities.get(chord_type, 30) / 1000
        
        # Special handling for partial chords
        partial_chord_bonus = self._get_partial_chord_bonus(
            actual_intervals, expected_intervals, chord_type
        )
        
        # Calculate total score
        total_score = (
            overlap_score + 
            completeness_bonus + 
            root_bonus + 
            priority_bonus + 
            partial_chord_bonus - 
            critical_missing_penalty - 
            extra_penalty
        )
        
        return {
            'overlap_score': overlap_score,
            'completeness_bonus': completeness_bonus,
            'root_bonus': root_bonus,
            'priority_bonus': priority_bonus,
            'partial_chord_bonus': partial_chord_bonus,
            'critical_missing_penalty': critical_missing_penalty,
            'extra_penalty': extra_penalty,
            'total_score': max(0, total_score),  # Don't allow negative scores
            'common_intervals': list(common),
            'missing_intervals': list(missing),
            'extra_intervals': list(extra)
        }
    
    def _get_missing_penalty(self, missing: Set[str], chord_type: str) -> float:
        """Calculate penalty for missing intervals based on their importance."""
        penalty = 0
        
        # Get critical intervals for this chord type
        chord_critical = self.CRITICAL_INTERVALS.get(chord_type, set())
        
        for interval in missing:
            if interval in chord_critical:
                penalty += 0.5  # Heavy penalty for missing critical intervals
            elif interval == '1':
                penalty += 0.2  # Medium penalty for missing root
            elif interval in {'5', 'b5', '#5'}:
                penalty += 0.1  # Light penalty for missing fifths
            else:
                penalty += 0.2  # Standard penalty for other intervals
        
        return penalty
    
    def _get_partial_chord_bonus(
        self, 
        actual: Set[str], 
        expected: Set[str], 
        chord_type: str
    ) -> float:
        """Give bonus for valid partial chords."""
        # If we have a subset of a larger chord, give a bonus
        if actual.issubset(expected) and len(actual) >= 2:
            # More bonus for having essential intervals
            if '1' in actual:  # Has root
                if chord_type in ['maj', 'min'] and len(actual) >= 2:
                    return 0.2  # Good partial triad
                elif len(actual) >= 3:
                    return 0.25  # Good partial extended chord
            return 0.1  # Basic partial chord bonus
        
        return 0
    
    def _are_enharmonic_equivalent(self, note1: str, note2: str) -> bool:
        """
        Check if two notes are enharmonic equivalents.
        
        Args:
            note1: First note name
            note2: Second note name
            
        Returns:
            True if notes are enharmonic equivalents
        """
        if note1 == note2:
            return True
        
        # Map notes to semitone values
        note_to_semitone = {
            'C': 0, 'C#': 1, 'Db': 1, 
            'D': 2, 'D#': 3, 'Eb': 3,
            'E': 4, 
            'F': 5, 'F#': 6, 'Gb': 6, 
            'G': 7, 'G#': 8, 'Ab': 8,
            'A': 9, 'A#': 10, 'Bb': 10, 
            'B': 11
        }
        
        # Get semitone values and compare
        semitone1 = note_to_semitone.get(note1)
        semitone2 = note_to_semitone.get(note2)
        
        return semitone1 is not None and semitone2 is not None and semitone1 == semitone2
    
    def _filter_best_candidates(self, candidates: List[Dict]) -> List[Dict]:
        """Filter and rank the best chord candidates."""
        if not candidates:
            return []
        
        # Group by score ranges
        best_score = candidates[0]['score']
        
        # Keep candidates within 10% of the best score
        threshold = best_score * 0.9
        good_candidates = [c for c in candidates if c['score'] >= threshold]
        
        # If we have multiple similar scores, prefer simpler chords
        if len(good_candidates) > 1:
            # Sort by chord complexity (fewer intervals = simpler)
            good_candidates.sort(
                key=lambda x: (
                    -x['score'],  # Higher score first
                    len(x['expected_intervals']),  # Simpler chord (fewer intervals)
                    -self.chord_priorities.get(x['type'], 0)  # Higher priority chord type
                )
            )
        
        return good_candidates[:4]  # Return top 3 candidates
    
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
        
        chord_type_lower = chord_type.lower()
        
        # Find matching critical intervals
        for chord_key, required in self.CRITICAL_INTERVALS.items():
            if chord_key in chord_type_lower:
                # Check if we have the required critical intervals
                missing = required - actual
                if len(missing) == 0:
                    return True
                # Allow for some flexibility - if we're missing only one critical interval
                # but have the root and at least 2 intervals total
                if len(missing) <= 1 and '1' in actual and len(actual) >= 2:
                    return True
        
        # Default check: root and at least one other chord tone
        return '1' in actual and len(actual) >= 2
    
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
        elif chord_type_lower == 'single_note':
            return 'unison'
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
    
    def get_lowest_tone(self, notes: List[str], frets: List[int]) -> Optional[str]:
        """
        Get the lowest sounding note in the chord.
        
        Guitar strings are ordered from high E (index 0) to low E (index 5),
        so we search from the lowest string (index 5) upward to find the 
        lowest sounding note that isn't muted.
        
        Args:
            notes: List of note names for each string
            frets: List of fret positions for each string
        
        Returns:
            The lowest sounding note name, or None if all strings are muted
        """
        if not notes or not frets:
            return None
            
        current_lowest_note = None
        # Search from low E string (index 5) to high E string (index 0)
        for string_index in range(5, -1, -1):
            # Check if string is not muted and has a note
            if (frets[string_index] != -1 and 
                notes[string_index] is not None and
                (current_lowest_note is None or 
                pitch.Pitch(self.tuning[string_index]).transpose(frets[string_index]) < current_lowest_note)):
                    current_lowest_note = pitch.Pitch(self.tuning[string_index]).transpose(frets[string_index])
                
        return current_lowest_note.name
