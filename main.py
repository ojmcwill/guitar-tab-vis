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
from input_output.chord_ui import create_chord_with_ui
from verification import ChordVerifier
from utils.helpers import setup_logging, parse_chord_string, create_directory_structure
from config import Config


def create_chord_interactive():
    """Interactive chord creation using GUI."""
    return create_chord_with_ui()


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
