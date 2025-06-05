"""
General helper functions.

This module provides utility functions used throughout the application.
"""

import logging
import os
from typing import Dict, Optional, Tuple
import re


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    Set up logging configuration.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
        format_string: Optional custom format string
        
    Returns:
        Configured logger
    """
    if format_string is None:
        format_string = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Configure logging
    logging_config = {
        'level': getattr(logging, level.upper()),
        'format': format_string
    }
    
    if log_file:
        logging.basicConfig(filename=log_file, **logging_config)
    else:
        logging.basicConfig(**logging_config)
    
    return logging.getLogger('TabApp')


def parse_chord_string(chord_string: str) -> Dict[str, str]:
    """
    Parse a chord string into components.
    
    Args:
        chord_string: String like "C maj (open)" or "D min/F (A barre)"
        
    Returns:
        Dictionary with root, type, voicing, and bass
    """
    # Extract voicing if present
    voicing = None
    voicing_match = re.search(r'\(([^)]+)\)', chord_string)
    
    if voicing_match:
        voicing = voicing_match.group(1)
        chord_string = chord_string.replace(f" ({voicing})", "")
    
    # Check for slash chord
    bass = None
    if '/' in chord_string or '⁄' in chord_string:
        parts = re.split(r'[/⁄]', chord_string)
        chord_string = parts[0].strip()
        bass = parts[1].strip()
    
    # Split root and type
    parts = chord_string.strip().split(' ', 1)
    
    result = {
        'root': parts[0] if parts else '',
        'type': parts[1] if len(parts) > 1 else '',
        'voicing': voicing or '',
        'bass': bass
    }
    
    return result


def format_chord_name(
    root: str,
    chord_type: str,
    bass: Optional[str] = None,
    voicing: Optional[str] = None
) -> str:
    """
    Format chord components into a standard name.
    
    Args:
        root: Root note
        chord_type: Chord type
        bass: Optional bass note
        voicing: Optional voicing
        
    Returns:
        Formatted chord name
    """
    name = f"{root} {chord_type}"
    
    if bass and bass != root:
        name += f"⁄{bass}"  # Unicode fraction slash
    
    if voicing:
        name += f" ({voicing})"
    
    return name


def calculate_semitones(note1: str, note2: str) -> int:
    """
    Calculate semitones between two notes.
    
    Args:
        note1: First note
        note2: Second note
        
    Returns:
        Number of semitones (positive if note2 is higher)
    """
    # Note to semitone mapping
    note_values = {
        'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3,
        'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8,
        'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
    }
    
    # Extract note without octave
    note1_base = note1.rstrip('0123456789')
    note2_base = note2.rstrip('0123456789')
    
    if note1_base not in note_values or note2_base not in note_values:
        raise ValueError(f"Invalid notes: {note1}, {note2}")
    
    return note_values[note2_base] - note_values[note1_base]


def create_directory_structure(base_dir: str) -> None:
    """
    Create the standard directory structure for chord files.
    
    Args:
        base_dir: Base directory to create structure in
    """
    from maps import ROOT_NOTES
    
    # Define the structure
    categories = ['Major', 'Minor', 'Augmented', 'Diminished', 'maj7', 'min7', '7', 'dim', 'dim7']
    voicings = ['open', 'closed', 'shell', 'E barre', 'A barre', 'C barre', 'G barre']
    
    for root in ROOT_NOTES:
        for category in categories:
            for voicing in voicings:
                # Skip shell for non-7th chords
                if voicing == 'shell' and '7' not in category:
                    continue
                
                path = os.path.join(base_dir, root, category, voicing)
                os.makedirs(path, exist_ok=True)
    
    print(f"Created directory structure in: {base_dir}")


def find_duplicate_chords(directory: str) -> Dict[str, list]:
    """
    Find duplicate chord files in a directory.
    
    Args:
        directory: Directory to search
        
    Returns:
        Dictionary mapping chord names to list of file paths
    """
    duplicates = {}
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.txt'):
                filepath = os.path.join(root, file)
                
                # Parse chord name from filename
                chord_name = file.replace('.txt', '')
                
                if chord_name not in duplicates:
                    duplicates[chord_name] = []
                
                duplicates[chord_name].append(filepath)
    
    # Filter to only actual duplicates
    duplicates = {k: v for k, v in duplicates.items() if len(v) > 1}
    
    return duplicates


def batch_rename_files(
    directory: str,
    pattern: str,
    replacement: str,
    dry_run: bool = True
) -> list:
    """
    Batch rename files matching a pattern.
    
    Args:
        directory: Directory to process
        pattern: Regex pattern to match
        replacement: Replacement string
        dry_run: If True, only show what would be renamed
        
    Returns:
        List of renamed files
    """
    renamed = []
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if re.search(pattern, file):
                old_path = os.path.join(root, file)
                new_name = re.sub(pattern, replacement, file)
                new_path = os.path.join(root, new_name)
                
                if dry_run:
                    print(f"Would rename: {old_path} -> {new_path}")
                else:
                    os.rename(old_path, new_path)
                    print(f"Renamed: {old_path} -> {new_path}")
                
                renamed.append((old_path, new_path))
    
    return renamed


def validate_directory_structure(base_dir: str) -> Dict[str, list]:
    """
    Validate that directory structure follows the standard.
    
    Args:
        base_dir: Base directory to validate
        
    Returns:
        Dictionary of issues found
    """
    issues = {
        'missing_directories': [],
        'unexpected_files': [],
        'misplaced_files': []
    }
    
    # Expected structure would be validated here
    # This is a simplified version
    
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.txt'):
                # Check if file is in correct location based on its name
                filepath = os.path.join(root, file)
                
                try:
                    chord_info = parse_chord_string(file.replace('.txt', ''))
                    # Validation logic would go here
                except Exception as e:
                    issues['misplaced_files'].append(filepath)
    
    return issues
