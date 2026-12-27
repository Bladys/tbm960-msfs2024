# pieces_aile_puits.py : le fourreau noir entre dans la cloison (son bout devient une piece dont l'exporteur garde toutes les faces)
R = [
('''(48.2, -16.42, -165.15), (47.0, -16.35, -165.65), (45.2, -16.55, -166.45), (42.0, -16.95, -166.7), (35.9, -17.6, -166.95)], .45), .20, 10, "gaine_noire")
''',
 '''(48.2, -16.42, -165.15), (47.0, -16.35, -165.65), (45.2, -16.55, -166.45), (42.0, -16.95, -166.7), BOUT[0]], .45), .20, 10, "gaine_noire")
'''),
('''def p_faisceau():
''',
 '''BOUT = [(39.6, -17.206, -166.798), (35.9, -17.6, -166.95)]                       # dernier bout droit du fourreau : il traverse la cloison x = 36
def p_faisceau_bout(): return balaye(BOUT, .20, 10, "gaine_noire")


def p_faisceau():
'''),
('''(0, 6, -2)); a("PUITS_CONNECTEURS", p_connecteurs()''',
 '''(0, 6, -2)); a("PUITS_FAISCEAU_BOUT", p_faisceau_bout(), "AILE", "Bout du fourreau noir, dans la cloison", "[E]", (0, 6, -2), ouvert=1); a("PUITS_CONNECTEURS", p_connecteurs()'''),
]
