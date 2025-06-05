#!/usr/bin/env python3
"""
Example demonstrating voicing verification with multiple valid voicings.

This shows how the refactored code maintains the same functionality 
as the original, where chords can have multiple valid voicings.
"""

from core import ChordFactory, ChordVerifier, VoicingAnalyzer


def test_multiple_voicings():
    """Test that chords can have multiple valid voicings."""
    print("=== Testing Multiple Valid Voicings ===\n")
    
    factory = ChordFactory()
    verifier = ChordVerifier()
    voicing_analyzer = VoicingAnalyzer()
    
    # Test cases: (name, root, type, voicing, frets, expected_valid_voicings)
    test_cases = [
        # Open chord that also spans more than an octave
        ("C Major Open", "C", "maj", "open", [0, 1, 0, 2, 3, -1], ["open", "closed"]),
        
        # E barre shape F major
        ("F Major Barre", "F", "maj", "E barre", [1, 1, 2, 3, 3, 1], ["E barre", "barre", "closed"]),
        
        # A barre shape C major
        ("C Major A barre", "C", "maj", "A barre", [-1, 3, 5, 5, 5, 3], ["A barre", "barre", "closed"]),
        
        # Shell voicing - Am7 with only 3 notes
        ("Am7 Shell", "A", "min7", "shell", [-1, 0, 2, 0, 1, -1], ["shell", "open"]),
        
        # Closed voicing - no open strings, compact
        ("D Major Closed", "D", "maj", "closed", [-1, -1, 0, 2, 3, 2], ["closed"]),
        
        # G barre shape Bb major  
        ("Bb Major G barre", "Bb", "maj", "G barre", [6, 5, 3, 3, -1, 6], ["G barre", "barre", "closed"]),
    ]
    
    for name, root, chord_type, expected_voicing, frets, expected_valid in test_cases:
        print(f"\nTesting: {name}")
        print(f"Expected voicing: {expected_voicing}")
        
        # Create chord
        chord = factory.create_chord(
            root=root,
            chord_type=chord_type,
            voicing=expected_voicing,
            frets=frets,
            verify=False  # Don't verify during creation
        )
        
        # Get all valid voicings
        valid_voicings = voicing_analyzer.get_all_valid_voicings(
            chord.frets,
            chord.notes,
            chord.intervals,
            chord.chord_type,
            chord.root
        )
        
        print(f"Valid voicings found: {valid_voicings}")
        
        # Verify the chord
        result = verifier.verify_chord(chord, detailed=True)
        
        if result['valid']:
            print("✓ Chord verification passed")
        else:
            print("✗ Chord verification failed")
            if result['issues']:
                for issue in result['issues']:
                    print(f"  Issue: {issue}")
        
        if result.get('warnings'):
            for warning in result['warnings']:
                print(f"  Warning: {warning}")
        
        # Check if found voicings match expected
        if set(valid_voicings) == set(expected_valid):
            print("✓ Found expected valid voicings")
        else:
            print(f"✗ Expected {expected_valid}, but found {valid_voicings}")


def test_voicing_flexibility():
    """Test that verification accepts any valid voicing."""
    print("\n\n=== Testing Voicing Flexibility ===\n")
    
    factory = ChordFactory()
    verifier = ChordVerifier()
    
    # Create an F major barre chord
    frets = [1, 1, 2, 3, 3, 1]
    
    # This chord can be validly labeled as multiple voicings
    voicing_labels = ["E barre", "barre", "closed"]
    
    for voicing in voicing_labels:
        print(f"\nTesting F major as '{voicing}':")
        
        chord = factory.create_chord(
            root="F",
            chord_type="maj",
            voicing=voicing,
            frets=frets,
            verify=False
        )
        
        result = verifier.verify_chord(chord)
        
        if result['valid']:
            print(f"✓ F major correctly verified as '{voicing}'")
        else:
            print(f"✗ F major failed verification as '{voicing}'")
            print(f"  Reason: {result.get('issues', [])}")


def test_shell_voicing_requirements():
    """Test shell voicing specific requirements."""
    print("\n\n=== Testing Shell Voicing Requirements ===\n")
    
    factory = ChordFactory()
    voicing_analyzer = VoicingAnalyzer()
    
    # Test 1: Shell voicing must be a 7th chord
    print("Test 1: Non-7th chord cannot be shell voicing")
    chord = factory.create_chord(
        root="C",
        chord_type="maj",  # Not a 7th chord
        voicing="closed",
        frets=[-1, 3, 5, -1, -1, -1],  # Only 3 notes
        verify=False
    )
    
    valid_voicings = voicing_analyzer.get_all_valid_voicings(
        chord.frets, chord.notes, chord.intervals, chord.chord_type, chord.root
    )
    
    if "shell" not in valid_voicings:
        print("✓ Correctly rejected shell voicing for non-7th chord")
    else:
        print("✗ Incorrectly accepted shell voicing for non-7th chord")
    
    # Test 2: Shell voicing must have sparse notes (≤3) and muted strings
    print("\nTest 2: Shell voicing with proper 7th chord")
    chord = factory.create_chord(
        root="C",
        chord_type="maj7",  # 7th chord
        voicing="shell",
        frets=[-1, 3, 5, 4, -1, -1],  # 3 notes with muted strings
        verify=False
    )
    
    valid_voicings = voicing_analyzer.get_all_valid_voicings(
        chord.frets, chord.notes, chord.intervals, chord.chord_type, chord.root
    )
    
    if "shell" in valid_voicings:
        print("✓ Correctly accepted shell voicing for sparse 7th chord")
    else:
        print("✗ Incorrectly rejected shell voicing for sparse 7th chord")


def main():
    """Run all voicing tests."""
    print("Voicing Verification Examples\n")
    print("This demonstrates that chords can have multiple valid voicings")
    print("and shows how the verification system handles this.\n")
    
    test_multiple_voicings()
    test_voicing_flexibility()
    test_shell_voicing_requirements()
    
    print("\n\n✓ All voicing verification examples completed!")
    print("\nKey takeaways:")
    print("- A chord can have multiple valid voicing classifications")
    print("- The verifier accepts any valid voicing for a chord")
    print("- Shell voicings have specific requirements (7th chords, sparse, muted strings)")
    print("- Barre chords can be classified as specific shapes (E/A/C/G) or generic 'barre'")
    print("- Most chords can also be classified as 'closed' if they meet the criteria")


if __name__ == '__main__':
    main()
