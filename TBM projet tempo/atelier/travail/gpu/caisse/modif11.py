# -*- coding: utf-8 -*-
import re
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_caisse.py"; t=open(F,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]); t=t.replace(a,b)
r("import bpy, bmesh\n","import bmesh\n"); r("import fonte as C_\n","")
assert not re.search(r"\bbpy\.|\bC_\.",t)
r("# ================================================================== pièces\nFEUX, LIGNES = [], []\n",'''# ================================================================== pièces
FEUX, LIGNES = [], []


def trait(P, largeur=.05):
    """joint peint dans la texture : ligne brisée [(s, z, lat)] redécoupée tous les 45 mm (le contrat demande un point tous les 2 pouces au plus)"""
    Q = [np.array(P[0], float)]
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, math.ceil(np.linalg.norm(b - a) / 45.0)); Q += [a + (b - a) * (k + 1) / n for k in range(n)]
    LIGNES.append(dict(genre="joint", largeur=largeur, P=[tuple(float(c) for c in H(*q)) for q in Q]))
''')
i=t.index('    LIGNES.append(dict(genre="joint", largeur=.05, P=[tuple(H(s, zc1, l)) for l, s in'); j=t.index("      # panneau d'accès du capot (planche C)")
t=t[:i]+"    trait([(s, zc1, l) for l, s in ((-190, 676), (190, 676), (202, 688), (202, 1122), (190, 1134), (-190, 1134), (-202, 1122), (-202, 688), (-190, 676))])"+t[j:]
i=t.index('; LIGNES.append(dict(genre="joint", largeur=.045, P='); j=t.index("\n",i)
t=t[:i]+"; q = [(v / m, ZTOIT, u / m) for u, v in pil(59.5, 20.5, 19.5)]; trait(q + q[:1], .045)"+t[j:]
i=t.index('    LIGNES.extend(dict(genre="joint", largeur=.05, P=[tuple(H(s, ZTOIT, x * 308))'); j=t.index("\n",i)
t=t[:i]+"    for x in (1, -1): trait([(S_CAV1 + 4, ZTOIT, x * 308), (S_CAR0 - 4, ZTOIT, x * 308)])      # joints longitudinaux du toit (planche B)\n    trait([(av0, ZTOIT, -262), (av0, ZTOIT, 262)])"+t[j:]
open(F,"w",encoding="utf-8",newline="\n").write(t); print("ok")
