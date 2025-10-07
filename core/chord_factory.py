"""
Factory for creating Chord objects with validation and standardization.

This module provides a factory pattern implementation for creating chords,
ensuring consistent validation and standardization of chord attributes.
"""

from typing import List, Optional, Dict
import logging
import re
from core.chord import Chord
from core.theory import TheoryCalculator
from core.voicing import VoicingAnalyzer
from utils.validators import ChordValidator
from utils.standardizers import ChordStandardizer

logger = logging.getLogger(__name__)


class ChordFactory:
    """Factory class for creating and managing Chord objects."""
    
    def __init__(self):
        """Initialize the factory with required components."""
        self.validator = ChordValidator()
        self.standardizer = ChordStandardizer()
        self.theory_calc = TheoryCalculator()
        self.voicing_analyzer = VoicingAnalyzer()
    
    def create_chord(
        self,
        root: str,
        chord_type: str,
        voicing: str,
        frets: Optional[List[int]] = None,
        bass: Optional[str] = None,
        fret_number: Optional[int] = None,
        verify: bool = True
    ) -> Chord:
        """
        Create a new Chord object with validation and standardization.
        
        Args:
            root: Root note of the chord
            chord_type: Type of chord (e.g., 'maj', 'min7')
            voicing: Voicing type (e.g., 'open', 'E barre')
            frets: List of fret positions (optional)
            bass: Bass note for slash chords (optional)
            fret_number: Custom fret number to display (optional)
            verify: Whether to verify the chord properties
            
        Returns:
            A new Chord object
            
        Raises:
            ValueError: If any validation fails
        """
        # Validate inputs
        self.validator.validate_root(root)
        self.validator.validate_bass(bass) if bass else None
        
        # Standardize inputs
        std_type = self.standardizer.standardize_chord_type(chord_type)
        std_voicing = self.standardizer.standardize_voicing(voicing)
        
        # Validate standardized values
        self.validator.validate_chord_type(std_type)
        self.validator.validate_voicing(std_voicing)
        
        if frets:
            self.validator.validate_frets(frets)
        
        # Create the chord
        chord = Chord(
            root=root,
            chord_type=std_type,
            voicing=std_voicing,
            bass=bass,
            frets=frets or [],
            fret_number=fret_number
        )
        
        # Calculate derived properties if frets are provided
        if frets:
            self._calculate_chord_properties(chord)
            
            if verify:
                self._verify_chord(chord)
        
        # Set category
        chord.category = self._determine_category(chord)
        
        logger.info(f"Created chord: {chord}")
        return chord
    
    def create_from_file(self, file_path: str) -> Chord:
        """
        Create a Chord object from a tab file.
        
        Args:
            file_path: Path to the tab file
            
        Returns:
            A new Chord object
            
        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is invalid
        """
        import os
        
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not file_path.endswith('.txt'):
            raise ValueError(f"Invalid file type. Expected .txt, got: {file_path}")
        
        # Parse filename
        chord_info = self._parse_filename(file_path)
        
        # Read frets from file
        frets = self._read_frets_from_file(file_path)
        
        # Create chord
        chord = self.create_chord(
            root=chord_info['root'],
            chord_type=chord_info['type'],
            voicing=chord_info['voicing'],
            bass=chord_info.get('bass'),
            frets=frets,
            verify=True
        )
        
        chord.text_file_path = file_path
        
        return chord
    
    def _calculate_chord_properties(self, chord: Chord):
        """Calculate notes and intervals for a chord."""
        # Calculate notes from frets
        chord.notes = self.theory_calc.calculate_notes_from_frets(
            chord.frets,
            chord.root
        )
        
        # Calculate intervals
        chord.intervals = self.theory_calc.calculate_intervals(
            chord.notes,
            chord.root
        )
        
        logger.debug(f"Calculated properties for {chord.name}: "
                    f"notes={chord.notes}, intervals={chord.intervals}")
    
    def _verify_chord(self, chord: Chord):
        """Verify that the chord's properties match its name."""
        # Get expected intervals for chord type
        expected_intervals = self.theory_calc.get_chord_intervals(chord.chord_type)
        
        # Check if actual intervals match expected
        if not self.theory_calc.has_critical_intervals(
            chord.intervals,
            chord.chord_type
        ):
            logger.warning(f"Chord {chord.name} may not have all critical intervals. "
                         f"Expected: {expected_intervals}, Actual: {chord.intervals}")
        
        # Verify voicing
        voicing_type = self.voicing_analyzer.analyze_voicing(
            chord.frets,
            chord.notes,
            chord.intervals,
            chord.chord_type
        )

        #print(f"Voicing type: {voicing_type}")
        #print(f"Chord voicing: {chord.voicing}")
        if voicing_type.lower() != chord.voicing.lower():
            logger.warning(f"Voicing mismatch for {chord.name}. "
                         f"Expected: {chord.voicing}, Detected: {voicing_type}")
        
        chord._is_verified = True
    
    def _determine_category(self, chord: Chord) -> str:
        """Determine the category of a chord (Major, Minor, etc.)."""
        type_lower = chord.chord_type.lower()
        
        # Check extensions map first
        from maps import EXTENSION_MAP
        for category, types in EXTENSION_MAP.items():
            if type_lower in [t.lower() for t in types]:
                return category
        
        # Default categorization
        if 'min' in type_lower:
            return 'Minor'
        elif 'maj' in type_lower or type_lower == 'maj':
            return 'Major'
        elif 'dim' in type_lower:
            return 'dim7' if '7' in type_lower else 'dim'
        elif type_lower in ['7', 'dom7']:
            return '7'
        elif 'aug' in type_lower:
            return 'Augmented'
        else:
            return 'Other'
    
    def _parse_filename(self, file_path: str) -> Dict[str, str]:
        """Parse chord information from filename."""
        import os
        
        filename = os.path.basename(file_path)
        filename_no_ext = filename.replace('.txt', '')
        
        # Extract voicing from parentheses
        voicing_match = re.search(r'\(([^)]+)\)', filename_no_ext)
        if not voicing_match:
            raise ValueError(f"No voicing found in filename: {filename}")
        
        voicing = voicing_match.group(1)
        chord_part = filename_no_ext.replace(f" ({voicing})", "")
        
        # Check for slash chord
        bass = None
        if '/' in chord_part or '⁄' in chord_part:
            parts = re.split(r'[/⁄]', chord_part)
            if len(parts) == 2:
                chord_part = parts[0]
                bass = parts[1].strip()
        
        # Extract root and type
        parts = chord_part.strip().split(' ', 1)
        if len(parts) < 2:
            raise ValueError(f"Invalid chord format in filename: {filename}")
        
        root = parts[0]
        chord_type = parts[1]
        
        return {
            'root': root,
            'type': chord_type,
            'voicing': voicing,
            'bass': bass
        }
    
    def _read_frets_from_file(self, file_path: str) -> List[int]:
        """Read fret positions from a tab file."""
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        # Find the fret line (contains digits and dashes)
        fret_line = None
        for line in lines:
            line = line.strip()
            if re.match(r'^[0-9\-X]+$', line.replace(' ', '')):
                fret_line = line
                break
        
        if not fret_line:
            raise ValueError(f"No valid fret line found in {file_path}")
        
        # Parse frets
        frets = []
        for char in fret_line.split():
            if char == '-' or char.upper() == 'X':
                frets.append(-1)
            else:
                try:
                    frets.append(int(char))
                except ValueError:
                    raise ValueError(f"Invalid fret value: {char}")
        
        if len(frets) != 6:
            raise ValueError(f"Expected 6 fret values, got {len(frets)}")
        
        return frets
