import unittest
from core.voicing import VoicingAnalyzer

class ChordVoicingTests(unittest.TestCase):
    def setUp(self):
        self.analyzer = VoicingAnalyzer()

    def test_closed_voicing(self):
        frets = [9, 10, 11, 12, -1, -1]
        notes = ['C#', 'A', 'F#', 'D']
        intervals = ['7', '5', '3', '1']
        chord_type = 'maj7'
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('closed', voicings)

    def test_closed_voicing_2(self):
        frets = [-1,-1,3,4,5,-1]
        notes = ['A#', 'F#', 'D']
        intervals = ['#5', '3', '1']
        chord_type = 'aug'
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('closed', voicings)

    def test_closed_voicing_3(self):
        frets = [-1,-1,3,4,6,-1]
        notes = ['Bb', 'Gb', 'Eb']
        intervals = ['5', 'b3', '1']
        chord_type = 'min'
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('closed', voicings)

    def test_open_voicing(self):
        frets = [-1, 6, 6, 6, -1, 6]
        notes = ['F','Db','Ab','Bb']  
        intervals = ['5','b3','b7','1']  
        chord_type = 'min7'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('open', voicings)

    def test_shell_voicing(self):
        frets = [-1, -1, 6, 6, -1, 5]
        notes = ['C#','G#','A']  
        intervals = ['3','7','1']  
        chord_type = 'maj7'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('shell', voicings)

    def test_shell_voicing_2(self):
        frets = [-1, -1, 6, 5, -1, -1]
        notes = ['C#','G']  
        intervals = ['3','b7']  
        chord_type = '7'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('shell', voicings)

    def test_shell_voicing_3(self):
        frets = [-1, 6, 6, 5, -1, -1]
        notes = ['C#','G#','F']  
        intervals = ['3','b7','b13']  
        chord_type = '7b13'
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('shell', voicings)

    def test_e_barre_voicing(self):
        frets = [5, 5, 6, 7, 7, 5]
        notes = ['A','C#','E']  
        intervals = ['1','3','5']  
        chord_type = 'maj'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('E barre', voicings)

    def test_e_barre_voicing_2(self):
        frets = [5, 5, 6, 6, 7, 5]
        notes = ['A','C#','E','G#']  
        intervals = ['1','3','5','7']  
        chord_type = 'maj7'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('E barre', voicings)

    def test_a_barre_voicing(self):
        frets = [3, 5, 4, 5, 3, -1]
        notes = ['C','E','G','B']  
        intervals = ['1','3','5','7']  
        chord_type = 'maj7'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('A barre', voicings)

    def test_a_barre_voicing_2(self):
        frets = [8, 9, 10, 10, 8, -1]
        notes = ['F','Ab','C']  
        intervals = ['1','b3','5']  
        chord_type = 'min'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('A barre', voicings)

    def test_c_barre_voicing(self):
        frets = [5, 6, 5, 7, 8, -1]
        notes = ['F','A','C']  
        intervals = ['1','3','5']  
        chord_type = 'maj'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('C barre', voicings)

    def test_c_barre_voicing_2(self):
        frets = [5, 5, 5, 7, 8, -1]
        notes = ['F','A','C','E']  
        intervals = ['1','3','5','7']  
        chord_type = 'maj7'
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('C barre', voicings)

    def test_g_barre_voicing(self):
        frets = [6, 5, 5, 5, 7, 8]
        notes = ['G','B','D','F#']  
        intervals = ['1','3','5','b7']  
        chord_type = '7'  
        voicings = self.analyzer.get_all_valid_voicings(frets, notes, intervals, chord_type)
        self.assertIn('G barre', voicings)

    def test_has_barre_characteristics(self):
        self.assertFalse(self.analyzer._has_barre_characteristics([5, -1, -1, 5, -1, 5]))

    def test_has_barre_characteristics(self):
        self.assertFalse(self.analyzer._has_barre_characteristics([5, -1, 5, -1, 5, -1]))

    def test_has_barre_characteristics_2(self):
        self.assertTrue(self.analyzer._has_barre_characteristics([5, 5, 5, 5, 5, 5]))

    def test_has_barre_characteristics_3(self):
        self.assertTrue(self.analyzer._has_barre_characteristics([5, -1, 5, 5, 5, 5]))

    def test_has_barre_characteristics_4(self):
        self.assertTrue(self.analyzer._has_barre_characteristics([5, 5, -1, 5, 5, 5]))

    def test_has_barre_characteristics_5(self):
        self.assertTrue(self.analyzer._has_barre_characteristics([5, 5, 5, -1, 5, 5]))

    def test_has_barre_characteristics_6(self):
        self.assertTrue(self.analyzer._has_barre_characteristics([5, -1, 5, 5, -1, 5]))

if __name__ == '__main__':
    unittest.main()

