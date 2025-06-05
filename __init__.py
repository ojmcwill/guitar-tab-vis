"""
Guitar Tab Image Generator Package

A comprehensive tool for creating, managing, and verifying guitar chord charts.
"""

from core.chord import Chord
from core.chord_factory import ChordFactory
from input_output.file_manager import FileManager
from input_output.image_generator import ChordImageGenerator
from verification.chord_verifier import ChordVerifier
from config import Config

__version__ = "2.0.0"
__all__ = [
    "Chord",
    "ChordFactory", 
    "FileManager",
    "ChordImageGenerator",
    "ChordVerifier",
    "Config"
]
