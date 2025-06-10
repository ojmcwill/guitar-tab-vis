# valid_chord_types.py
# Accepted chord types - synchronized with chord_intervals.py

VALID_CHORD_TYPES = set([
    # Basic chord types (from chord_intervals + variations)
    'major', 'maj', 'M', 
    'minor', 'min', 'm', 
    'dominant', 
    'half-diminished', 'half-dim', 'ø', 
    'diminished', 'dim', 'o', 
    'augmented', 'aug', '+',
    'suspended', 'sus',
    
    # Suspended chords
    'sus2', 'sus4',
    
    # 7th chords
    'major 7', 'major7', 'maj7', 'M7',
    'minor 7', 'minor7', 'min7', 'm7',
    'dominant 7', 'dominant7', 'dom7', '7',
    'half-diminished 7', 'half-dim7', 'ø7', 'min7b5', 'm7b5',
    'diminished 7', 'diminished7', 'dim7', 'o7',
    'augmented 7', 'aug7', '+7',
    'suspended 7', 'sus7',
    'minMaj7',
    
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
    
    # Add chords
    'add9', 'add11', 'add13',
    
    # 6th chords
    '6', '6/9',

    # Power chords
    'power',
    'power maj7',
    'power 9',

    # Sharp 11 chords
    'maj7#11', 'maj9#11', 'maj13#11',
    
    # Altered dominant chords
    '7b5', '7#5', '7b9', '7#9', '7#11', '7b13',
    '7b9#11', '7#9#11',
    '9#11', '9b13', '9#11b13',
    '11b9', '11#9', '11b13', '11b9#11', '11#9#11',
    '13b9', '13#9', '13#9#11', '13b9#11', '13#11'
])