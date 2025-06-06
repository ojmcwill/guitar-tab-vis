# Guitar Tab Image Generator - Refactored Version

This is a refactored version of the Guitar Tab Image Generator with improved maintainability, cleaner code structure, and better separation of concerns.

## Key Improvements

### 1. **Better Project Structure**
- Separated concerns into multiple modules
- Created a proper package structure with clear responsibilities
- Added configuration management
- Improved error handling

### 2. **New Directory Structure**
```
TabApp/
├── __init__.py
├── config.py                      # Configuration management
├── core/                          # Core business logic
│   ├── __init__.py
│   ├── chord.py                   # Chord class and core logic
│   ├── theory.py                  # Music theory calculations
│   └── voicing.py                 # Voicing-related logic
├── io/                            # Input/Output operations
│   ├── __init__.py
│   ├── file_manager.py            # File operations
│   └── image_generator.py         # Image generation
├── verification/                  # Verification and validation
│   ├── __init__.py
│   ├── chord_verifier.py          # Chord verification
│   └── validators.py              # Input validators
├── maps/                          # Data mappings (unchanged)
│   └── ...
├── utils/                         # Utility functions
│   ├── __init__.py
│   └── helpers.py
└── main.py                        # Main entry point
```

### 3. **Code Improvements**
- **Smaller, focused classes**: Each class has a single responsibility
- **Better error handling**: Custom exceptions and comprehensive error messages
- **Configuration management**: Centralized configuration
- **Type hints**: Added type hints for better code documentation
- **Unit testable**: Separated concerns make testing easier
- **DRY principle**: Removed code duplication
- **Factory pattern**: For creating chord objects
- **Better encapsulation**: Private methods where appropriate

### 4. **Enhanced Features**
- **Logging**: Added proper logging support
- **Validation**: Comprehensive input validation
- **Extensibility**: Easy to add new chord types or voicings
- **Better CLI**: Improved command-line interface

### 5. **Performance Improvements**
- **Lazy loading**: Only load what's needed
- **Caching**: Cache computed values
- **Optimized file operations**: Batch operations where possible

## Usage

```python
# Import the refactored module
from TabApp import ChordManager, ChordImageGenerator, ChordVerifier

# Create a chord
manager = ChordManager()
chord = manager.create_chord(root='C', chord_type='maj', voicing='open')

# Generate image
generator = ChordImageGenerator()
generator.generate(chord)

# Verify chord
verifier = ChordVerifier()
result = verifier.verify_chord(chord)
```

## Installation

```bash
pip install -r requirements.txt
```

## Testing

```bash
python -m pytest tests/
```

## Voicing Definitions
A chord can have more than one voicing, the filename is determined by the user-inputted voicing


Barre: 2 or more strings at the same fret without a -1 in between them

E Barre: Has a barre, forms an E chord (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

A Barre: Has a barre, forms an A chord (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

C Barre: Has a barre, forms an C chord (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

G Barre: Has a barre, forms an G chord (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

Open: Spans more than one octave, chord tones spaced apart (possible chord tones skipped, for example, 1st, 5th, 1st, 3rd for a triad is an open voicing)

Closed: Spans less than one octave, chord tones close together (no possible chord tones skipped, for example, 1st, 3rd, 5th for a triad is an open voicing)

Shell: 7th chord with missing 5th or root, but essential notes (3rd, 7th, upper extensions) are included


EXAMPLES:
(9,10,11,12,-1,-1) is a CLOSED Dmaj7 voicing (no chord tones in between the notes, less than an octave)

(3,5,4,5,3,-1) is a A BARRE OPEN Cmaj7 voicing (some chord tones skipped, forms an A chord when chord is transposed so that the barre fret is at 0)

(-1,5,6,6,-1,5) is a OPEN Amaj7 voicing (possible chord tones are skipped, spans more than an octave)

(-1,-1,6,6,-1,5) is an SHELL OPEN Amaj7 voicing (maj7 chord with the 5th missing, spans more than one octave, possible chord tones are skipped)

(6,5,5,5,7,8) is a G BARRE OPEN C 7 voicing (spans more than an octave, possible chord tones are skipped, forms a G chord when transposed so that the barre fret is at 0)

