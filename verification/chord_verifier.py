"""
Chord verification system.

This module verifies that chord files contain the correct musical content
based on their filenames and provides detailed feedback on any mismatches.
"""

import logging
from typing import Dict, List, Optional, Set, Tuple
from core.chord import Chord
from core.theory import TheoryCalculator
from core.voicing import VoicingAnalyzer
from core.chord_factory import ChordFactory

logger = logging.getLogger(__name__)


class ChordVerifier:
    """Verifies chord accuracy and consistency."""
    
    def __init__(self):
        """Initialize verifier with required components."""
        self.theory_calc = TheoryCalculator()
        self.voicing_analyzer = VoicingAnalyzer()
        self.chord_factory = ChordFactory()
    
    def verify_chord(
        self,
        chord: Chord,
        detailed: bool = True
    ) -> Dict[str, any]:
        """
        Verify a chord's properties match its name.
        
        Args:
            chord: Chord to verify
            detailed: Whether to include detailed analysis
            
        Returns:
            Verification results dictionary
        """
        results = {
            'valid': True,
            'chord': chord.name,
            'issues': [],
            'warnings': [],
            'analysis': {}
        }
        
        if not chord.frets:
            results['valid'] = False
            results['issues'].append("No fret positions available")
            return results
        
        # Verify root note
        root_result = self._verify_root(chord)
        if not root_result['match']:
            results['valid'] = False
            results['issues'].append(root_result['message'])
        
        # Verify chord type
        type_result = self._verify_chord_type(chord)
        if not type_result['match']:
            results['valid'] = False
            results['issues'].append(type_result['message'])
        elif type_result.get('warning'):
            results['warnings'].append(type_result['warning'])
        
        # Verify voicing
        voicing_result = self._verify_voicing(chord)
        if not voicing_result['match']:
            results['issues'].append(voicing_result['message'])
        elif voicing_result.get('warning'):
            results['warnings'].append(voicing_result['warning'])
        
        # Verify bass note (for slash chords)
        if chord.is_slash_chord:
            bass_result = self._verify_bass_note(chord)
            if not bass_result['match']:
                results['issues'].append(bass_result['message'])
        
        # Add detailed analysis if requested
        if detailed:
            results['analysis'] = self._get_detailed_analysis(chord)
        
        # Update validity based on issues
        results['valid'] = len(results['issues']) == 0
        
        return results
    
    def verify_file(self, filepath: str) -> Dict[str, any]:
        """
        Verify a chord file.
        
        Args:
            filepath: Path to chord file
            
        Returns:
            Verification results
        """
        try:
            # Create chord from file
            chord = self.chord_factory.create_from_file(filepath)
            
            # Verify the chord
            results = self.verify_chord(chord)
            results['file'] = filepath
            
            return results
            
        except Exception as e:
            return {
                'valid': False,
                'file': filepath,
                'issues': [f"Failed to read file: {str(e)}"],
                'warnings': [],
                'analysis': {}
            }
    
    def verify_directory(
        self,
        directory: str,
        recursive: bool = True
    ) -> List[Dict[str, any]]:
        """
        Verify all chord files in a directory.
        
        Args:
            directory: Directory path
            recursive: Whether to search subdirectories
            
        Returns:
            List of verification results
        """
        import os
        
        results = []
        
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith('.txt'):
                    filepath = os.path.join(root, file)
                    result = self.verify_file(filepath)
                    results.append(result)
            
            if not recursive:
                break
        
        # Summary statistics
        valid_count = sum(1 for r in results if r['valid'])
        total_count = len(results)
        
        logger.info(f"Verified {total_count} files: "
                   f"{valid_count} valid, {total_count - valid_count} with issues")
        
        return results
    
    def _verify_root(self, chord: Chord) -> Dict[str, any]:
        """Verify the root note matches the lowest note."""
        # Find the actual root (lowest note)
        actual_notes = [n for n in chord.notes if n is not None]
        
        if not actual_notes:
            return {
                'match': False,
                'message': "No notes found in chord"
            }
        
        # Check if expected root is present
        root_present = any(
            n.startswith(chord.root[0])  # Compare just letter, ignore accidentals for now
            for n in actual_notes
        )
        
        if not root_present:
            return {
                'match': False,
                'message': f"Expected root '{chord.root}' not found in chord notes"
            }
        
        return {'match': True}
    
    def _verify_chord_type(self, chord: Chord) -> Dict[str, any]:
        """Verify the chord type matches the intervals."""
        # Get expected intervals
        expected_intervals = self.theory_calc.get_chord_intervals(chord.chord_type)
        
        # Get actual intervals (non-None only)
        actual_intervals = {i for i in chord.intervals if i is not None}
        
        # Check for critical intervals
        has_critical = self.theory_calc.has_critical_intervals(
            chord.intervals,
            chord.chord_type
        )
        
        if not has_critical:
            # Try to identify what chord it actually is, using the lowest tone for better accuracy
            lowest_tone = self.theory_calc.get_lowest_tone(chord.notes, chord.frets)
            identified = self.theory_calc.identify_chord(chord.notes, chord.root, lowest_tone)
            
            return {
                'match': False,
                'message': f"Chord type mismatch: expected '{chord.chord_type}', "
                          f"but intervals suggest '{identified['type']}'"
            }
        
        # Check if we have extra intervals (extensions)
        extra_intervals = actual_intervals - expected_intervals
        if extra_intervals:
            return {
                'match': True,
                'warning': f"Chord has additional intervals: {extra_intervals}"
            }
        
        return {'match': True}
    
    def _verify_voicing(self, chord: Chord) -> Dict[str, any]:
        """Verify the voicing classification."""
        # Get all valid voicings for this chord
        valid_voicings = self.voicing_analyzer.get_all_valid_voicings(
            chord.frets,
            chord.notes,
            chord.intervals,
            chord.chord_type,
            chord.root
        )
        
        # Normalize for comparison
        expected = chord.voicing.lower()
        valid_lower = [v.lower() for v in valid_voicings]
        
        # Check if expected voicing is in the valid list
        if expected in valid_lower:
            return {'match': True}
        
        # Check for close matches (e.g., generic 'barre' vs specific 'E barre')
        if 'barre' in expected:
            # If expected is generic 'barre', any specific barre type is valid
            if expected == 'barre' and any('barre' in v for v in valid_lower):
                return {'match': True}
            # If expected is specific barre but we found a different barre type
            elif any('barre' in v for v in valid_lower):
                actual_barres = [v for v in valid_voicings if 'barre' in v.lower()]
                return {
                    'match': True,
                    'warning': f"Voicing is {actual_barres} but labeled as '{chord.voicing}'"
                }
        
        # No match found
        return {
            'match': False,
            'message': f"Voicing mismatch: expected '{chord.voicing}', "
                      f"valid voicings are: {valid_voicings}"
        }
    
    def _verify_bass_note(self, chord: Chord) -> Dict[str, any]:
        """Verify the bass note for slash chords."""
        # Find lowest sounding note
        lowest_note = None
        
        for i in range(5, -1, -1):  # Start from low E string
            if chord.frets[i] != -1 and chord.notes[i]:
                lowest_note = chord.notes[i]
                break
        
        if not lowest_note:
            return {
                'match': False,
                'message': "No bass note found"
            }
        
        # Compare with expected bass
        if not lowest_note.startswith(chord.bass[0]):
            return {
                'match': False,
                'message': f"Bass note mismatch: expected '{chord.bass}', "
                          f"found '{lowest_note}'"
            }
        
        return {'match': True}
    
    def _get_detailed_analysis(self, chord: Chord) -> Dict[str, any]:
        """Get detailed analysis of a chord."""
        # Get all valid voicings
        valid_voicings = self.voicing_analyzer.get_all_valid_voicings(
            chord.frets,
            chord.notes,
            chord.intervals,
            chord.chord_type,
            chord.root
        )
        
        analysis = {
            'notes': chord.notes,
            'intervals': chord.intervals,
            'valid_voicings': valid_voicings,
            'voicing_characteristics': self.voicing_analyzer.get_voicing_characteristics(
                chord.frets
            ),
            'suggested_fingering': self.voicing_analyzer.suggest_fingering(
                chord.frets,
                chord.voicing
            )
        }
        
        # Add chord identification with lowest tone information
        lowest_tone = self.theory_calc.get_lowest_tone(chord.notes, chord.frets)
        identification = self.theory_calc.identify_chord(chord.notes, chord.root, lowest_tone)
        analysis['identified_as'] = identification
        analysis['lowest_tone'] = lowest_tone
        
        # Add quality analysis
        analysis['has_all_chord_tones'] = self._check_completeness(chord)
        
        return analysis
    
    def _check_completeness(self, chord: Chord) -> bool:
        """Check if chord has all expected chord tones."""
        expected_intervals = self.theory_calc.get_chord_intervals(chord.chord_type)
        actual_intervals = {i for i in chord.intervals if i is not None}
        
        # For shell voicings, we don't need all intervals
        if chord.voicing.lower() == 'shell':
            # Just need root, 3rd, and 7th for shell voicings
            required = {'1', '3', 'b3', '7', 'b7'} & expected_intervals
            return len(required & actual_intervals) >= 2
        
        # For other voicings, check if we have most intervals
        missing = expected_intervals - actual_intervals
        return len(missing) <= 1  # Allow one missing interval
    
    def generate_report(
        self,
        results: List[Dict[str, any]],
        output_file: Optional[str] = None
    ) -> str:
        """
        Generate a verification report.
        
        Args:
            results: List of verification results
            output_file: Optional file to save report to
            
        Returns:
            Report content
        """
        lines = []
        lines.append("Chord Verification Report")
        lines.append("=" * 50)
        lines.append("")
        
        # Summary
        total = len(results)
        valid = sum(1 for r in results if r['valid'])
        invalid = total - valid
        
        lines.append(f"Total files checked: {total}")
        lines.append(f"Valid: {valid}")
        lines.append(f"With issues: {invalid}")
        lines.append("")
        
        # Details for files with issues
        if invalid > 0:
            lines.append("Files with issues:")
            lines.append("-" * 30)
            
            for result in results:
                if not result['valid']:
                    lines.append(f"\nFile: {result.get('file', 'Unknown')}")
                    lines.append(f"Chord: {result.get('chord', 'Unknown')}")
                    
                    if result['issues']:
                        lines.append("Issues:")
                        for issue in result['issues']:
                            lines.append(f"  - {issue}")
                    
                    if result['warnings']:
                        lines.append("Warnings:")
                        for warning in result['warnings']:
                            lines.append(f"  - {warning}")
        
        # Files with warnings only
        warning_only = [r for r in results if r['valid'] and r.get('warnings')]
        if warning_only:
            lines.append("\n\nFiles with warnings:")
            lines.append("-" * 30)
            
            for result in warning_only:
                lines.append(f"\nFile: {result.get('file', 'Unknown')}")
                lines.append(f"Chord: {result.get('chord', 'Unknown')}")
                
                for warning in result['warnings']:
                    lines.append(f"  - {warning}")
        
        report = '\n'.join(lines)
        
        # Save if requested
        if output_file:
            with open(output_file, 'w') as f:
                f.write(report)
            logger.info(f"Saved verification report to: {output_file}")
        
        return report
