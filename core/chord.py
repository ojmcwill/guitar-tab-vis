"""
Chord class representing a guitar chord with all its attributes.

This module provides the core Chord class which encapsulates all the data
and behavior related to a single guitar chord.
"""

from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass, field
import logging

logger = logging.getLogger(__name__)


@dataclass
class Chord:
    """
    A guitar chord with all its attributes.
    
    This class represents a single guitar chord including its musical properties
    (root, type, intervals) and guitar-specific properties (frets, voicing).
    """
    
    # Required attributes
    root: str
    chord_type: str
    voicing: str
    frets: List[int]
    
    # Optional attributes
    bass: Optional[str] = None
    notes: List[str] = field(default_factory=list)
    intervals: List[str] = field(default_factory=list)
    fret_number: Optional[int] = None
    
    # File paths
    text_file_path: Optional[str] = None
    image_file_path: Optional[str] = None
    
    # Metadata
    category: Optional[str] = None
    _is_verified: bool = False
    _cached_properties: Dict = field(default_factory=dict)
    
    def __post_init__(self):
        """Initialize derived attributes."""
        if not self.bass:
            self.bass = self.root
            
        # Validate frets (now required)
        if len(self.frets) != 6:
            raise ValueError(f"Frets must have 6 values, got {len(self.frets)}")
        if any(f < -1 for f in self.frets if f is not None):
            raise ValueError("Fret values must be -1 (muted), 0 (open), or positive")
    
    @property
    def name(self) -> str:
        """Get the full chord name."""
        if self.bass != self.root:
            return f"{self.root} {self.chord_type}/{self.bass}"
        return f"{self.root} {self.chord_type}"

    @property
    def fret_string(self) -> str:
        """Get the fret numbers as a string (low E to high E order)."""
        return ''.join('X-' if fret == -1 else str(fret)+'-' for fret in reversed(self.frets))[:-1]
    
    @property
    def filename_safe_name(self) -> str:
        """Get a filename-safe version of the chord name."""
        name = self.name
        fret_str = self.fret_string
        if '/' in name:
            name = name.replace('/', '⁄')  # Use unicode fraction slash
        return f"{name} ({self.voicing}) {fret_str}"
    
    @property
    def is_slash_chord(self) -> bool:
        """Check if this is a slash chord (bass note different from root)."""
        return self.bass != self.root
    
    @property
    def is_barre_chord(self) -> bool:
        """Check if this is a barre chord based on voicing."""
        return "barre" in self.voicing.lower()
    
    @property
    def has_open_strings(self) -> bool:
        """Check if the chord uses any open strings."""
        return any(f == 0 for f in self.frets)
    
    @property
    def has_muted_strings(self) -> bool:
        """Check if any strings are muted."""
        return any(f == -1 for f in self.frets)
    
    @property
    def lowest_fret(self) -> int:
        """Get the lowest non-zero fret position."""
        non_zero_frets = [f for f in self.frets if f > 0]
        return min(non_zero_frets) if non_zero_frets else 0
    
    @property
    def highest_fret(self) -> int:
        """Get the highest fret position."""
        non_muted_frets = [f for f in self.frets if f >= 0]
        return max(non_muted_frets) if non_muted_frets else 0
    
    @property
    def fret_span(self) -> int:
        """Get the span of frets used (excluding open strings)."""
        non_zero_frets = [f for f in self.frets if f > 0]
        if not non_zero_frets:
            return 0
        return max(non_zero_frets) - min(non_zero_frets)
    
    def get_string_note(self, string_index: int, octave: bool = False) -> Optional[str]:
        """
        Get the note played on a specific string.
        
        Args:
            string_index: Index of the string (0-5, where 0 is high E)
            octave: Whether to include octave information
            
        Returns:
            Note name or None if string is muted
        """
        if string_index < 0 or string_index >= len(self.frets):
            raise ValueError(f"String index must be between 0 and {len(self.frets)-1}")
            
        if string_index < len(self.notes):
            return self.notes[string_index]
        return None
    

    
    def to_dict(self) -> Dict:
        """Convert chord to dictionary representation."""
        return {
            'root': self.root,
            'type': self.chord_type,
            'voicing': self.voicing,
            'bass': self.bass,
            'frets': self.frets,
            'notes': self.notes,
            'intervals': self.intervals,
            'category': self.category,
            'name': self.name
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Chord':
        """Create a Chord from dictionary representation."""
        return cls(
            root=data['root'],
            chord_type=data['type'],
            voicing=data['voicing'],
            frets=data.get('frets', []),  # frets is required, but provide empty list as fallback
            bass=data.get('bass'),
            notes=data.get('notes', []),
            intervals=data.get('intervals', []),
            category=data.get('category')
        )
    
    def __str__(self) -> str:
        """String representation of the chord."""
        return f"{self.name} ({self.voicing})"
    
    def __repr__(self) -> str:
        """Developer-friendly representation."""
        return (f"Chord(root='{self.root}', type='{self.chord_type}', "
                f"voicing='{self.voicing}', bass='{self.bass}', "
                f"frets={self.frets})")
    
    def __eq__(self, other) -> bool:
        """Check equality with another chord."""
        if not isinstance(other, Chord):
            return False
        return (self.root == other.root and 
                self.chord_type == other.chord_type and
                self.voicing == other.voicing and
                self.bass == other.bass and
                self.frets == other.frets)
    
    def __hash__(self) -> int:
        """Make chord hashable for use in sets/dicts."""
        return hash((self.root, self.chord_type, self.voicing, 
                    self.bass, tuple(self.frets)))
