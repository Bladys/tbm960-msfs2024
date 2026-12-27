# -*- coding: utf-8 -*-
"""jour entre le bout interieur de l'aileron et le panneau fixe : la tranche des peaux y devient gris tres fonce, comme celle de la fente avant [M] DGA 1372 : un trait sombre d'un bout a l'autre."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
change(R + "/aile/pieces_aile_peau.py", apres={"chant_noir": '''

def chant_fixe(o, face, fin="fond_vis"):
    """chant de la peau le long du plan FIXE_E, en face du bout interieur de l'aileron : le meme gris tres fonce [M] DGA 1372"""
    me = o.data; me.materials.append(T.matiere(fin)); k = len(me.materials) - 1; n = 0
    for p in me.polygons:
        c = p.center / .0254
        if abs(p.normal[0]) < .8 or not (197 < c.x < 204 and c.y > 164): continue
        q = np.array([me.vertices[i].co for i in p.vertices]) / .0254
        if np.abs(q[:, 0] - x_dans(FIXE_E, -q[:, 1], face)).max() < .06: p.material_index = k; n += 1
    print("   chant_fixe", o.name, n, "faces"); return o'''}, textes=[
('chant_noir(h, G.AILERON_H); chant_noir(b, G.AILERON_B0)', 'chant_noir(h, G.AILERON_H); chant_noir(b, G.AILERON_B0); chant_fixe(h, "h"); chant_fixe(b, "b")'),
], essai=essai)
