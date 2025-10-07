"""
Image generation for guitar chord charts.

This module creates visual representations of guitar chords
as PNG images from chord data.
"""

import os
import logging
from typing import Optional, Tuple, List, Dict
from PIL import Image, ImageDraw, ImageFont
from core.chord import Chord
from config import config

logger = logging.getLogger(__name__)


class ChordImageGenerator:
    """Generates chord chart images."""
    
    def __init__(self, custom_config: Optional[config.__class__] = None):
        """
        Initialize image generator.
        
        Args:
            custom_config: Optional custom configuration
        """
        self.config = custom_config or config
        
        # Pre-calculate dimensions
        self.margin = 40
        self.string_spacing = (self.config.image_width - 2 * self.margin) // 5
        self.fret_spacing = 50
        self.nut_y = 100
        
    def generate(
        self,
        chord: Chord,
        output_path: Optional[str] = None,
        show_intervals: bool = False
    ) -> str:
        """
        Generate chord chart image.
        
        Args:
            chord: Chord object
            output_path: Optional output path
            show_intervals: Whether to show intervals instead of notes
            
        Returns:
            Path to generated image
        """
        # frets are now required, so no need to check if they exist
        
        # Determine output path BEFORE reversing frets (so filename matches text file)
        if not output_path:
            from input_output.file_manager import FileManager
            fm = FileManager()
            output_path = fm.get_chord_filepath(chord, 'image')
        
        # Reverse the order of frets and notes for display (low E to high E)
        chord.frets.reverse()
        if chord.notes:
            chord.notes.reverse()
        
        # Ensure directory exists
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Create image
        img = Image.new('RGB', 
                       (self.config.image_width, self.config.image_height),
                       self.config.background_color)
        draw = ImageDraw.Draw(img)
        
        # Draw chord chart
        self._draw_title(draw, chord.name.title())
        self._draw_strings(draw, chord)
        self._draw_frets(draw, chord)
        self._draw_finger_positions(draw, chord)
        self._draw_labels(draw, chord, show_intervals)
        
        # Save image
        img.save(output_path, 'PNG')
        logger.info(f"Generated chord image: {output_path}")
        
        chord.image_file_path = output_path
        
        # Restore the original order of frets and notes
        chord.frets.reverse()
        if chord.notes:
            chord.notes.reverse()
            
        return output_path
    
    def _draw_title(self, draw: ImageDraw.Draw, title: str):
        """Draw chord title at top of image."""
        try:
            font = self._get_font(self.config.title_font_size)
        except:
            font = None
        
        # Center the title
        if font:
            bbox = draw.textbbox((0, 0), title, font=font)
            text_width = bbox[2] - bbox[0]
        else:
            text_width = len(title) * 8  # Rough estimate
        
        x = (self.config.image_width - text_width) // 2
        y = 20
        
        draw.text((x, y), title, fill=self.config.text_color, font=font)
    
    def _draw_strings(self, draw: ImageDraw.Draw, chord: Chord):
        """Draw guitar strings."""
        # Determine starting fret - use custom fret number if provided
        if chord.fret_number is not None:
            start_fret = chord.fret_number
        else:
            start_fret = self._get_starting_fret(chord)
        
        # Calculate how many frets to show based on finger positions
        num_frets_to_show = self._calculate_frets_to_show(chord, start_fret)
        
        for i in range(6):
            x = self.margin + i * self.string_spacing
            y1 = self.nut_y
            y2 = self.nut_y + num_frets_to_show * self.fret_spacing
            
            draw.line([(x, y1), (x, y2)], 
                     fill=self.config.line_color, 
                     width=1)
    
    def _draw_frets(self, draw: ImageDraw.Draw, chord: Chord):
        """Draw fret lines and numbers."""
        # Draw nut (thicker line)
        draw.line([(self.margin, self.nut_y), 
                  (self.margin + 5 * self.string_spacing, self.nut_y)],
                 fill=self.config.line_color,
                 width=3)
        
        # Determine starting fret - use custom fret number if provided
        if chord.fret_number is not None:
            start_fret = chord.fret_number
        else:
            start_fret = self._get_starting_fret(chord)
        
        # Calculate how many frets to show based on finger positions
        num_frets_to_show = self._calculate_frets_to_show(chord, start_fret)
        
        # Draw fret lines
        for i in range(1, num_frets_to_show + 1):
            y = self.nut_y + i * self.fret_spacing
            draw.line([(self.margin, y), 
                      (self.margin + 5 * self.string_spacing, y)],
                     fill=self.config.line_color,
                     width=1)
        
        # Draw fret numbers
        try:
            font = self._get_font(self.config.fret_font_size)
        except:
            font = None
        
        if start_fret > 1:
            # Show starting fret number
            # Position based on number of digits: x=13 for single digit, x=5 for double digit
            x_position = 5 if start_fret >= 10 else 13
            draw.text((x_position, self.nut_y + self.fret_spacing // 2 - 10),
                     str(start_fret),
                     fill=self.config.text_color,
                     font=font)
    
    def _draw_finger_positions(self, draw: ImageDraw.Draw, chord: Chord):
        """Draw finger positions on fretboard, with barre detection."""
        if chord.fret_number is not None:
            start_fret = chord.fret_number
        else:
            start_fret = self._get_starting_fret(chord)
        
        # First, detect barre frets
        barre_frets = self._detect_barre_frets(chord.frets)
        
        # Draw muted and open strings first
        for string_idx, fret in enumerate(chord.frets):
            x = self.margin + string_idx * self.string_spacing
            
            if fret == -1:  # Muted string
                self._draw_muted_string(draw, x, self.nut_y - 20)
            elif fret == 0:  # Open string
                self._draw_open_string(draw, x, self.nut_y - 20)
        
        # Draw barre frets as bars
        for barre_fret, string_indices in barre_frets.items():
            if len(string_indices) >= 2:
                display_fret = barre_fret - start_fret + 1 if start_fret > 1 else barre_fret
                if display_fret <= 0:
                    display_fret = 1
                
                y = self.nut_y + (display_fret - 0.5) * self.fret_spacing
                self._draw_barre(draw, string_indices, y)
        
        # Draw regular finger dots for non-barre frets
        for string_idx, fret in enumerate(chord.frets):
            if fret > 0:
                # Check if this position is part of a barre
                is_barre = any(string_idx in indices for indices in barre_frets.values())
                
                if not is_barre:
                    x = self.margin + string_idx * self.string_spacing
                    display_fret = fret - start_fret + 1 if start_fret > 1 else fret
                    if display_fret <= 0:
                        display_fret = 1
                    
                    y = self.nut_y + (display_fret - 0.5) * self.fret_spacing
                    self._draw_finger_dot(draw, x, y)
    
    def _draw_labels(
        self,
        draw: ImageDraw.Draw,
        chord: Chord,
        show_intervals: bool
    ):
        """Draw string labels (notes or intervals)."""
        try:
            font = self._get_font(self.config.string_font_size)
        except:
            font = None
        
        labels = chord.intervals if show_intervals else chord.notes
        
        # Determine starting fret and calculate frets to show
        if chord.fret_number is not None:
            start_fret = chord.fret_number
        else:
            start_fret = self._get_starting_fret(chord)
        
        num_frets_to_show = self._calculate_frets_to_show(chord, start_fret)
        y = self.nut_y + (num_frets_to_show + 1) * self.fret_spacing
        
        for i, label in enumerate(labels):
            if label:
                x = self.margin + i * self.string_spacing
                
                # Center text
                if font:
                    bbox = draw.textbbox((0, 0), label, font=font)
                    text_width = bbox[2] - bbox[0]
                else:
                    text_width = len(label) * 6
                
                draw.text((x - text_width // 2, y),
                         label,
                         fill=self.config.text_color,
                         font=font)
    
    def _draw_muted_string(self, draw: ImageDraw.Draw, x: int, y: int):
        """Draw X for muted string."""
        size = 8
        draw.line([(x - size, y - size), (x + size, y + size)],
                 fill=self.config.muted_color,
                 width=2)
        draw.line([(x - size, y + size), (x + size, y - size)],
                 fill=self.config.muted_color,
                 width=2)
    
    def _draw_open_string(self, draw: ImageDraw.Draw, x: int, y: int):
        """Draw O for open string."""
        radius = 8
        draw.ellipse([(x - radius, y - radius), 
                     (x + radius, y + radius)],
                    outline=self.config.line_color,
                    width=2)
    
    def _draw_finger_dot(self, draw: ImageDraw.Draw, x: int, y: int):
        """Draw finger position dot."""
        radius = 16
        draw.ellipse([(x - radius, y - radius), 
                     (x + radius, y + radius)],
                    fill=self.config.dot_color)
    
    def _detect_barre_frets(self, frets: List[int]) -> Dict[int, List[int]]:
        """Detect which frets form barres - only on the lowest fret of the chord."""
        barre_frets = {}
        
        # Find the lowest active fret
        active_frets = [f for f in frets if f > 0]
        if not active_frets:
            return barre_frets
        
        min_fret = min(active_frets)
        
        # Only check the lowest fret for barre
        string_indices = []
        for string_idx, fret in enumerate(frets):
            if fret == min_fret:
                string_indices.append(string_idx)
        
        # Check if it forms a valid barre (2+ strings, no muted in between)
        if len(string_indices) >= 2:
            # Check if strings are continuous (no muted strings in between)
            string_indices.sort()
            is_continuous = True
            
            for i in range(len(string_indices) - 1):
                start = string_indices[i]
                end = string_indices[i + 1]
                
                # Check if there's a muted string between them
                for check_idx in range(start + 1, end):
                    if frets[check_idx] == -1:
                        is_continuous = False
                        break
                
                if not is_continuous:
                    break
            
            if is_continuous:
                barre_frets[min_fret] = string_indices
        
        return barre_frets
    
    def _draw_barre(self, draw: ImageDraw.Draw, string_indices: List[int], y: int):
        """Draw a barre across multiple strings."""
        if len(string_indices) < 2:
            return
        
        # Get x positions of first and last strings in the barre
        x_start = self.margin + min(string_indices) * self.string_spacing
        x_end = self.margin + max(string_indices) * self.string_spacing
        
        # Draw rounded rectangle for barre
        height = 28  # Height of barre bar
        radius = 14  # Corner radius
        
        # Draw the barre as a rounded rectangle
        draw.rounded_rectangle(
            [(x_start - radius, y - height // 2), 
             (x_end + radius, y + height // 2)],
            radius=radius,
            fill=self.config.dot_color
        )
    
    def _get_starting_fret(self, chord: Chord) -> int:
        """Determine the starting fret for the diagram."""
        non_zero_frets = [f for f in chord.frets if f > 0]
        
        if not non_zero_frets:
            return 1
        
        min_fret = min(non_zero_frets)
        max_fret = max(non_zero_frets)
        
        # If all frets are within 1-3 and at least one open string, start at 1
        if max_fret <= 3 and any(f == 0 for f in non_zero_frets):
            return 1
        
        # Otherwise, start at the lowest fret
        return max(1, min_fret)
    
    def _calculate_frets_to_show(self, chord: Chord, start_fret: int) -> int:
        """Calculate how many frets to show based on finger positions."""
        non_zero_frets = [f for f in chord.frets if f > 0]
        
        if not non_zero_frets:
            return self.config.num_frets_to_show
        
        max_fret = max(non_zero_frets)
        
        # Calculate how many frets we need to show from start_fret to max_fret
        frets_needed = max_fret - start_fret + 1
        
        # Add some buffer (at least 1 fret after the highest position)
        frets_needed += 1
        
        # Use the maximum of configured frets or calculated frets needed
        return max(self.config.num_frets_to_show, frets_needed)
    
    def _get_font(self, size: int) -> Optional[ImageFont.FreeTypeFont]:
        """Get font object, with fallback to default."""
        # List of fonts to try in order of preference
        font_candidates = [
            self.config.font_family,
            "arial.ttf",
            "arial",
            "calibri.ttf", 
            "calibri",
            "verdana.ttf",
            "verdana",
            "tahoma.ttf",
            "tahoma"
        ]
        
        for font_name in font_candidates:
            try:
                return ImageFont.truetype(font_name, size)
            except (IOError, OSError):
                continue
        
        logger.warning(
            f"None of the preferred fonts found. "
            "Falling back to default font. "
            "Install fonts in your system for better results."
        )
        # Fallback to default font
        return ImageFont.load_default()
    
    def generate_batch(
        self,
        chords: List[Chord],
        output_dir: Optional[str] = None
    ) -> List[str]:
        """
        Generate multiple chord images.
        
        Args:
            chords: List of Chord objects
            output_dir: Optional output directory
            
        Returns:
            List of generated image paths
        """
        generated = []
        
        for chord in chords:
            try:
                path = self.generate(chord)
                generated.append(path)
            except Exception as e:
                logger.error(f"Failed to generate image for {chord}: {e}")
        
        logger.info(f"Generated {len(generated)} chord images")
        return generated
    
    def create_chord_sheet(
        self,
        chords: List[Chord],
        output_path: str,
        columns: int = 4,
        title: Optional[str] = None
    ):
        """
        Create a chord sheet with multiple chords.
        
        Args:
            chords: List of chords to include
            output_path: Output file path
            columns: Number of columns
            title: Optional sheet title
        """
        if not chords:
            raise ValueError("No chords provided")
        
        # Calculate dimensions
        chord_width = 200
        chord_height = 250
        padding = 20
        
        rows = (len(chords) + columns - 1) // columns
        sheet_width = columns * chord_width + (columns + 1) * padding
        sheet_height = rows * chord_height + (rows + 1) * padding
        
        if title:
            sheet_height += 60  # Space for title
        
        # Create sheet
        sheet = Image.new('RGB', (sheet_width, sheet_height), 'white')
        
        # Add title if provided
        if title:
            draw = ImageDraw.Draw(sheet)
            self._draw_title(draw, title)
        
        # Generate and place chord images
        for i, chord in enumerate(chords):
            row = i // columns
            col = i % columns
            
            # Generate chord image
            chord_img = self._generate_chord_thumbnail(chord, chord_width, chord_height)
            
            # Calculate position
            x = padding + col * (chord_width + padding)
            y = padding + row * (chord_height + padding)
            if title:
                y += 60
            
            # Paste chord image
            sheet.paste(chord_img, (x, y))
        
        # Save sheet
        sheet.save(output_path, 'PNG')
        logger.info(f"Created chord sheet: {output_path}")
    
    def _generate_chord_thumbnail(
        self,
        chord: Chord,
        width: int,
        height: int
    ) -> Image.Image:
        """Generate a small chord image for chord sheets."""
        # Temporarily change config
        original_width = self.config.image_width
        original_height = self.config.image_height
        
        self.config.image_width = width
        self.config.image_height = height
        
        # Recalculate dimensions
        self.margin = 20
        self.string_spacing = (width - 2 * self.margin) // 5
        self.fret_spacing = 30
        
        # Generate image in memory
        img = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Draw simplified chord
        self._draw_title(draw, chord.name)
        self._draw_strings(draw)
        self._draw_frets(draw, chord)
        self._draw_finger_positions(draw, chord)
        
        # Restore original config
        self.config.image_width = original_width
        self.config.image_height = original_height
        
        return img
