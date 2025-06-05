# directory_for_extensions.py
# extension_map that maps chords with upper extensions to their base 7th chorddirectory

EXTENSION_MAP = {
        # Major extensions go to maj7
        'maj7': 'maj7',  # Base category - keep as is
        'maj9': 'maj7', 'maj11': 'maj7', 'maj13': 'maj7',
        'M7': 'maj7', 'M9': 'maj7', 'M11': 'maj7', 'M13': 'maj7',
        'Major7': 'maj7',
        
        # Minor extensions go to min7
        'min7': 'min7',  # Base category - keep as is
        'min9': 'min7', 'min11': 'min7', 'min13': 'min7',
        'm7': 'min7', 'm9': 'min7', 'm11': 'min7', 'm13': 'min7',
        'Minor7': 'min7',
        
        # Dominant extensions
        '7': '7',  # Base category - keep as is
        '9': '7', '11': '7', '13': '7',
        '7b9': '7', '7#9': '7', '7#11': '7', '7b13': '7',
        
        # Diminished extensions
        'dim': 'dim',  # Base category - keep as is
        'dim7': 'dim7',  # Base category - keep as is
        'dim9': 'dim7', 'o9': 'dim7', 'o7': 'dim7', 'o': 'dim',
        
        # Half-diminished extensions
        'ø7': 'ø7',  # Base category - keep as is
        'ø9': 'ø7', 'm7b5-9': 'ø7', 'm7b5': 'ø7', 'ø': 'ø7'
    }