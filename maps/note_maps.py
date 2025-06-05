# note_maps.py
# Note mapping between notes and numeric values

# Note mapping: Chromatic scale (C=0, C#=1, ..., B=11)
NOTE_TO_NUM = {
    'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 
    'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 
    'A': 9, 'A#': 10, 'Bb': 10, 'B': 11
}

# Reverse mapping from numeric values to notes
NUM_TO_NOTE = {
    0: 'C', 1: 'C#', 2: 'D', 3: 'Eb', 4: 'E', 
    5: 'F', 6: 'F#', 7: 'G', 8: 'Ab', 9: 'A', 
    10: 'Bb', 11: 'B'
}
