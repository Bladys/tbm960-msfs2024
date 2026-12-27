# pieces_aile_puits.py, tour 5 : les tubes et gaines a 9 ou 10 cotes paraissaient a pans (arete dure au-dela de 35 degres) : normales lissees, sans un triangle de plus
R = [('''    def a(nom, p, g, lib, ref, ecl, atlas=None, **k): L_.append(''', '''    def a(nom, p, g, lib, ref, ecl, atlas=None, **k):
        if nom in ("PUITS_TUYAUX", "PUITS_FAISCEAU", "PUITS_FAISCEAU_BOUT"): p.angle = 54.0      # tubes ronds a 9 ou 10 cotes : pas d'arete dure le long du tube
        L_.append(''')]
