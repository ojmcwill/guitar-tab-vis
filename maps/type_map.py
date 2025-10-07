# type_map.py
# Mapping for standardizing chord types

TYPE_MAP = {
    # Major chords
    'maj': 'major', 'M': 'major',
    'major7': 'maj7', 'M7': 'maj7', 'major 7': 'maj7',
    'major9': 'maj9', 'M9': 'maj9', 'major 9': 'maj9',
    'major11': 'maj11', 'M11': 'maj11', 'major 11': 'maj11',
    'major13': 'maj13', 'M13': 'maj13', 'major 13': 'maj13',
    
    # Minor chords
    'min': 'minor', 'm': 'minor',
    'minor7': 'min7', 'm7': 'min7', 'minor 7': 'min7',
    'minor9': 'min9', 'm9': 'min9', 'minor 9': 'min9',
    'minor11': 'min11', 'm11': 'min11', 'minor 11': 'min11',
    'minor13': 'min13', 'm13': 'min13', 'minor 13': 'min13',
    
    # Dominant chords
    'dominant': '7', 'dom': '7',
    'dominant7': '7', 'dom7': '7', 'dominant 7': '7',
    'dominant9': '9', 'dom9': '9', 'dominant 9': '9',
    'dominant11': '11', 'dom11': '11', 'dominant 11': '11',
    'dominant13': '13', 'dom13': '13', 'dominant 13': '13',
    
    # Diminished/Augmented
    'diminished': 'dim', 'o': 'dim',
    'diminished7': 'dim7', 'o7': 'dim7', 'diminished 7': 'dim7',
    'augmented': 'aug', '+': 'aug',
    'augmented7': 'aug7', '+7': 'aug7', 'augmented 7': 'aug7',
    
    # Half-diminished
    'half-diminished': 'm7b5', 'half-dim': 'm7b5', 'ø': 'm7b5',
    'half-diminished7': 'm7b5', 'half-dim7': 'm7b5', 'ø7': 'm7b5'
}
