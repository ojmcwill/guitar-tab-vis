#!/usr/bin/env python3
"""
Example demonstrating the improved chord identification with lowest tone analysis.

This example shows how the identify_chord method now uses the lowest sounding tone
to improve chord identification accuracy, especially for inversions and slash chords.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.theory import TheoryCalculator
from core.chord import Chord


def demonstrate_lowest_tone_identification():
    """Demonstrate improved chord identification with lowest tone analysis."""
    
    calc = TheoryCalculator()
    
    print("=" * 60)
    print("Chord Identification with Lowest Tone Analysis")
    print("=" * 60)
    print()
    
    # Test cases: (notes, expected_root, description, lowest_tone)
    test_cases = [
        # Root position major chord
        (['C', 'E', 'G'], None, "C Major (root position)", 'C'),
        
        # First inversion (E in bass)
        (['E', 'G', 'C'], None, "C Major (first inversion - E in bass)", 'E'),
        
        # Second inversion (G in bass) 
        (['G', 'C', 'E'], None, "C Major (second inversion - G in bass)", 'G'),
        
        # Slash chord - C major over F
        (['F', 'C', 'E', 'G'], None, "C Major over F bass", 'F'),
        
        # Minor chord with different bass arrangements
        (['A', 'C', 'E'], None, "A Minor (root position)", 'A'),
        (['C', 'E', 'A'], None, "A Minor (first inversion - C in bass)", 'C'),
        (['E', 'A', 'C'], None, "A Minor (second inversion - E in bass)", 'E'),
        
        # Dominant 7th chord
        (['C', 'E', 'G', 'Bb'], None, "C7 (root position)", 'C'),
        (['E', 'G', 'Bb', 'C'], None, "C7 (first inversion - E in bass)", 'E'),
        (['Bb', 'C', 'E', 'G'], None, "C7 (third inversion - Bb in bass)", 'Bb'),
    ]
    
    for i, (notes, expected_root, description, lowest_tone) in enumerate(test_cases, 1):
        print(f"Test {i}: {description}")
        print(f"Notes: {notes}")
        print(f"Lowest tone: {lowest_tone}")
        
        # Identify without lowest tone (original method)
        result_without = calc.identify_chord(notes, expected_root)
        
        # Identify with lowest tone (improved method)
        result_with = calc.identify_chord(notes, expected_root, lowest_tone)
        
        print(f"Without lowest tone: {result_without['root']} {result_without['type']} "
              f"(score: {result_with.get('score', 'N/A'):.3f})")
        
        print(f"With lowest tone:    {result_with['root']} {result_with['type']} "
              f"(score: {result_with.get('score', 'N/A'):.3f})")
        
        # Highlight differences
        if (result_without['root'] != result_with['root'] or 
            result_without['type'] != result_with['type']):
            print("💡 Lowest tone analysis changed the identification!")
        
        print("-" * 40)
        print()


def demonstrate_chord_object_integration():
    """Demonstrate how the Chord object integrates with lowest tone analysis."""
    
    print("=" * 60)
    print("Chord Object Integration with Lowest Tone")
    print("=" * 60)
    print()
    
    # Create some example chord objects with different voicings
    test_chords = [
        # A minor7 open chord 
        Chord(
            root='A',
            chord_type='min7',
            voicing='open',
            frets=[0, 1, 0, 2, 3, 5],  # X-3-2-0-1-0
            notes=['E', 'C', 'G', 'E', 'C', 'A']  # From low to high E
        ),
        
        # C6 open chord  
        Chord(
            root='C',
            chord_type='6',
            voicing='open',
            frets=[3, 1, 2, 2, 3, -1],  # X-3-2-0-1-0
            notes=['G', 'C', 'A', 'E', 'C', None]  # From low to high E
        ),
        
        # F augmented triad
        Chord(
            root='F',
            chord_type='aug',
            voicing='closed',
            frets=[-1,2,2,3,-1,-1],   # 1-3-3-2-1-1
            notes=[None, 'C#', 'A', 'F', None, None]  # From low to high E
        ),

        # A augmented triad
        Chord(
            root='A',
            chord_type='aug',
            voicing='closed',
            frets=[-1,-1,-1,3,4,5],   # 1-3-3-2-1-1
            notes=[None, None, None, 'F', 'C#', 'A']  # From low to high E
        ),
    ]
    
    calc = TheoryCalculator()
    
    for i, chord in enumerate(test_chords, 1):
        print(f"Chord {i}: {chord.name} ({chord.voicing})")
        print(f"Frets: {chord.frets}")
        print(f"Notes: {chord.notes}")
        
        # Get lowest tone
        lowest_tone = calc.get_lowest_tone(chord.notes, chord.frets)
        print(f"Lowest tone: {lowest_tone}")
        
        # Identify chord with lowest tone
        result = calc.identify_chord(chord.notes, chord.root, lowest_tone)
        print(f"Identified as: {result['root']} {result['type']} "
              f"(score: {result.get('score', 'N/A'):.3f})")
        
        # Show if the identification matches the expected chord
        matches = (result['root'] == chord.root and 
                  result['type'] == chord.chord_type)
        print(f"Matches expected: {'✓' if matches else '✗'}")
        
        print("-" * 40)
        print()


if __name__ == "__main__":
    demonstrate_lowest_tone_identification()
    demonstrate_chord_object_integration()
