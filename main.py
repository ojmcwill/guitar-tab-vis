#!/usr/bin/env python3
"""
Main entry point for the Guitar Tab Image Generator.

This module provides a command-line interface for all chord operations.
"""

import argparse
import logging
import sys
from pathlib import Path

from core import ChordFactory
from input_output import FileManager, ChordImageGenerator
from verification import ChordVerifier
from utils.helpers import setup_logging, parse_chord_string, create_directory_structure
from config import Config


def create_chord_interactive():
    """Interactive chord creation."""
    print("\n=== Create New Chord ===\n")
    
    # Get chord information
    root = input("Enter root note (e.g., C, F#, Bb): ").strip()
    chord_type = input("Enter chord type (e.g., maj, min7, 7#9): ").strip()
    voicing = input("Enter voicing (open, closed, shell, E barre, etc.): ").strip()
    
    # Check for slash chord
    bass = None
    is_slash = input("Is this a slash chord? (y/n): ").lower() == 'y'
    if is_slash:
        bass = input("Enter bass note: ").strip()
    
    # Get custom fret number (optional)
    fret_number = None
    use_custom_fret = input("Use custom fret number? (y/n): ").lower() == 'y'
    if use_custom_fret:
        while True:
            try:
                fret_number = int(input("Enter fret number to display: "))
                if fret_number < 1:
                    print("Fret number must be 1 or higher.")
                    continue
                break
            except ValueError:
                print("Please enter a valid number.")
    
    # Get fret positions
    print("\nEnter fret positions for each string (high e to low E)")
    print("Use -1 for muted, 0 for open")
    
    frets = []
    string_names = ['e (high)', 'B', 'G', 'D', 'A', 'E (low)']
    
    for string_name in string_names:
        while True:
            try:
                fret = int(input(f"{string_name} string: "))
                if fret < -1 or fret > 24:
                    print("Invalid fret. Use -1 for muted, 0-24 for frets.")
                    continue
                frets.append(fret)
                break
            except ValueError:
                print("Please enter a number.")
    
    # Create chord
    factory = ChordFactory()
    #try:
    chord = factory.create_chord(
        root=root,
        chord_type=chord_type,
        voicing=voicing,
        frets=frets,
        bass=bass,
        fret_number=fret_number
    )
    
    print(f"\nCreated chord: {chord}")
    
    # Save chord
    save = input("\nSave chord to file? (y/n): ").lower() == 'y'
    if save:
        fm = FileManager()
        filepath = fm.save_chord_text(chord)
        print(f"Saved to: {filepath}")
        
        # Generate image
        gen_image = input("Generate chord image? (y/n): ").lower() == 'y'
        if gen_image:
            generator = ChordImageGenerator()
            image_path = generator.generate(chord)
            print(f"Image saved to: {image_path}")
    
    return chord
        
    #except Exception as e:
    #    print(f"Error creating chord: {e}")
    #    return None


def verify_files(args):
    """Verify chord files."""
    verifier = ChordVerifier()
    
    if args.file:
        # Verify single file
        result = verifier.verify_file(args.file)
        
        if result['valid']:
            print(f"✓ {args.file} - Valid")
        else:
            print(f"✗ {args.file} - Invalid")
            for issue in result['issues']:
                print(f"  - {issue}")
        
        if result.get('warnings'):
            print("  Warnings:")
            for warning in result['warnings']:
                print(f"  - {warning}")
        
    else:
        # Verify directory
        results = verifier.verify_directory(args.directory, args.recursive)
        
        # Generate report
        if args.report:
            report = verifier.generate_report(results, args.report)
            print(f"Report saved to: {args.report}")
        else:
            # Print summary
            valid = sum(1 for r in results if r['valid'])
            total = len(results)
            print(f"\nVerification Summary:")
            print(f"Total files: {total}")
            print(f"Valid: {valid}")
            print(f"Invalid: {total - valid}")


def generate_images(args):
    """Generate chord images."""
    generator = ChordImageGenerator()
    factory = ChordFactory()
    
    if args.file:
        # Generate for single file
        chord = factory.create_from_file(args.file)
        image_path = generator.generate(chord)
        print(f"Generated image: {image_path}")
    else:
        # Generate for directory
        fm = FileManager()
        files = fm.list_chords()
        
        generated = 0
        for file in files:
            try:
                chord = factory.create_from_file(file)
                generator.generate(chord)
                generated += 1
            except Exception as e:
                print(f"Failed to generate image for {file}: {e}")
        
        print(f"Generated {generated} images")


def list_chords(args):
    """List chord files."""
    fm = FileManager()
    
    chords = fm.list_chords(
        root=args.root,
        chord_type=args.type,
        voicing=args.voicing
    )
    
    if not chords:
        print("No chords found matching criteria")
        return
    
    print(f"Found {len(chords)} chords:")
    for chord_file in chords:
        # Make path relative for cleaner output
        rel_path = Path(chord_file).relative_to(fm.base_text_dir)
        print(f"  {rel_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Guitar Tab Image Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        '--config',
        help='Configuration file path'
    )
    
    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level'
    )
    
    subparsers = parser.add_subparsers(
        title='Commands',
        dest='command',
        help='Available commands'
    )
    
    # Create command
    create_parser = subparsers.add_parser(
        'create',
        help='Create a new chord interactively'
    )
    
    # Verify command
    verify_parser = subparsers.add_parser(
        'verify',
        help='Verify chord files'
    )
    verify_parser.add_argument(
        'directory',
        nargs='?',
        default='text-chords',
        help='Directory to verify'
    )
    verify_parser.add_argument(
        '--file', '-f',
        help='Verify a single file'
    )
    verify_parser.add_argument(
        '--recursive', '-r',
        action='store_true',
        help='Verify subdirectories recursively'
    )
    verify_parser.add_argument(
        '--report',
        help='Save verification report to file'
    )
    
    # Generate command
    generate_parser = subparsers.add_parser(
        'generate',
        help='Generate chord images'
    )
    generate_parser.add_argument(
        '--file', '-f',
        help='Generate image for a single file'
    )
    generate_parser.add_argument(
        '--all',
        action='store_true',
        help='Generate images for all chord files'
    )
    
    # List command
    list_parser = subparsers.add_parser(
        'list',
        help='List chord files'
    )
    list_parser.add_argument(
        '--root',
        help='Filter by root note'
    )
    list_parser.add_argument(
        '--type',
        help='Filter by chord type'
    )
    list_parser.add_argument(
        '--voicing',
        help='Filter by voicing'
    )
    
    # Setup command
    setup_parser = subparsers.add_parser(
        'setup',
        help='Set up directory structure'
    )
    setup_parser.add_argument(
        'directory',
        nargs='?',
        default='.',
        help='Directory to set up'
    )
    
    args = parser.parse_args()
    
    # Set up logging
    setup_logging(level=args.log_level)
    
    # Load config if specified
    if args.config:
        Config.from_file(args.config)
    
    # Execute command
    if args.command == 'create':
        create_chord_interactive()
    elif args.command == 'verify':
        verify_files(args)
    elif args.command == 'generate':
        generate_images(args)
    elif args.command == 'list':
        list_chords(args)
    elif args.command == 'setup':
        create_directory_structure(args.directory)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
