"""
Configuration module for Guitar Tab Image Generator

Centralizes all configuration settings and provides easy access to them.
"""

import os
from typing import Dict, List, Tuple
from dataclasses import dataclass, field


@dataclass
class Config:
    """Application configuration settings."""
    
    # Directory settings
    text_chord_dir: str = "text-chords"
    image_chord_dir: str = "img-chords"
    
    # Image settings
    image_width: int = 300
    image_height: int = 400
    background_color: str = "white"
    line_color: str = "black"
    text_color: str = "black"
    dot_color: str = "black"
    muted_color: str = "red"
    
    # Font settings
    title_font_size: int = 32
    fret_font_size: int = 24
    string_font_size: int = 16
    font_family: str = "arial"
    
    # Guitar settings
    num_strings: int = 6
    num_frets_to_show: int = 5
    standard_tuning: List[str] = field(default_factory=lambda: ['E', 'A', 'D', 'G', 'B', 'E'])
    
    # Validation settings
    verify_on_create: bool = True
    strict_validation: bool = False
    
    # Logging settings
    log_level: str = "INFO"
    log_file: str = "tabapp.log"
    
    def __post_init__(self):
        """Create directories if they don't exist."""
        os.makedirs(self.text_chord_dir, exist_ok=True)
        os.makedirs(self.image_chord_dir, exist_ok=True)
    
    @classmethod
    def from_file(cls, config_file: str) -> 'Config':
        """Load configuration from a file."""
        import json
        
        if os.path.exists(config_file):
            with open(config_file, 'r') as f:
                config_data = json.load(f)
                return cls(**config_data)
        return cls()
    
    def save(self, config_file: str):
        """Save configuration to a file."""
        import json
        
        with open(config_file, 'w') as f:
            json.dump(self.__dict__, f, indent=2)


# Global configuration instance
config = Config()
