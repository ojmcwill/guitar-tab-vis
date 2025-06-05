"""Tests for validators."""

import pytest
from utils.validators import ChordValidator


class TestChordValidator:
    """Test cases for ChordValidator."""
    
    def setup_method(self):
        """Set up test validator."""
        self.validator = ChordValidator()
    
    def test_validate_root_valid(self):
        """Test valid root notes."""
        valid_roots = ['C', 'D', 'E', 'F', 'G', 'A', 'B', 
                      'C#', 'Db', 'F#', 'Bb']
        
        for root in valid_roots:
            self.validator.validate_root(root)  # Should not raise
    
    def test_validate_root_invalid(self):
        """Test invalid root notes."""
        with pytest.raises(ValueError):
            self.validator.validate_root('H')
        
        with pytest.raises(ValueError):
            self.validator.validate_root('')
        
        with pytest.raises(ValueError):
            self.validator.validate_root('C##')
    
    def test_validate_chord_type(self):
        """Test chord type validation."""
        valid_types = ['maj', 'min', '7', 'maj7', 'min7']
        
        for chord_type in valid_types:
            self.validator.validate_chord_type(chord_type)
        
        # Empty type should raise
        with pytest.raises(ValueError):
            self.validator.validate_chord_type('')
    
    def test_validate_voicing(self):
        """Test voicing validation."""
        valid_voicings = ['open', 'closed', 'shell', 
                         'E barre', 'A barre', 'C barre', 'G barre']
        
        for voicing in valid_voicings:
            self.validator.validate_voicing(voicing)
    
    def test_validate_frets(self):
        """Test fret validation."""
        # Valid frets
        self.validator.validate_frets([0, 1, 2, 3, 4, 5])
        self.validator.validate_frets([-1, 0, 0, 2, 2, 0])
        
        # Invalid: wrong count
        with pytest.raises(ValueError):
            self.validator.validate_frets([0, 1, 2])
        
        # Invalid: negative fret
        with pytest.raises(ValueError):
            self.validator.validate_frets([0, 1, -2, 3, 4, 5])
        
        # Invalid: too high fret
        with pytest.raises(ValueError):
            self.validator.validate_frets([0, 1, 2, 3, 4, 30])
    
    def test_validate_filename(self):
        """Test filename validation."""
        # Valid filenames
        result = self.validator.validate_filename('C maj (open).txt')
        assert result['root'] == 'C'
        assert result['type'] == 'maj'
        assert result['voicing'] == 'open'
        assert result['bass'] is None
        
        # Slash chord
        result = self.validator.validate_filename('D min/F (A barre).txt')
        assert result['root'] == 'D'
        assert result['type'] == 'min'
        assert result['voicing'] == 'A barre'
        assert result['bass'] == 'F'
        
        # Invalid: no voicing
        with pytest.raises(ValueError):
            self.validator.validate_filename('C maj.txt')
        
        # Invalid: no chord type
        with pytest.raises(ValueError):
            self.validator.validate_filename('C (open).txt')
