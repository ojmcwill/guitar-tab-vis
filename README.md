# Guitar Tab Image Generator

A Python application for generating guitar tab images with support for various chord types and voicings.

## Installation

```bash
pip install -r requirements.txt
```

## Project Structure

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
├── maps/                          # Data mappings
│   └── ...
├── utils/                         # Utility functions
│   ├── __init__.py
│   └── helpers.py
└── main.py                        # Main entry point
```

## Usage

```python
# Import the module
from TabApp import ChordManager, ChordImageGenerator, ChordVerifier

# Create a chord
manager = ChordManager()
chord = manager.create_chord(root='C', chord_type='maj', voicing='open')

# Generate image
generator = ChordImageGenerator()
generator.generate(chord)

# Verify chord and voicing
verifier = ChordVerifier()
chord_result = verifier.verify_chord(chord)
voicing_result = verifier.verify_voicing(chord)
```

## Testing

```bash
python -m pytest tests/
```

## Voicing Definitions

A chord can have more than one voicing, the filename is determined by the user-inputted voicing:

**Barre**: 2 or more strings at the same fret without a -1 in between them

**E Barre**: Has a barre, forms a chord with an E root (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

**A Barre**: Has a barre, forms a chord with an A root (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

**C Barre**: Has a barre, forms a chord with a C root (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

**G Barre**: Has a barre, forms a chord with a G root (major, minor, maj7, etc.) when chord is transposed so that the barre fret is at 0. 

**Open**: Spans more than one octave, chord tones spaced apart (possible chord tones skipped, for example, 1st, 5th, 1st, 3rd for a triad is an open voicing)

**Closed**: Spans less than one octave, chord tones close together (no possible chord tones skipped, for example, 1st, 3rd, 5th for a triad is an open voicing)

**Shell**: 7th chord with missing 5th or root, but essential notes (3rd, 7th, upper extensions) are included

---

## Running with Docker

This project provides a Docker setup for consistent and isolated execution. The Docker image uses Python 3.11-slim and installs all dependencies from `requirements.txt` in a virtual environment.

### Build and Run Instructions

1. **Build and start the application using Docker Compose:**

   ```bash
   docker compose up --build
   ```

   This will build the image and run the application using the default entrypoint (`python main.py`).

2. **No ports are exposed by default.**
   - The application runs as a CLI tool and does not provide a web interface or API by default.

3. **Environment Variables:**
   - No environment variables are required for basic usage. If you add a `.env` file, you can uncomment the `env_file` line in `docker-compose.yml` to include it.

4. **User Permissions:**
   - The container runs as a non-root user (`tabappuser`) for improved security.

5. **Special Configuration:**
   - All dependencies are installed in an isolated virtual environment within the container.
   - No external services (database, cache, etc.) are required.
   - No volumes or persistent storage are configured by default.

For custom usage, you can override the entrypoint or pass arguments to `main.py` as needed:

```bash
docker compose run python-app python main.py --help
```

---
