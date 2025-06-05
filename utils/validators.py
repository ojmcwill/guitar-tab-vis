"""
Validation utilities for chord data.

This module provides validation functions for all chord-related inputs.
"""

from typing import List, Optional, Set, Dict
import re


class ChordValidator:
    """Validates chord-related inputs."""
    
    def __init__(self):
        """Initialize validator with required data."""
        # Import maps lazily
        from maps import (
            ROOT_NOTES,
            VALID_CHORD_TYPES,
            VALID_VOICINGS
        )
        
        self.valid_roots = ROOT_NOTES
        self.valid_types = VALID_CHORD_TYPES
        self.valid_voicings = VALID_VOICINGS
    
    def validate_root(self, root: str) -> None:
        """
        Validate root note.
        
        Args:
            root: Root note to validate
            
        Raises:
            ValueError: If root is invalid
        """
        if not root:
            raise ValueError("Root note cannot be empty")
        
        # Check against valid roots (case-insensitive)
        root_lower = root.lower()
        valid_lower = {r.lower() for r in self.valid_roots}
        
        if root_lower not in valid_lower:
            raise ValueError(
                f"Invalid root note: '{root}'. "
                f"Must be one of: {sorted(self.valid_roots)}"
            )
    
    def validate_chord_type(self, chord_type: str) -> None:
        """
        Validate chord type.
        
        Args:
            chord_type: Chord type to validate
            
        Raises:
            ValueError: If chord type is invalid
        """
        if not chord_type:
            raise ValueError("Chord type cannot be empty")
        
        # Check against valid types (case-insensitive)
        type_lower = chord_type.lower()
        valid_lower = {t.lower() for t in self.valid_types}
        
        if type_lower not in valid_lower:
            # Check if it's a mapped type
            from maps import TYPE_MAP
            if chord_type not in TYPE_MAP.values():
                raise ValueError(
                    f"Invalid chord type: '{chord_type}'. "
                    f"Not recognized as a valid chord type."
                )
    
    def validate_voicing(self, voicing: str) -> None:
        """
        Validate voicing type.
        
        Args:
            voicing: Voicing to validate
            
        Raises:
            ValueError: If voicing is invalid
        """
        if not voicing:
            raise ValueError("Voicing cannot be empty")
        
        # Check against valid voicings (case-insensitive)
        voicing_lower = voicing.lower()
        valid_lower = {v.lower() for v in self.valid_voicings}
        
        if voicing_lower not in valid_lower:
            # Check if it's a mapped voicing
            from maps import VOICING_MAP
            if voicing not in VOICING_MAP.values():
                raise ValueError(
                    f"Invalid voicing: '{voicing}'. "
                    f"Must be one of: {sorted(self.valid_voicings)}"
                )
    
    def validate_bass(self, bass: Optional[str]) -> None:
        """
        Validate bass note.
        
        Args:
            bass: Bass note to validate
            
        Raises:
            ValueError: If bass is invalid
        """
        if bass is not None:
            self.validate_root(bass)  # Bass uses same validation as root
    
    def validate_frets(self, frets: List[int]) -> None:
        """
        Validate fret positions.
        
        Args:
            frets: List of fret positions
            
        Raises:
            ValueError: If frets are invalid
        """
        if not frets:
            raise ValueError("Frets list cannot be empty")
        
        if len(frets) != 6:
            raise ValueError(
                f"Expected 6 fret values (one per string), got {len(frets)}"
            )
        
        for i, fret in enumerate(frets):
            if fret < -1:
                raise ValueError(
                    f"Invalid fret value at position {i}: {fret}. "
                    f"Must be -1 (muted), 0 (open), or positive integer"
                )
            
            if fret > 24:  # Reasonable upper limit
                raise ValueError(
                    f"Fret value at position {i} is too high: {fret}. "
                    f"Maximum supported is 24"
                )
    
    def validate_filename(self, filename: str) -> Dict[str, str]:
        """
        Validate and parse chord filename.
        
        Args:
            filename: Filename to validate
            
        Returns:
            Parsed components
            
        Raises:
            ValueError: If filename format is invalid
        """
        # Remove extension if present
        if filename.endswith('.txt') or filename.endswith('.png'):
            filename = filename[:-4]
        
        # Check for voicing in parentheses
        voicing_match = re.search(r'\(([^)]+)\)', filename)
        if not voicing_match:
            raise ValueError(
                f"Invalid filename format: '{filename}'. "
                f"Must include voicing in parentheses, e.g., 'C maj (open).txt'"
            )
        
        voicing = voicing_match.group(1)
        chord_part = filename.replace(f" ({voicing})", "")
        
        # Check for slash chord
        bass = None
        if '/' in chord_part or '⁄' in chord_part:
            parts = re.split(r'[/⁄]', chord_part)
            if len(parts) != 2:
                raise ValueError(
                    f"Invalid slash chord format: '{chord_part}'. "
                    f"Expected format like 'C maj/G'"
                )
            chord_part = parts[0].strip()
            bass = parts[1].strip()
        
        # Parse root and type
        parts = chord_part.split(' ', 1)
        if len(parts) < 2:
            raise ValueError(
                f"Invalid chord format: '{chord_part}'. "
                f"Expected format like 'C maj'"
            )
        
        root = parts[0]
        chord_type = parts[1]
        
        # Validate all components
        self.validate_root(root)
        self.validate_chord_type(chord_type)
        self.validate_voicing(voicing)
        if bass:
            self.validate_bass(bass)
        
        return {
            'root': root,
            'type': chord_type,
            'voicing': voicing,
            'bass': bass
        }
    
    def validate_interval(self, interval: str) -> None:
        """
        Validate an interval notation.
        
        Args:
            interval: Interval to validate
            
        Raises:
            ValueError: If interval is invalid
        """
        valid_intervals = {
            '1', 'b2', '2', 'b3', '3', '4', '#4', 'b5', '5', '#5',
            'b6', '6', 'bb7', 'b7', '7', '8', 'b9', '9', '#9',
            'b11', '11', '#11', 'b13', '13'
        }
        
        if interval not in valid_intervals:
            raise ValueError(
                f"Invalid interval: '{interval}'. "
                f"Must be one of: {sorted(valid_intervals)}"
            )
    
    def validate_note_name(self, note: str) -> None:
        """
        Validate a note name.
        
        Args:
            note: Note name to validate
            
        Raises:
            ValueError: If note name is invalid
        """
        # Pattern for valid note names
        pattern = r'^[A-G][#b]?[0-9]?$'
        
        if not re.match(pattern, note):
            raise ValueError(
                f"Invalid note name: '{note}'. "
                f"Expected format like 'C', 'F#', 'Bb3'"
            )
