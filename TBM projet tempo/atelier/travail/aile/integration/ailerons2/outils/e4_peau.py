import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(A + "pieces_aile_peau.py", [
 ('''def coupe_uv(o, x, dec=400.0):
''', '''def chant_noir(o, f, fin="fond_vis"):
    """chant de la peau en face de l'aileron (bord a = f(x), tourne vers l'arriere) : gris tres fonce comme le fond du joint, qui se lit ainsi comme un seul trait [M] DGA 1372, XO"""
    me = o.data; me.materials.append(T.matiere(fin)); k = len(me.materials) - 1; n = 0
    for p in me.polygons:
        if p.normal[1] > .8 and p.center[0] > 199 * .0254 and abs(-p.center[1] / .0254 - float(f(p.center[0] / .0254))) < .02: p.material_index = k; n += 1
    if not n: raise SystemExit("chant_noir : aucun chant trouve")
    return o


def coupe_uv(o, x, dec=400.0):
'''),
 ('''    sans_rainure(h); sans_rainure(b)
''', '''    sans_rainure(h); sans_rainure(b); chant_noir(h, G.AILERON_H); chant_noir(b, G.AILERON_B0)
'''),
 ('Q.append(nappe(np.stack([Xg, y_haut(Xg.ravel(), a.ravel()).reshape(Xg.shape) - DB, a], -1), BLANC, 600, vers=(0, -1, 0)))      # baie de l\'aileron', 'Q.append(nappe(np.stack([Xg, y_haut(Xg.ravel(), a.ravel()).reshape(Xg.shape) - DB, a], -1), "fond_vis", 600, vers=(0, -1, 0)))      # baie de l\'aileron : fond gris tres fonce, vu par la fente de dessous, noire sur toutes les photos [M] XO, OE-EKZ'),
])
