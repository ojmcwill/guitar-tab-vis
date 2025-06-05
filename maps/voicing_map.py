# voicing_map.py
# Mapping for standardizing voicing names

VOICING_MAP = {
    # Standardize capitalization for barre shapes
    'E barre': 'E barre', 'e barre': 'E barre', 'e Barre': 'E barre', 'E Barre': 'E barre',
    'A barre': 'A barre', 'a barre': 'A barre', 'a Barre': 'A barre', 'A Barre': 'A barre',
    'C barre': 'C barre', 'c barre': 'C barre', 'c Barre': 'C barre', 'C Barre': 'C barre',
    'G barre': 'G barre', 'g barre': 'G barre', 'g Barre': 'G barre', 'G Barre': 'G barre',
    
    # Standardize other voicings
    'Open': 'open', 'OPEN': 'open',
    'Closed': 'closed', 'CLOSED': 'closed',
    'Shell': 'shell', 'SHELL': 'shell',
    'Power': 'power', 'POWER': 'power',
    
    # Generic 'barre' defaults to 'E barre'
    'barre': 'E barre',
    'Barre': 'E barre',
    'BARRE': 'E barre'
}
