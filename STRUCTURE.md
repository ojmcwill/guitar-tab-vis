# TabApp Refactored Structure

## Directory Tree

```
TabApp/
│
├── __init__.py              # Package initialization
├── config.py                # Configuration management
├── main.py                  # CLI entry point
├── setup.py                 # Package setup
├── requirements.txt         # Dependencies
├── README.md               # Main documentation
├── IMPROVEMENTS.md         # Refactoring details
├── STRUCTURE.md           # This file
├── .gitignore             # Git ignore rules
│
├── core/                   # Core business logic
│   ├── __init__.py
│   ├── chord.py           # Chord data class
│   ├── chord_factory.py   # Chord creation factory
│   ├── theory.py          # Music theory calculations
│   └── voicing.py         # Voicing analysis
│
├── io/                    # Input/Output operations
│   ├── __init__.py
│   ├── file_manager.py    # File operations
│   └── image_generator.py # Image generation
│
├── verification/          # Verification system
│   ├── __init__.py
│   └── chord_verifier.py  # Chord verification
│
├── utils/                 # Utility functions
│   ├── __init__.py
│   ├── validators.py      # Input validation
│   ├── standardizers.py   # Data standardization
│   └── helpers.py         # General helpers
│
├── maps/                  # Data mappings (unchanged)
│   ├── __init__.py
│   ├── chord_intervals.py
│   ├── constants.py
│   ├── directory_for_extensions.py
│   ├── note_maps.py
│   ├── type_map.py
│   ├── valid_chord_types.py
│   ├── valid_voicings.py
│   └── voicing_map.py
│
├── tests/                 # Test suite
│   ├── __init__.py
│   ├── test_chord.py
│   └── test_validators.py
│
└── examples/              # Usage examples
    └── usage_example.py
```

## Module Responsibilities

### Core Module (`core/`)

**Purpose**: Contains the core business logic and domain models

- `chord.py`: Pure data class representing a guitar chord
- `chord_factory.py`: Factory pattern for creating and validating chords
- `theory.py`: All music theory calculations (intervals, note identification)
- `voicing.py`: Analyzes and classifies chord voicings

### I/O Module (`io/`)

**Purpose**: Handles all input/output operations

- `file_manager.py`: Reading/writing chord files, directory management
- `image_generator.py`: Creating PNG images from chord data

### Verification Module (`verification/`)

**Purpose**: Validates chord accuracy and consistency

- `chord_verifier.py`: Comprehensive chord verification system

### Utils Module (`utils/`)

**Purpose**: Reusable utility functions

- `validators.py`: Input validation for all chord properties
- `standardizers.py`: Standardizes inputs to consistent formats
- `helpers.py`: General helper functions (logging, parsing, etc.)

### Maps Module (`maps/`)

**Purpose**: Static data mappings (preserved from original)

- Contains all chord theory mappings
- Note-to-number conversions
- Valid chord types and voicings
- Interval definitions

## Key Classes

### `Chord` (core/chord.py)
- Immutable data class
- Represents a single guitar chord
- Properties for analysis (is_barre_chord, has_open_strings, etc.)

### `ChordFactory` (core/chord_factory.py)
- Creates validated Chord objects
- Handles file parsing
- Ensures data consistency

### `TheoryCalculator` (core/theory.py)
- Calculates notes from fret positions
- Determines intervals from root
- Identifies chords from notes

### `VoicingAnalyzer` (core/voicing.py)
- Classifies voicing types
- Detects barre shapes
- Suggests fingerings

### `FileManager` (io/file_manager.py)
- Manages chord file system
- Handles directory structure
- File I/O operations

### `ChordImageGenerator` (io/image_generator.py)
- Creates chord diagrams
- Supports batch generation
- Customizable styling

### `ChordVerifier` (verification/chord_verifier.py)
- Verifies chord properties
- Generates verification reports
- Batch verification

## Data Flow

1. **Creating a Chord**:
   ```
   User Input → ChordFactory → Validators → Standardizers → Chord Object
   ```

2. **Saving a Chord**:
   ```
   Chord Object → FileManager → Directory Structure → Text File
   ```

3. **Generating Image**:
   ```
   Chord Object → ChordImageGenerator → PNG Image
   ```

4. **Verifying Chord**:
   ```
   Chord Object → ChordVerifier → TheoryCalculator → Verification Results
   ```

## Configuration

All configuration is centralized in `config.py`:

- Directory paths
- Image dimensions and styling
- Validation settings
- Logging configuration

## Testing

Tests are organized by module:

- `test_chord.py`: Tests for Chord class
- `test_validators.py`: Tests for validation logic
- Additional test files can be added for each module

## Command-Line Interface

The `main.py` file provides a comprehensive CLI:

```bash
tabapp create              # Interactive chord creation
tabapp verify [dir]        # Verify chord files
tabapp generate            # Generate chord images
tabapp list                # List chords with filters
tabapp setup [dir]         # Set up directory structure
```

## Extension Points

The refactored structure makes it easy to extend:

1. **New Chord Types**: Add to maps/valid_chord_types.py
2. **New Voicings**: Add to maps/valid_voicings.py
3. **Custom Validators**: Extend utils/validators.py
4. **Image Styles**: Modify config or extend ChordImageGenerator
5. **Export Formats**: Add new modules to io/
