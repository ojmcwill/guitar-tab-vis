# valid_chord_types.py
# Accepted chord types

VALID_CHORD_TYPES = set([
    # Basic chord types
    'power',
    'major', 'maj', 'M', 
    'minor', 'min', 'm', 
    'dominant', 'dom', 
    'half-diminished', 'half-dim', 'ø', 
    'diminished', 'dim', 'o', 
    'augmented', 'aug', '+',
    'suspended', 'sus',
    
    # 7th chords
    'major 7', 'major7', 'maj7', 'M7',
    'minor 7', 'minor7', 'min7', 'm7',
    'dominant 7', 'dominant7', 'dom7', '7',
    'half-diminished 7', 'half-dim7', 'ø7', 'm7b5',
    'diminished 7', 'diminished7', 'dim7', 'o7',
    'augmented 7', 'aug7', '+7',
    'suspended 7', 'sus7',
    
    # 9th chords
    'major 9', 'major9', 'maj9', 'M9',
    'minor 9', 'minor9', 'min9', 'm9',
    'dominant 9', 'dominant9', 'dom9', '9',
    
    # 11th chords
    'major 11', 'major11', 'maj11', 'M11',
    'minor 11', 'minor11', 'min11', 'm11',
    'dominant 11', 'dominant11', 'dom11', '11',
    
    # 13th chords  
    'major 13', 'major13', 'maj13', 'M13',
    'minor 13', 'minor13', 'min13', 'm13',
    'dominant 13', 'dominant13', 'dom13', '13',
    
    # Suspended chords
    'sus2', 'sus4', 'sus9',
    
    # Add chords
    'add9', 'add11', 'add13',
    '6', '6/9', 'm6', 'maj6',
    
    # Other variations
    'maj7#11', 'm9b5', '7b9', '7#9', '7#11', '7b13',
    'maj9#11', '9#11', '13#11', '13b9'
])