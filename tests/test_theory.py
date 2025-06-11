# test_theory.py
import unittest
from core.theory import TheoryCalculator 

class TestTheoryCalculatorIdentifyChord(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Initialize the TheoryCalculator once for all tests
        cls.calculator = TheoryCalculator()
    
    def test_identify_major_chord(self):
        """Test identification of a basic major chord."""
        notes = ['C', 'E', 'G']
        result = self.calculator.identify_chord(notes)
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'maj')
        self.assertEqual(result['quality'], 'major')

    def test_identify_minor_chord(self):
        """Test identification of a basic minor chord."""
        notes = ['A', 'C', 'E']
        result = self.calculator.identify_chord(notes)
        self.assertEqual(result['root'], 'A')
        self.assertEqual(result['type'], 'min')
        self.assertEqual(result['quality'], 'minor')
    
    def test_identify_diminished_chord(self):
        """Test a B diminished chord (B, D, F)."""
        result = self.calculator.identify_chord(['B', 'D', 'F'])
        self.assertEqual(result['root'], 'B')
        self.assertEqual(result['type'], 'dim')
        self.assertEqual(result['quality'], 'diminished')    
    
    def test_identify_augmented_chord(self):
        """Test a C augmented chord (C, E, G#)."""
        result = self.calculator.identify_chord(['C', 'E', 'G#'], lowest_tone='C')
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'aug')
        self.assertEqual(result['quality'], 'augmented')
    
    def test_identify_suspended_fourth(self):
        """Test a Dsus4 chord (D, G, A)."""
        result = self.calculator.identify_chord(['D', 'G', 'A'],lowest_tone='D')
        self.assertEqual(result['root'], 'D')
        self.assertEqual(result['type'], 'sus4')
    
    def test_identify_suspended_second(self):
        """Test a Dsus2 chord (D, E, A)."""
        result = self.calculator.identify_chord(['D', 'E', 'A'],lowest_tone='D')
        self.assertEqual(result['root'], 'D')
        self.assertEqual(result['type'], 'sus2')
    
    def test_identify_dominant_7th_chord(self):
        """Test identification of a dominant 7th chord."""
        notes = ['C', 'E', 'G', 'Bb']
        result = self.calculator.identify_chord(notes)
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], '7')
        self.assertEqual(result['quality'], 'dominant')

    def test_identify_major_seventh(self):
        """Test a Cmaj7 chord (C, E, G, B)."""
        result = self.calculator.identify_chord(['C', 'E', 'G', 'B'])
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'maj7')
        self.assertEqual(result['quality'], 'major')
    
    def test_identify_minor_seventh(self):
        """Test an Am7 chord (A, C, E, G)."""
        result = self.calculator.identify_chord(['A', 'C', 'E', 'G'])
        self.assertEqual(result['root'], 'A')
        self.assertEqual(result['type'], 'min7')
        self.assertEqual(result['quality'], 'minor')

    def test_identify_half_dim_seventh(self):
        """Test a half-diminished seventh chord (A, C, Eb, G)."""
        result = self.calculator.identify_chord(['A', 'C', 'Eb', 'G'])
        self.assertEqual(result['root'], 'A')
        self.assertEqual(result['type'], 'half-dim7')
        self.assertEqual(result['quality'], 'diminished')
    
    def test_identify_full_dim_seventh(self):
        """Test a fully diminished seventh chord (A, C, Eb, Gb)."""
        result = self.calculator.identify_chord(['A', 'C', 'Eb', 'Gb'],lowest_tone='A')
        self.assertEqual(result['root'], 'A')
        self.assertEqual(result['type'], 'dim7')
        self.assertEqual(result['quality'], 'diminished')
    
    def test_identify_sus_seventh(self):
        """Test a suspended seventh chord (D, G, A, C)."""
        result = self.calculator.identify_chord(['D', 'G', 'A', 'C'])
        self.assertEqual(result['root'], 'D')
        self.assertEqual(result['type'], 'sus7')

    def test_identify_aug_seventh(self):
        """Test an augmented seventh chord (C, E, G#, Bb)."""
        result = self.calculator.identify_chord(['C', 'E', 'G#', 'Bb'])
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'aug7')
        self.assertEqual(result['quality'], 'augmented')

    def test_identify_major_ninth(self):
        """Test a major ninth chord (C, E, G, B, D)."""
        result = self.calculator.identify_chord(['C', 'E', 'G', 'B', 'D'])
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'maj9')
        self.assertEqual(result['quality'], 'major')

    def test_identify_minor_eleventh(self):
        """Test a minor eleventh chord (A, C, E, G, B, D)."""
        result = self.calculator.identify_chord(['A', 'C', 'E', 'G', 'B', 'D'])
        self.assertEqual(result['root'], 'A')
        self.assertEqual(result['type'], 'min11')
        self.assertEqual(result['quality'], 'minor')
    
    def test_identify_dominant_thirteenth(self):
        """Test a dominant thirteenth chord (E, G#, B, D, F#, A, C#)."""
        result = self.calculator.identify_chord(['E', 'G#', 'B', 'D', 'F#', 'A', 'C#'],lowest_tone='E')
        self.assertEqual(result['root'], 'E')
        self.assertEqual(result['type'], '13')
        self.assertEqual(result['quality'], 'other')
    
    def test_identify_altered_chord(self):
        """Test an altered chord (E, G#, B, D, G)."""
        result = self.calculator.identify_chord(['E', 'G#', 'B', 'D', 'G'])
        self.assertEqual(result['root'], 'E')
        self.assertEqual(result['type'], '7#9')

    def test_identify_major_sixth(self):
        """Test a major sixth chord (C, E, G, A)."""
        result = self.calculator.identify_chord(['C', 'E', 'G', 'A'],lowest_tone='C')
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], '6')
        self.assertEqual(result['quality'], 'other')

    def test_identify_add_nine(self):
        """Test an add nine chord (C, E, G, D)."""
        result = self.calculator.identify_chord(['C', 'E', 'G', 'D'])
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'add9')
    
    def test_identify_with_expected_root(self):
        """Test that expected_root influences the result for ambiguous chords."""
        # Notes could be interpreted as C6 (C-E-G-A) or Amin7 (A-C-E-G), but with expected_root='C', it should prefer C6
        notes = ['C', 'E', 'G', 'A']
        result_with_root = self.calculator.identify_chord(notes, expected_root='C')
        self.assertEqual(result_with_root['root'], 'C')
        self.assertIn(result_with_root['type'], ['6', 'maj'])  # '6' for C6 or similar match
        
        # Without expected_root, it might choose differently based on score
        result_without_root = self.calculator.identify_chord(notes)
        self.assertIn(result_without_root['root'], ['C', 'A'])  # Depends on scoring, but test flexibility
    
    def test_identify_inversion(self):
        """Test chord identification for an inverted chord (should still find the best root)."""
        # E-G-C is C major in inversion; method should try E and G as roots but score C highest
        notes = ['E', 'G', 'C']
        result = self.calculator.identify_chord(notes)
        self.assertEqual(result['root'], 'C')  # Expects 'C' due to better interval match for 'maj'
        self.assertEqual(result['type'], 'maj')
        self.assertEqual(result['quality'], 'major')
    
    def test_identify_no_notes(self):
        """Test behavior with no valid notes (all muted or empty)."""
        notes = []  # Empty list
        result = self.calculator.identify_chord(notes)
        self.assertIsNone(result['root'])
        self.assertEqual(result['type'], 'unknown')
        self.assertEqual(result['quality'], 'unknown')
        
        notes_muted = [None, None, None]  # Muted strings
        result_muted = self.calculator.identify_chord(notes_muted)
        self.assertIsNone(result_muted['root'])
        self.assertEqual(result_muted['type'], 'unknown')
        self.assertEqual(result_muted['quality'], 'unknown')

    def test_identify_unknown_chord(self):
        """Test identification for an unrecognized set of intervals."""
        notes = ['C', 'D']  # Not matching any known chord_intervals
        result = self.calculator.identify_chord(notes)
        self.assertEqual(result['root'], 'C')  # Defaults to first note
        self.assertEqual(result['type'], 'unknown')
        self.assertEqual(result['quality'], 'unknown')

    def test_identify_with_duplicates_and_muted(self):
        """Test handling of duplicate notes and muted strings."""
        notes = ['C', 'E', 'G', None, 'C']  # Duplicates and muted
        result = self.calculator.identify_chord(notes)
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'maj')
        self.assertEqual(result['quality'], 'major')

    def test_identify_with_enharmonic_notes(self):
        """Test with enharmonic equivalents (e.g., G# = Ab)."""
        result = self.calculator.identify_chord(['C', 'E', 'Ab'], lowest_tone='C')  # C augmented with Ab instead of G#
        self.assertEqual(result['root'], 'C')
        self.assertEqual(result['type'], 'aug')
        self.assertEqual(result['quality'], 'augmented')

    def test_lowest_tone_enharmonic_equivalents(self):
        """Test that lowest tone analysis handles enharmonic equivalents correctly."""
        notes = ['C', 'E', 'G#']  # C augmented
        
        # Test with G# as lowest tone
        result_sharp = self.calculator.identify_chord(notes, lowest_tone='G#')
        
        # Test with Ab as lowest tone (enharmonic equivalent)
        result_flat = self.calculator.identify_chord(notes, lowest_tone='Ab')
        
        # Should get similar results since G# and Ab are enharmonic
        self.assertEqual(result_sharp['root'], 'G#')
        self.assertEqual(result_flat['root'], 'Ab')
        self.assertEqual(result_sharp['type'], result_flat['type'])
    
if __name__ == '__main__':
    unittest.main()