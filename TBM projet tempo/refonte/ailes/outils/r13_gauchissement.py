# -*- coding: utf-8 -*-
"""ailerons et aerofreins : fixations du compensateur en pastilles H (tete peinte, 2 triangles au lieu de 80), vis en vraie croix a 54 triangles, rivets en dome a six faces, ferrures du spoiler sans les points alignes de leurs contours ; tout ce qui est au fond du logement du spoiler, dans la baie de l'aileron ou sur le longeron garde ses formes et ses cotes avec moins de cotes et sans chanfrein (l'arrondi des aretes est deja cuit dans le relief)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier"); essai = "essai" in sys.argv
# --- commun : une tete de vis economique (ajout, en fin de fichier)
p = R + "/commun/rubans.py"; s = open(p, "rb").read().decode("utf-8")
if "def tete_croix" not in s:
    change(p, apres={"pose": '''

def tete_croix(d, fin="vis_peinte", h=.012, n=10, bas=.02, fond="fond_vis", pf=None):
    """tete de vis cruciforme, face a z = h, dessous ouvert a z = -bas (dans la tole) : 3 n + 24 triangles ; l'empreinte est un vrai creux qui descend en pointe. En pouces ; a semer avec T.seme(v, T.reperes(...)), objet a declarer ouvert"""
    from geo import tessellate_polygon
    from mathutils import Vector
    r = d / 2; t = np.linspace(0, 2 * math.pi, n, endpoint=False); C = np.stack([np.cos(t), np.sin(t)], 1); l, w = .58 * r, .17 * r; v = 1.12 * w; X = np.array([(l, -w), (l, w), (v, v), (w, l), (-w, l), (-v, v), (-l, w), (-l, -w), (-v, -v), (-w, -l), (w, -l), (v, -v)]); I = C * r * .94
    V = [(x, y, h) for x, y in I] + [(x, y, h) for x, y in X[::-1]] + [(x, y, -bas) for x, y in C * r] + [(0, 0, h - (pf or .32 * r))]; F, U = [], []; q = [a[:2] for a in V]
    for f in tessellate_polygon([[Vector((x, y, 0)) for x, y in I], [Vector((x, y, 0)) for x, y in X[::-1]]]):
        a, b, c = (q[i] for i in f); s = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(s) > 1e-12: f = f if s > 0 else f[::-1]; F.append(tuple(f)); U.append([q[i] for i in f])
    for i in range(n): j = (i + 1) % n; F.append((n + 12 + i, n + 12 + j, j, i)); x0, x1 = 5 + t[i] * r, 5 + (t[i] + 2 * math.pi / n) * r; U.append([(x0, 0), (x1, 0), (x1, h + bas), (x0, h + bas)])
    k = len(F)
    for i in range(12): j = (i + 1) % 12; F.append((n + j, n + i, 2 * n + 12)); U.append([(q[n + j][0] + 7, q[n + j][1]), (q[n + i][0] + 7, q[n + i][1]), (7.0, 0.0)])
    z = Piece().ajoute(np.array(V, float), F, U, [fin] * k + [fond] * 12); z.sens = True; return z
'''}, essai=essai)
F = R + "/aile/pieces_aile_gauchissement.py"
change(F, neufs={
"six_pans": '''# FINESSE < 1 : pieces au fond du logement du spoiler, de la baie de l'aileron ou contre le longeron, vues a moins de 3 % (refonte/ailes/mesures) : memes formes et memes cotes, moins de cotes aux cylindres, aretes sans chanfrein (leur arrondi est cuit dans le relief)
FINESSE = [1.0]
_rev, _tige, _bloc = revolution, tige, bloc
def _nf(n): return n if FINESSE[0] >= 1 or n < 7 else max(6, round(n * FINESSE[0]))
def revolution(profil, n=48, *a, **k): return _rev(profil, _nf(n), *a, **k)
def tige(z0, z1, r, n=16, fin="acier", ch=.03): return _tige(z0, z1, r, n, fin, ch) if FINESSE[0] >= 1 else _rev([(z0, 0), (z0, r), (z1, r), (z1, 0)], _nf(n), fin)
def bloc(contour, z0, z1, c=.06, fin="acier", bas=0.0, trous=(), fin_haut=None): return _bloc(contour, z0, z1, c, fin, bas, trous, fin_haut) if FINESSE[0] >= 1 else _bloc(contour, z0, z1, 0, fin, 0, trous)
def six_pans(plat, h, trou=0.0, fin="cadmium", z0=0.0, deux_faces=False, n_trou=12): return propre(_six(plat, h, trou, fin, z0, deux_faces, n_trou)) if FINESSE[0] >= 1 else extrusion([polaire(plat / math.sqrt(3), 60 * k) for k in range(6)], z0, z0 + h, fin=fin)      # sans les sommets inutilises
def sobre(f, fin=.72):
    FINESSE[0] = fin
    try: return f()
    finally: FINESSE[0] = 1.0
''',
"crenele": '''def crenele(d, z0, fin="cadmium_jaune"):
    """ecrou crenele : six pans et couronne a six creneaux, goupille en travers"""
    h = .5 * d
    if FINESSE[0] < 1: return six_pans(1.6 * d, h, fin=fin, z0=z0) + extrusion([polaire((.72, .72, .52)[k % 3] * d, 120 * (k // 3) + (-19, 19, 60)[k % 3]) for k in range(9)], z0 + h, z0 + h * 1.62, fin=fin) + tige(z0 + h, z0 + h * 1.95, .40 * d, 8, fin) + _rev([(-.85 * d, 0), (-.85 * d, .07 * d), (.85 * d, .07 * d), (.85 * d, 0)], 4, "inox").T(tra(0, 0, z0 + h * 1.35) @ rot("Y", 90))
    C = []
    for k in range(6):
        a = 60 * k; C += [polaire(.72 * d, a - 19), polaire(.72 * d, a + 19), polaire(.50 * d, a + 21), polaire(.50 * d, a + 39)]
    return six_pans(1.6 * d, h, fin=fin, z0=z0) + extrusion(C, z0 + h - .01, z0 + h * 1.62, fin=fin) + tige(z0 + h, z0 + h * 1.95, .40 * d, 8, fin, ch=.02) + tige(-.85 * d, .85 * d, .07 * d, 5, "inox").T(tra(0, 0, z0 + h * 1.35) @ rot("Y", 90) @ rot("Z", 0))
''',
"anneau": '''def anneau(profil, n, fin, a0=0.0, a1=360.0):
    """couronne de profil ferme [(z, r)], entiere ou partielle ; les bouts d'une couronne partielle sont fermes"""
    if a1 - a0 > 359.9: return revolution(profil, n, fin, ferme=True)
    t = np.radians(lin(a0, a1, _nf(n) + 1)); return coulee([[(r * math.cos(q), r * math.sin(q), z) for z, r in profil] for q in t], fin)
''',
"pieces": '''def pieces():
    return ailerons() + sobre(compensateur, .85) + bande_droite() + meches() + spoiler() + sobre(logement_spoiler) + sobre(commande_spoiler) + sobre(charniere_ext, .8) + sobre(baie) + sobre(commande_bout, .65)
'''}, textes=[
('''_six = six_pans
# FINESSE < 1''', '''_six = six_pans      # celui de geo.py
# FINESSE < 1'''),
('import tolerie as T\n', 'import tolerie as T, rubans as RB\n'),
('R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "vis_peinte", 16), 40), nom="AILERON_FIXATIONS", os_="AILERON", libelle="Trois groupes de trois fixations devant la charnière du compensateur", ref="[M] DGA 1372", eclate=(0, 3, -14), atlas="Y", cote="g", ouvert=1, niv=2))',
 'R.append(RB.dict_ruban("TOLE_AILERON_FIXATIONS", "AILERON", RB.pastille(D, "vis_peinte_4", .295 / MM), "vis_peinte_4", "Trois groupes de trois fixations peintes devant la charnière du compensateur", "[M] DGA 1372 ; peintes [M] N961PG", eclate=(0, 3, -14), cote="g", ouvert=1, niv=2))'),
('R.append(dict(p=lisse(disques(*zip(*D), .105, .010, "vis_peinte", 16), 40), nom="TAB_FIXATIONS", os_="TAB", libelle="Fixations isolées du compensateur", ref="[M] DGA 1372", eclate=(0, 3, -20), atlas="Y", cote="g", ouvert=1, niv=2))',
 'R.append(RB.dict_ruban("TOLE_TAB_FIXATIONS", "TAB", RB.pastille(D, "vis_peinte_4", .295 / MM), "vis_peinte_4", "Fixations isolées du compensateur, peintes", "[M] DGA 1372 ; peintes [M] N961PG", eclate=(0, 3, -20), cote="g", ouvert=1, niv=2))'),
('v = T.vis_fraisee(.30, BRONZE, "croix", h=.012, n=16); R.append', 'v = RB.tete_croix(.30, BRONZE, .012, 11); R.append'),
('for a, b in ((-16.9, -10.5), (10.5, 19.3)): p = p + feraille(MF, adouci(JOUE, 1.6), a, b, GRIS, .03)', 'for a, b in ((-16.9, -10.5), (10.5, 19.3)): p = p + feraille(MF, epure(adouci(JOUE, 1.6, 40), .12), a, b, GRIS, .03)'),
('for a, b in ((-11.0, -7.0), (7.0, 11.0)): p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, GRIS, .02)', 'for a, b in ((-11.0, -7.0), (7.0, 11.0)): p = p + feraille(MA, epure(adouci(GRIFFE, 1.6, 40), .12), a, b, GRIS, .02)'),
('r = garde_sens(revolution([(-.01, .085), (.022, .062), (.022, 0)], 6, "alu_brut", seuil=80)); R.append', 'r = garde_sens(revolution([(-.004, .084), (.024, 0)], 6, "alu_brut", seuil=80)); R.append'),
('r = garde_sens(revolution([(-.012, .080), (.020, .058), (.020, 0)], 6, "alu_brut", seuil=80)); P =', 'r = garde_sens(revolution([(-.004, .079), (.022, 0)], 6, "alu_brut", seuil=80)); P ='),
], essai=essai)
