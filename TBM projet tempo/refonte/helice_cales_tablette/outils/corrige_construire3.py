# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils")
from remplace import remplace
remplace("H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/construire.py", [
 ('''PIXELS_VUS = 60                                                # une face qui couvre moins de 60 pixels sur 240 millions disparait : au fond d'une fente, devant le noir du cone
''', '''PIXELS_VUS = 200                                               # un triangle qui couvre moins de 200 pixels sur 240 millions disparait : au fond d'une fente, devant le noir du cone
assez = lambda v, aire: v >= np.maximum(3, PIXELS_VUS * np.minimum(1, aire / 10.0))      # aire en mm2 : sous 10 mm2, le seuil baisse avec la taille, sinon une surface en petits triangles serait percee


def en_triangles(o):
    """Coupe les faces en triangles sans changer les normales : une grande face percee de trous se voit rarement en entier, et chaque triangle est juge pour lui-meme."""
    me = o.data; N = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", N); me.attributes.new("n0", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", N)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY"); bm.to_mesh(me); bm.free()
    N = np.zeros(len(me.loops) * 3, np.float32); me.attributes["n0"].data.foreach_get("vector", N); me.attributes.remove(me.attributes["n0"]); me.normals_split_custom_set(N.reshape(-1, 3).tolist()); me.update()


def aires_mm2(o):
    """aire de chaque face, en mm2, piece posee"""
    a = np.zeros(len(o.data.polygons), np.float32); o.data.polygons.foreach_get("area", a); return a * 1e6
'''),
 ('''    cles = [o.data.name for o in PIECES]; VU = {}; TN = {}; h = hashlib.md5(repr((CALAGES, len(NEZ))).encode())
''', '''    deja = set()
    for o in PIECES:
        if o.data.name not in deja and not o.name.startswith("PALE_") and o.name != "CONE_HELICE": deja.add(o.data.name); en_triangles(o)
    cles = [o.data.name for o in PIECES]; VU = {}; TN = {}; h = hashlib.md5(repr((CALAGES, len(NEZ), "triangles")).encode()); AIRE = {o.data.name: aires_mm2(o) for o in PIECES}
'''),
 ('''        VU = {n: v >= PIXELS_VUS for n, v in px.items()}
''', '''        VU = {n: assez(v, AIRE[n]) for n, v in px.items()}
'''),
 ('''            rendu += int((v >= PIXELS_VUS).sum()); VU[n_] |= v >= PIXELS_VUS
''', '''            rendu += int(assez(v, AIRE[n_]).sum()); VU[n_] |= assez(v, AIRE[n_])
'''),
 ('''TOLERANCE = {"PIED": .15, "CONTREPOIDS": .22, "FAISCEAUX_DEGIVRAGE": .18, "MOYEU_AV_295": .30, "MOYEU_AR_295": .30, "BOULONS_430": .30, "GRAISSEURS_470": .25, "ENTRETOISES": .35, "BOULONS_412": .40, "CLOISON_AR": .40, ("CLOISON_AR", "alu_poli"): .12,
             "BAGUE_DEGIVRAGE": .45, "ANNEAU_BETA_620": .35, "ECROUS_530": .35, "RESSORTS_590": .35, "MASSES_EQUILIBRAGE": .25, "TIGE_270": .40, "ANNEAU_630": .45, "TIGES_550": .40, "MANCHONS_540": .45, "CYLINDRE_40": .45, "VIS_CONE": .09, "CLOISON_AV": .50}''',
  '''TOLERANCE = {"PIED": .20, "CONTREPOIDS": .28, "FAISCEAUX_DEGIVRAGE": .25, "MOYEU_AV_295": .50, "MOYEU_AR_295": .50, "BOULONS_430": .45, "GRAISSEURS_470": .40, "ENTRETOISES": .50, "BOULONS_412": .60, "CLOISON_AR": .70, ("CLOISON_AR", "alu_poli"): .12,
             "BAGUE_DEGIVRAGE": .75, "ANNEAU_BETA_620": .55, "ECROUS_530": .50, "RESSORTS_590": .50, "MASSES_EQUILIBRAGE": .35, "TIGE_270": .60, "ANNEAU_630": .70, "TIGES_550": .60, "MANCHONS_540": .70, "CYLINDRE_40": .70, "VIS_CONE": .10, "CLOISON_AV": .70}'''),
 ('''def allege(X, T, A, M, tol, bord=1.2, ang=15.0, tuv=.5, P=None, tp=.03):''', '''def allege(X, T, A, M, tol, bord=1.6, ang=24.0, tuv=2.0, P=None, tp=.03):'''),
])
remplace("H:/TBM 980/TBM 960/TBM projet tempo/refonte/helice_cales_tablette/outils/voir_faces.py", [
 ('''def compte(VU, seuil):''', '''AIRE = {}
for k in range(NP):
    if cles[k] not in AIRE: g = S[0][1] == k; t = S[0][0][g].astype(float); AIRE[cles[k]] = np.bincount(S[0][2][g], np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2 * 1e6, minlength=NF[cles[k]])
assez = lambda c, v: v >= np.maximum(3, PX * np.minimum(1, AIRE[c] / 10.0))      # comme dans construire.py : sous 10 mm2, le seuil baisse avec la taille


def compte(VU, seuil):'''),
 ('''VU = {c: v >= PX for c, v in px.items()}
''', '''VU = {c: assez(c, v) for c, v in px.items()}; a, b, d = compte({c: v.astype(int) for c, v in VU.items()}, 1); print("     regle retenue : %d triangles du mecanisme, %d du cone" % (a, b), flush=True)
'''),
 ('''    rendu = sum(int((v >= PX).sum()) for v in manque.values())
    for c, v in manque.items(): VU[c] |= v >= PX
''', '''    rendu = sum(int(assez(c, v).sum()) for c, v in manque.items())
    for c, v in manque.items(): VU[c] |= assez(c, v)
'''),
])
