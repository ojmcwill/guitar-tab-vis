"""
Standardization utilities for chord data.

This module provides functions to standardize chord inputs to consistent formats.
"""

from typing import Dict, Optional
import logging

logger = logging.getLogger(__name__)


class ChordStandardizer:
    """Standardizes chord-related inputs to consistent formats."""
    
    def __init__(self):
        """Initialize standardizer with mapping data."""
        # Import maps lazily
        from maps import TYPE_MAP, VOICING_MAP
        
        self.type_map = TYPE_MAP
        self.voicing_map = VOICING_MAP
    
    def standardize_chord_type(self, chord_type: str) -> str:
        """
        Standardize chord type to consistent format.
        
        Args:
            chord_type: Original chord type
            
        Returns:
            Standardized chord type
        """
        if not chord_type:
            return chord_type
        
        # First check if it's already standardized
        if chord_type in self.type_map.values():
            return chord_type
        
        # Try direct mapping
        if chord_type in self.type_map:
            return self.type_map[chord_type]
        
        # Try case-insensitive mapping
        chord_type_lower = chord_type.lower()
        for key, value in self.type_map.items():
            if key.lower() == chord_type_lower:
                return value
        
        # Special cases
        if chord_type_lower == 'major':
            return 'maj'
        elif chord_type_lower == 'minor':
            return 'min'
        elif chord_type_lower in ['dominant7', 'dom7']:
            return '7'
        
        # If no mapping found, return original
        logger.warning(f"No standardization found for chord type: {chord_type}")
        return chord_type
    
    def standardize_voicing(self, voicing: str) -> str:
        """
        Standardize voicing to consistent format.
        
        Args:
            voicing: Original voicing
            
        Returns:
            Standardized voicing
        """
        if not voicing:
            return voicing
        
        # First check if it's already standardized
        if voicing in self.voicing_map.values():
            return voicing
        
        # Try direct mapping
        if voicing in self.voicing_map:
            return self.voicing_map[voicing]
        
        # Try case-insensitive mapping
        voicing_lower = voicing.lower()
        for key, value in self.voicing_map.items():
            if key.lower() == voicing_lower:
                return value
        
        # Handle variations
        if 'barre' in voicing_lower:
            # Extract barre type
            if 'e' in voicing_lower:
                return 'E barre'
            elif 'a' in voicing_lower:
                return 'A barre'
            elif 'c' in voicing_lower:
                return 'C barre'
            elif 'g' in voicing_lower:
                return 'G barre'
            else:
                return 'barre'
        
        # If no mapping found, return original
        logger.warning(f"No standardization found for voicing: {voicing}")
        return voicing
    
    def standardize_root(self, root: str) -> str:
        """
        Standardize root note format.
        
        Args:
            root: Original root note
            
        Returns:
            Standardized root note
        """
        if not root:
            return root
        
        # Ensure first letter is uppercase
        standardized = root[0].upper() + root[1:]
        
        # Standardize accidentals
        standardized = standardized.replace('♯', '#').replace('♭', 'b')
        
        return standardized
    
    def standardize_filename(self, filename: str) -> str:
        """
        Standardize a chord filename.
        
        Args:
            filename: Original filename
            
        Returns:
            Standardized filename
        """
        import re
        
        # Parse filename components
        has_extension = filename.endswith('.txt') or filename.endswith('.png')
        extension = ''
        if has_extension:
            extension = filename[-4:]
            filename = filename[:-4]
        
        # Extract voicing
        voicing_match = re.search(r'\(([^)]+)\)', filename)
        if not voicing_match:
            return filename + extension
        
        voicing = voicing_match.group(1)
        chord_part = filename.replace(f" ({voicing})", "")
        
        # Standardize voicing
        std_voicing = self.standardize_voicing(voicing)
        
        # Check for slash chord
        if '/' in chord_part:
            # Use regular slash
            chord_part = chord_part.replace('/', '⁄')  # Unicode fraction slash
        
        # Parse and standardize chord components
        parts = chord_part.split(' ', 1)
        if len(parts) >= 2:
            root = self.standardize_root(parts[0])
            chord_type = self.standardize_chord_type(parts[1])
            chord_part = f"{root} {chord_type}"
        
        # Reconstruct filename
        return f"{chord_part} ({std_voicing}){extension}"
    
    def standardize_interval(self, interval: str) -> str:
        """
        Standardize interval notation.
        
        Args:
            interval: Original interval
            
        Returns:
            Standardized interval
        """
        if not interval:
            return interval
        
        # Common variations
        interval_map = {
            'minor2': 'b2',
            'major2': '2',
            'minor3': 'b3',
            'major3': '3',
            'perfect4': '4',
            'augmented4': '#4',
            'diminished5': 'b5',
            'perfect5': '5',
            'augmented5': '#5',
            'minor6': 'b6',
            'major6': '6',
            'diminished7': 'bb7',
            'minor7': 'b7',
            'major7': '7',
            'octave': '8',
            'root': '1'
        }
        
        interval_lower = interval.lower()
        if interval_lower in interval_map:
            return interval_map[interval_lower]
        
        return interval
    
    def standardize_all(self, data: Dict[str, str]) -> Dict[str, str]:
        """
        Standardize all chord data in a dictionary.
        
        Args:
            data: Dictionary with chord data
            
        Returns:
            Dictionary with standardized data
        """
        standardized = {}
        
        if 'root' in data:
            standardized['root'] = self.standardize_root(data['root'])
        
        if 'type' in data:
            standardized['type'] = self.standardize_chord_type(data['type'])
        
        if 'voicing' in data:
            standardized['voicing'] = self.standardize_voicing(data['voicing'])
        
        if 'bass' in data and data['bass']:
            standardized['bass'] = self.standardize_root(data['bass'])
        
        # Copy any other fields
        for key, value in data.items():
            if key not in standardized:
                standardized[key] = value
        
        return standardized
