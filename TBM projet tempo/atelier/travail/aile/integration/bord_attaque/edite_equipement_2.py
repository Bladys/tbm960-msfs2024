import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r('def _i(a, b, r): return np.maximum(a, b) if r <= 0', '''def vis_rase(d=.26, n=9, h=.004, fin="vis_peinte", fond="gris_radiateur"):
    """vis fraisée peinte vue de dessus : un disque au ras de la surface et sa croix, 11 triangles ; le même dessin que les vis des plaques de visite"""
    r = d / 2; V = [(r * math.cos(q), r * math.sin(q), h) for q in np.linspace(0, 2 * PI, n + 1)[:-1]]; FA = [tuple(range(n))]; U = [[(x, y) for x, y, _ in V]]; fi = [fin]
    for k, (a, b) in enumerate(((.55 * r, .14 * r), (.14 * r, .55 * r))): o = len(V); z = h + .0012 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; FA.append((o, o + 1, o + 2, o + 3)); U.append([(3 + q[0], q[1]) for q in V[-4:]]); fi.append(fond)
    return garde_sens(Piece().ajoute(V, FA, U, fi))


def _i(a, b, r): return np.maximum(a, b) if r <= 0''')
r('T.seme(vis_plate(.26, 10, .004, fin="vis_peinte"), D.reperes(', 'T.seme(vis_rase(.26), D.reperes(')
r('PEAU.point(C1 - .035 * N, 1.10 * H)]); L = T.longueur(C, False)', 'PEAU.point(C1 - .11 * N, 1.06 * H)]); L = T.longueur(C, False)')
r('"EQ_RADAR_QUEUE", triangles=320, fin="fuselage_ext", pas=.06)', '"EQ_RADAR_QUEUE", triangles=560, fin="fuselage_ext", pas=.05)')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok")
