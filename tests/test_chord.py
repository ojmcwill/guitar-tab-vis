"""Tests for the Chord class."""

import pytest
from core.chord import Chord
from core.voicing import VoicingAnalyzer


class TestChord:
    """Test cases for Chord class."""
    
    def test_chord_creation(self):
        """Test basic chord creation."""
        chord = Chord(
            root='C',
            chord_type='maj',
            voicing='open',
            frets=[0, 1, 0, 2, 3, -1]
        )
        
        assert chord.root == 'C'
        assert chord.chord_type == 'maj'
        assert chord.voicing == 'open'
        assert chord.bass == 'C'
        assert len(chord.frets) == 6
    
    def test_slash_chord(self):
        """Test slash chord creation."""
        chord = Chord(
            root='C',
            chord_type='maj',
            voicing='open',
            bass='G',
            frets=[0, 1, 0, 2, 3, 3]
        )
        
        assert chord.is_slash_chord
        assert chord.bass == 'G'
        assert chord.name == 'C maj/G'
    
    def test_invalid_frets(self):
        """Test that invalid frets raise errors."""
        with pytest.raises(ValueError):
            Chord(
                root='C',
                chord_type='maj',
                voicing='open',
                frets=[0, 1, 0]  # Too few frets
            )
    
    def test_chord_properties(self):
        """Test chord property calculations."""
        chord = Chord(
            root='E',
            chord_type='min',
            voicing='open',
            frets=[0, 0, 0, 2, 2, 0]
        )
        
        assert chord.has_open_strings
        assert not chord.has_muted_strings
        assert chord.lowest_fret == 2
        assert chord.highest_fret == 2
        assert chord.fret_span == 0
    
    def test_barre_chord_detection(self):
        """Test barre chord detection."""
        chord = Chord(
            root='F',
            chord_type='maj',
            voicing='E barre',
            frets=[1, 1, 2, 3, 3, 1]
        )
        
        assert chord.is_barre_chord
        assert not chord.has_open_strings
    
    def test_chord_equality(self):
        """Test chord equality comparison."""
        chord1 = Chord(
            root='G',
            chord_type='maj',
            voicing='open',
            frets=[3, 2, 0, 0, 3, 3]
        )
        
        chord2 = Chord(
            root='G',
            chord_type='maj',
            voicing='open',
            frets=[3, 2, 0, 0, 3, 3]
        )
        
        chord3 = Chord(
            root='G',
            chord_type='min',
            voicing='open',
            frets=[3, 2, 0, 0, 3, 3]
        )
        
        assert chord1 == chord2
        assert chord1 != chord3
    
    def test_to_dict_from_dict(self):
        """Test dictionary conversion."""
        original = Chord(
            root='D',
            chord_type='maj7',
            voicing='closed',
            frets=[2, 2, 2, 0, -1, -1]
        )
        
        # Convert to dict and back
        chord_dict = original.to_dict()
        restored = Chord.from_dict(chord_dict)
        
        assert restored.root == original.root
        assert restored.chord_type == original.chord_type
        assert restored.voicing == original.voicing
        assert restored.frets == original.frets
