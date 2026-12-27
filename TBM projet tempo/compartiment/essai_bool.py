import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))
import bpy, bmesh, numpy as np
import pieces_capot as P
from geo import *
from pieces_capot import *
KW = dict(souder=1e-4)
def etat(o, nom):
    b = bmesh.new(); b.from_mesh(o.data); n = sum(not e.is_manifold for e in b.edges); v = b.calc_volume() / .0254 ** 3; print("%-28s faces %6d non-manifold %4d volume %9.1f" % (nom, len(b.faces), n, v), flush=True); b.free()
coque = objet(P.exterieur(), "COQUE", **KW); etat(coque, "coque"); creux = [objet(q, "creux%d" % i, **KW) for i, q in enumerate(P.interieurs())]
for i, q in enumerate(creux): etat(q, "creux %d" % i)
el = [("ecope+ %d" % c, objet(P.outil_ecope(c, .13, P.INT), "e", **KW)) for c in (1, -1)] + [("conduit+ %d" % c, objet(P.outil_conduit(c, .10, P.INT), "f", **KW)) for c in (1, -1)] + [("naca+", objet(P.naca(1, *P.NACA, fin=P.INT, bout=P.INT, e=.10), "n", **KW)), ("socle", objet(P.socle_ouverture(), "s", **KW))]
for n, q in el: etat(q, n)
el = [q for _, q in el]
booleen(creux[0], el[:2]); etat(creux[0], "creux 0 apres"); booleen(creux[2], el); etat(creux[2], "creux 2 apres")
T = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]]); tr = []
for c in (1, -1):
    tr += [("ecope %d" % c, objet(P.outil_ecope(c), "ecope", **KW)), ("conduit %d" % c, objet(P.outil_conduit(c), "conduit", **KW)), ("decoupe %d" % c, objet(extrusion(cercle(-(A_S - DEC_S), DEC_Y, DEC_R, 72), *((8, 30) if c > 0 else (-30, -8)), fin=EXT).T(T), "decoupe", **KW))]
tr += [("naca", objet(P.naca(1, *P.NACA), "naca", **KW))] + [("ventre", objet(q, "ventre", **KW)) for q in P.outils_ventre()]
for n, q in tr: etat(q, n)
for i, q in enumerate(creux): booleen(coque, [q]); etat(coque, "coque - creux %d" % i)
for n, q in tr: booleen(coque, [q]); etat(coque, "coque - " + n)
