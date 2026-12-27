# -*- coding: utf-8 -*-
"""Mes deux etiquettes dans decors.py, remplace ou s'arrete.  python pose_decors.py <decors.py> <sortie>"""
import sys, ast
p, out = sys.argv[1:3]; s = open(p, encoding="utf-8").read(); assert "\r" not in s
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
assert "marquage_gaine" not in s, "deja fait"
r('''    dict(nom="placard_externe", sur="CAPOT_INF",''', '''    dict(nom="marquage_gaine", sur="GAINES_ANTIFEU", o=s_(19.137, 7.805, 67.279), n=(.6216, .7326, -.2774), x=(.7363, -.6673, -.1124), l=2.30, h=.19, rug=.29, met=.0),      # [V] encre blanche le long de la deuxieme gaine rouge (877 : x 1625-1655, y 370-500), illisible sur la photo : texte [E] ; le fond a la teinte de silicone_gaine
    dict(nom="plaque_actionneur", sur="VANNES_PRELEVEMENT", o=s_(16.058, 7.746, 43.738), n=(-.0847, .9716, .2210), x=(-.2421, -.2353, .9413), l=1.66, h=.46, rug=.34, met=.75, plat="mediane"),      # etiquette argentee du dessus de l'actionneur ; champs vides [E]
    dict(nom="placard_externe", sur="CAPOT_INF",''')
r('''    V = dict(ecusson_pwc=ecusson_pwc,''', '''    def marquage_gaine(d):
        """Marquage courant d'une gaine anti-feu : encre blanche un peu mangee, sur la teinte de silicone_gaine (.530, .068, .031)."""
        im = toile(d, (191, 73, 49, 255)); dr = ImageDraw.Draw(im); ecrit(dr, d["l"] / 2, d["h"] / 2, "FIRE SLEEVE  AS1072-12   FIRE SLEEVE", f(N, .135), (226, 206, 196, 255)); q = PPP * E
        for i in range(60): x, y = (i * .6180) % 1 * d["l"], (i * .7549) % 1 * d["h"]; dr.ellipse(((x - .009) * q, (y - .006) * q, (x + .009) * q, (y + .006) * q), fill=(191, 73, 49, 255))      # encre usee
        return im

    V = dict(marquage_gaine=marquage_gaine, plaque_actionneur=lambda d: champs(d, "ACTUATOR, ELECTRIC, 28 V DC", None, (("PART NO.", ""), ("SERIAL NO.", "")), haut=.15, trous=False), ecusson_pwc=ecusson_pwc,''')
ast.parse(s); open(out, "w", encoding="utf-8", newline="\n").write(s); print("decors ok")
