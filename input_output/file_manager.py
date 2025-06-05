"""
File management for chord files.

This module handles all file operations including reading, writing,
and organizing chord files in the directory structure.
"""

import os
import re
import logging
from typing import List, Optional, Dict, Tuple
from pathlib import Path
from core.chord import Chord
from config import config

logger = logging.getLogger(__name__)


class FileManager:
    """Manages file operations for chord files."""
    
    def __init__(self, base_text_dir: Optional[str] = None, base_image_dir: Optional[str] = None):
        """
        Initialize file manager with base directories.
        
        Args:
            base_text_dir: Base directory for text files
            base_image_dir: Base directory for image files
        """
        self.base_text_dir = base_text_dir or config.text_chord_dir
        self.base_image_dir = base_image_dir or config.image_chord_dir
        
        # Ensure directories exist
        os.makedirs(self.base_text_dir, exist_ok=True)
        os.makedirs(self.base_image_dir, exist_ok=True)
    
    def get_chord_directory(
        self,
        root: str,
        category: str,
        voicing: str,
        base_dir: str
    ) -> str:
        """
        Get the directory path for a chord.
        
        Args:
            root: Root note of the chord
            category: Chord category (Major, Minor, etc.)
            voicing: Voicing type
            base_dir: Base directory
            
        Returns:
            Full directory path
        """
        # Build path components
        path_parts = [base_dir, root, category]
        
        # Add voicing subdirectory
        if 'barre' in voicing.lower():
            path_parts.append(voicing)
        else:
            path_parts.append(voicing.lower())
        
        return os.path.join(*path_parts)
    
    def get_chord_filepath(
        self,
        chord: Chord,
        file_type: str = 'text'
    ) -> str:
        """
        Get the full file path for a chord.
        
        Args:
            chord: Chord object
            file_type: 'text' or 'image'
            
        Returns:
            Full file path
        """
        base_dir = self.base_text_dir if file_type == 'text' else self.base_image_dir
        directory = self.get_chord_directory(
            chord.root,
            chord.category,
            chord.voicing,
            base_dir
        )
        
        filename = chord.filename_safe_name
        extension = '.txt' if file_type == 'text' else '.png'
        
        return os.path.join(directory, f"{filename}{extension}")
    
    def save_chord_text(self, chord: Chord) -> str:
        """
        Save chord to text file.
        
        Args:
            chord: Chord object to save
            
        Returns:
            Path to saved file
        """
        if not chord.frets:
            raise ValueError("Cannot save chord without fret positions")
        
        filepath = self.get_chord_filepath(chord, 'text')
        directory = os.path.dirname(filepath)
        
        # Create directory if needed
        os.makedirs(directory, exist_ok=True)
        
        # Generate tab content
        content = self._generate_tab_content(chord)
        
        # Write file
        with open(filepath, 'w') as f:
            f.write(content)
        
        logger.info(f"Saved chord to: {filepath}")
        chord.text_file_path = filepath
        
        return filepath
    
    def read_chord_text(self, filepath: str) -> Tuple[List[int], str]:
        """
        Read chord from text file.
        
        Args:
            filepath: Path to chord file
            
        Returns:
            Tuple of (frets, full_content)
        """
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        with open(filepath, 'r') as f:
            content = f.read()
        
        # Extract frets from content
        frets = self._extract_frets_from_content(content)
        
        return frets, content
    
    def list_chords(
        self,
        root: Optional[str] = None,
        chord_type: Optional[str] = None,
        voicing: Optional[str] = None
    ) -> List[str]:
        """
        List chord files matching criteria.
        
        Args:
            root: Filter by root note
            chord_type: Filter by chord type
            voicing: Filter by voicing
            
        Returns:
            List of file paths
        """
        chord_files = []
        
        for dirpath, dirnames, filenames in os.walk(self.base_text_dir):
            for filename in filenames:
                if not filename.endswith('.txt'):
                    continue
                
                filepath = os.path.join(dirpath, filename)
                
                # Apply filters
                if root and root not in dirpath:
                    continue
                if chord_type and chord_type not in filename:
                    continue
                if voicing and voicing not in filename:
                    continue
                
                chord_files.append(filepath)
        
        return sorted(chord_files)
    
    def organize_files(self):
        """Reorganize files according to the standard directory structure."""
        misplaced_files = []
        
        for dirpath, dirnames, filenames in os.walk(self.base_text_dir):
            for filename in filenames:
                if not filename.endswith('.txt'):
                    continue
                
                old_path = os.path.join(dirpath, filename)
                
                try:
                    # Parse chord info from filename
                    chord_info = self._parse_filename(filename)
                    
                    # Determine correct path
                    # (Would need to create chord object to get category)
                    
                    # For now, just log misplaced files
                    logger.debug(f"Found chord file: {old_path}")
                    
                except Exception as e:
                    logger.warning(f"Could not parse file: {filename} - {e}")
                    misplaced_files.append(old_path)
        
        if misplaced_files:
            logger.info(f"Found {len(misplaced_files)} files that may need reorganization")
        
        return misplaced_files
    
    def _generate_tab_content(self, chord: Chord) -> str:
        """Generate tab file content for a chord."""
        lines = []
        
        # Title
        lines.append(f"{chord.name}")
        lines.append("")
        
        # String labels
        string_labels = "e B G D A E"
        lines.append(string_labels)
        
        # Separator
        lines.append("-" * len(string_labels))
        
        # Frets
        fret_line = []
        for fret in chord.frets:
            if fret == -1:
                fret_line.append('X')
            else:
                fret_line.append(str(fret))
        lines.append(' '.join(fret_line))
        
        # Add notes if available
        if chord.notes:
            lines.append("")
            lines.append("Notes:")
            note_line = []
            for note in chord.notes:
                note_line.append(note if note else 'X')
            lines.append(' '.join(note_line))
        
        # Add intervals if available
        if chord.intervals:
            lines.append("")
            lines.append("Intervals:")
            interval_line = []
            for interval in chord.intervals:
                interval_line.append(interval if interval else 'X')
            lines.append(' '.join(interval_line))
        
        return '\n'.join(lines)
    
    def _extract_frets_from_content(self, content: str) -> List[int]:
        """Extract fret positions from file content."""
        lines = content.strip().split('\n')
        
        # Look for the fret line
        for line in lines:
            # Skip empty lines and headers
            if not line.strip() or line.startswith('-'):
                continue
            
            # Check if line contains fret numbers
            parts = line.strip().split()
            if len(parts) == 6:
                try:
                    frets = []
                    for part in parts:
                        if part.upper() == 'X':
                            frets.append(-1)
                        else:
                            frets.append(int(part))
                    
                    # Validate fret values
                    if all(f >= -1 for f in frets):
                        return frets
                except ValueError:
                    continue
        
        raise ValueError("No valid fret line found in file")
    
    def _parse_filename(self, filename: str) -> Dict[str, str]:
        """Parse chord information from filename."""
        # Remove extension
        name_no_ext = filename.replace('.txt', '').replace('.png', '')
        
        # Extract voicing
        voicing_match = re.search(r'\(([^)]+)\)', name_no_ext)
        if not voicing_match:
            raise ValueError(f"No voicing found in filename: {filename}")
        
        voicing = voicing_match.group(1)
        chord_part = name_no_ext.replace(f" ({voicing})", "")
        
        # Check for slash chord
        bass = None
        if '/' in chord_part or '⁄' in chord_part:
            parts = re.split(r'[/⁄]', chord_part)
            chord_part = parts[0]
            bass = parts[1].strip()
        
        # Extract root and type
        parts = chord_part.strip().split(' ', 1)
        
        return {
            'root': parts[0] if parts else '',
            'type': parts[1] if len(parts) > 1 else '',
            'voicing': voicing,
            'bass': bass
        }
    
    def backup_files(self, backup_dir: str):
        """Create a backup of all chord files."""
        import shutil
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(backup_dir, f"chord_backup_{timestamp}")
        
        # Copy text files
        text_backup = os.path.join(backup_path, "text-chords")
        shutil.copytree(self.base_text_dir, text_backup)
        
        # Copy image files if they exist
        if os.path.exists(self.base_image_dir):
            image_backup = os.path.join(backup_path, "img-chords")
            shutil.copytree(self.base_image_dir, image_backup)
        
        logger.info(f"Backup created at: {backup_path}")
        return backup_path
