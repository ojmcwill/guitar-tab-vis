#!/usr/bin/env python3
"""
Example usage of the refactored TabApp.

This script demonstrates various ways to use the TabApp API.
"""

from core import ChordFactory
from input_output import FileManager, ChordImageGenerator
from verification import ChordVerifier
from config import Config


def example_create_chord():
    """Example: Create and save a chord."""
    print("=== Creating a Chord ===")
    
    # Create a chord factory
    factory = ChordFactory()
    
    # Create a C major open chord
    chord = factory.create_chord(
        root='C',
        chord_type='maj',
        voicing='open',
        frets=[0, 1, 0, 2, 3, -1]  # high e to low E
    )
    
    print(f"Created chord: {chord}")
    print(f"Notes: {chord.notes}")
    print(f"Intervals: {chord.intervals}")
    
    # Save the chord
    fm = FileManager()
    filepath = fm.save_chord_text(chord)
    print(f"Saved to: {filepath}")
    
    # Generate image
    generator = ChordImageGenerator()
    image_path = generator.generate(chord)
    print(f"Generated image: {image_path}")
    
    return chord


def example_verify_chord():
    """Example: Verify a chord."""
    print("\n=== Verifying a Chord ===")
    
    # Create a chord with potential issues
    factory = ChordFactory()
    chord = factory.create_chord(
        root='G',
        chord_type='maj',
        voicing='open',
        frets=[3, 2, 0, 0, 3, 3]
    )
    
    # Verify it
    verifier = ChordVerifier()
    results = verifier.verify_chord(chord)
    
    print(f"Chord: {chord.name}")
    print(f"Valid: {results['valid']}")
    
    if results['issues']:
        print("Issues:")
        for issue in results['issues']:
            print(f"  - {issue}")
    
    if results['warnings']:
        print("Warnings:")
        for warning in results['warnings']:
            print(f"  - {warning}")
    
    if results['analysis']:
        print("Analysis:")
        print(f"  Voicing characteristics: {results['analysis']['voicing_characteristics']}")


def example_batch_operations():
    """Example: Batch operations on chords."""
    print("\n=== Batch Operations ===")
    
    factory = ChordFactory()
    generator = ChordImageGenerator()
    
    # Define some chords to create
    chord_definitions = [
        ('A', 'min', 'open', [0, 1, 2, 2, 0, -1]),
        ('D', 'maj', 'open', [-1, -1, 0, 2, 3, 2]),
        ('E', 'min', 'open', [0, 0, 0, 2, 2, 0]),
        ('G', 'maj', 'open', [3, 2, 0, 0, 3, 3]),
    ]
    
    chords = []
    for root, chord_type, voicing, frets in chord_definitions:
        chord = factory.create_chord(
            root=root,
            chord_type=chord_type,
            voicing=voicing,
            frets=frets
        )
        chords.append(chord)
        print(f"Created: {chord}")
    
    # Generate a chord sheet
    generator.create_chord_sheet(
        chords,
        output_path='chord_sheet.png',
        columns=2,
        title='Basic Open Chords'
    )
    print("\nGenerated chord sheet: chord_sheet.png")


def example_custom_config():
    """Example: Using custom configuration."""
    print("\n=== Custom Configuration ===")
    
    # Create custom config
    custom_config = Config(
        text_chord_dir="my_chords/text",
        image_chord_dir="my_chords/images",
        image_width=400,
        image_height=500,
        background_color="lightgray",
        dot_color="darkblue"
    )
    
    # Use with image generator
    generator = ChordImageGenerator(custom_config)
    
    # Create a chord to demonstrate
    factory = ChordFactory()
    chord = factory.create_chord(
        root='F',
        chord_type='maj',
        voicing='E barre',
        frets=[1, 1, 2, 3, 3, 1]
    )
    
    # Generate with custom style
    image_path = generator.generate(chord, output_path="custom_style_chord.png")
    print(f"Generated custom styled image: {image_path}")


def example_slash_chord():
    """Example: Create a slash chord."""
    print("\n=== Slash Chord Example ===")
    
    factory = ChordFactory()
    
    # Create C/G (C major with G in bass)
    chord = factory.create_chord(
        root='C',
        chord_type='maj',
        voicing='open',
        bass='G',
        frets=[0, 1, 0, 2, 3, 3]  # Note the G (3rd fret) on low E
    )
    
    print(f"Created slash chord: {chord.name}")
    print(f"Is slash chord: {chord.is_slash_chord}")
    print(f"Bass note: {chord.bass}")


def example_load_from_file():
    """Example: Load chord from file."""
    print("\n=== Loading from File ===")
    
    # First create and save a chord
    factory = ChordFactory()
    original = factory.create_chord(
        root='B',
        chord_type='min7',
        voicing='A barre',
        frets=[-1, 2, 4, 2, 3, 2]
    )
    
    fm = FileManager()
    filepath = fm.save_chord_text(original)
    
    # Now load it back
    loaded = factory.create_from_file(filepath)
    
    print(f"Original: {original}")
    print(f"Loaded: {loaded}")
    print(f"Equal: {original == loaded}")


def main():
    """Run all examples."""
    print("TabApp Usage Examples\n")
    
    example_create_chord()
    example_verify_chord()
    example_batch_operations()
    example_custom_config()
    example_slash_chord()
    example_load_from_file()
    
    print("\n✓ All examples completed!")


if __name__ == '__main__':
    main()
