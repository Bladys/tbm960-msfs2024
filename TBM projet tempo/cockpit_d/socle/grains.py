# -*- coding: utf-8 -*-
"""grains.py : grains fins communs a la cabine et au cockpit (refonte/commun/details), poses par matiere au moment de l'export.

Une piece a grain porte la matiere <matiere de la zone>__<GRAIN> (deux soulignes), par exemple CKP_COQUE__CUIR : memes trois cartes 4K que la zone, plus un carreau repete.
Dans Blender, une fois la zone finalisee et rangee :
    import grains
    grains.pose("sieges", {"CUIR": ["cuir", "cuir_bord"], "MOQUETTE": ["moquette"]})      # noms des finitions d'avant atelier.finalise
Le nombre de repetitions est mesure sur la piece (surface reelle contre surface dans la carte) : rien a calculer. Toutes les pieces d'un meme grain doivent avoir la meme densite, l'export le controle.
Ne pas cuire ce grain dans la carte de relief de la zone, il y serait en double."""
import json, os
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); COMMUN = os.path.join(os.path.dirname(os.path.dirname(ICI)), "refonte", "commun", "details")


def _forces():
    """Forces lues dans la table commune de la refonte (jeux_fus.DETAILS) : meme cuir dans la cabine et au poste, et grain_force.py verifie contre la meme table."""
    import ast; f = os.path.join(os.path.dirname(os.path.dirname(ICI)), "refonte", "avion", "src", "fuselage", "jeux_fus.py"); r = dict(CUIR=1.0, CUIR_PERFORE=1.0, GARNITURE=.45, MOQUETTE=1.0, CIEL=.8, PEINTURE=.8, COMPOSITE=1.0, PANNEAU=.5, CASQUETTE=1.0)
    try:
        n = next(x for x in ast.parse(open(f, encoding="utf-8").read()).body if isinstance(x, ast.Assign) and getattr(x.targets[0], "id", "") == "DETAILS"); r.update({k.arg: float(ast.literal_eval(k.value)[1]) for k in n.value.keywords})
    except Exception as e: print("table des grains illisible, valeurs du 25/12 gardees :", e)
    return r


FORCES = _forces()
COTES = {k: v["cote_mm"] for k, v in json.load(open(os.path.join(COMMUN, "details.json"), encoding="utf-8")).items()}
FICHES = dict(NORM='<BitmapSlot>MTL_BITMAP_DETAILNORMAL</BitmapSlot><UserFlags Type="_DEFAULT">+QUALITYHIGH+NOREDUCTION</UserFlags>', COMP='<BitmapSlot>MTL_BITMAP_DETAIL_METAL_ROUGH_AO</BitmapSlot><UserFlags Type="_DEFAULT">+QUALITYHIGH</UserFlags><ForceNoAlpha>true</ForceNoAlpha>', ALBD="<BitmapSlot>MTL_BITMAP_DETAILDIFFUSE</BitmapSlot>")
SIMPLES = dict(ALBD="<BitmapSlot>MTL_BITMAP_DECAL0</BitmapSlot>", NORM="<BitmapSlot>MTL_BITMAP_NORMAL</BitmapSlot>", COMP="<BitmapSlot>MTL_BITMAP_METAL_ROUGH_AO</BitmapSlot><ForceNoAlpha>true</ForceNoAlpha>", EMIS="<BitmapSlot>MTL_BITMAP_EMISSIVE</BitmapSlot><ForceNoAlpha>true</ForceNoAlpha>")


def base(nom): return nom.split("__")[0]


def grain(nom): return nom.split("__")[1] if "__" in nom else None      # une troisieme partie (__2, __3) designe une classe de densite du meme grain


def fiche(image):
    """Reglage de compilation d'une image (<image>.png.xml), le meme que chez integration et dans la refonte."""
    s = image.rsplit("_", 1)[-1].split(".")[0]; return "<BitmapConfiguration>%s</BitmapConfiguration>" % (FICHES if image.startswith("TBM960_DETAIL_") else SIMPLES)[s]


def images(g): return {s: f for s in ("NORM", "COMP", "ALBD") for f in ["TBM960_DETAIL_%s_%s.png" % (g, s)] if os.path.exists(os.path.join(COMMUN, f))}


def extension(g, echelle):
    """ASOBO_material_detail_map, textures citees par nom (jeu.renvois en fait des indices)."""
    I = images(g); e = {"detailNormalTexture": {"index": I["NORM"][:-4], "scale": FORCES[g]}, "UVScale": float(echelle), "blendThreshold": .001}
    if "COMP" in I: e["detailMetalRoughAOTexture"] = {"index": I["COMP"][:-4]}
    if "ALBD" in I: e["detailColorTexture"] = {"index": I["ALBD"][:-4]}
    return e


def echelle(morceaux, g, k=1000.0):
    """morceaux : [(positions, _, UV, triangles)] ; k : mm par unite. Rend (repetitions du carreau, ecart des morceaux extremes en pour cent)."""
    R = []
    for P, _, U, T in morceaux:
        X, W = np.asarray(P, float)[T] * k, np.asarray(U, float)[T]; a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1).sum(); d1, d2 = W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]; b = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()
        if a > 1 and b > 0: R.append((a, b))
    if not R: return 1.0, 0.0
    R = np.array(R); d = np.sqrt(R[:, 1] / R[:, 0]); m = float(np.sqrt(R[:, 1].sum() / R[:, 0].sum())); return 1 / (m * COTES[g]), float(100 * np.abs(d / m - 1).max())


CLASSES = dict(PANNEAU=3)      # grains dont les pieces n'ont pas toutes la meme densite de carte : au plus tant de matieres, chacune avec sa repetition


def ilots(me, nom):
    """Faces de la matiere nom rangees par ilot de carte : (polygones, ilot de chacun, aire reelle, aire dans la carte de chaque ilot)."""
    N = [m.name if m else "" for m in me.materials]
    if nom not in N: return None
    me.calc_loop_triangles(); T = me.loop_triangles; k = len(T); tv, tl, tp = (np.zeros(k * c, np.int32) for c in (3, 3, 1)); T.foreach_get("vertices", tv); T.foreach_get("loops", tl); T.foreach_get("polygon_index", tp)
    mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv)
    e = mi[tp] == N.index(nom)
    if not e.any(): return None
    tv, tl, tp = tv.reshape(-1, 3)[e], tl.reshape(-1, 3)[e], tp[e]; X, U = co.reshape(-1, 3)[tv], uv.reshape(-1, 2)[tl]
    a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); p, q = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; b = np.abs(p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0])
    _, c = np.unique(np.concatenate([tv.reshape(-1, 1), np.round(uv.reshape(-1, 2)[tl.ravel()] * 32768)], 1).astype(np.int64), axis=0, return_inverse=True); c = c.reshape(-1, 3); r = np.arange(c.max() + 1)
    while True:                                              # plus petit numero propage de triangle en triangle
        m = r[c].min(1); n = r.copy(); np.minimum.at(n, c.ravel(), np.repeat(m, 3)); n = n[n]
        if (n == r).all(): break
        r = n
    _, i = np.unique(r[c[:, 0]], return_inverse=True); i = i.ravel(); return tp, i, np.bincount(i, a), np.bincount(i, b)


def classes(M, nom, nb, tol=.2):
    """Partage les faces de la matiere nom, sur TOUTES les mailles M de la zone ensemble, selon la densite de leur ilot (jamais au milieu d'un ilot) : nom, nom__2, nom__3. Le carreau garde ainsi sa vraie taille partout."""
    import bpy
    L = [(me, q) for me in M for q in [ilots(me, nom)] if q]
    if not L: return
    A, B = np.concatenate([q[2] for _, q in L]), np.concatenate([q[3] for _, q in L]); d = np.log(np.sqrt(np.maximum(B, 1e-14) / np.maximum(A, 1e-14))); C, reste = [], A.copy()
    while len(C) < nb and reste.sum() > .02 * A.sum():       # la densite qui rassemble le plus de surface a tol pres, puis la suivante
        s = np.array([reste[np.abs(d - x) < np.log1p(tol)].sum() if y > 0 else 0 for x, y in zip(d, reste)]); v = np.abs(d - d[int(s.argmax())]) < np.log1p(tol); C.append(float((d[v] * reste[v]).sum() / reste[v].sum())); reste[v] = 0
    g = np.abs(d[:, None] - np.array(C)).argmin(1); E = np.abs(d - np.array(C)[g]); o = 0
    for me, (tp, i, a, _) in L:
        h = g[o:o + len(a)]; o += len(a); mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
        for z in range(1, len(C)):
            f = tp[h[i] == z]
            if len(f): x = "%s__%d" % (nom, z + 1); me.materials.append(bpy.data.materials.get(x) or bpy.data.materials.new(x)); mi[f] = len(me.materials) - 1
        me.polygons.foreach_set("material_index", mi); me.update()
    print("  %s : %d mailles, %d ilots, %d tailles de carte %s, surface a plus de 20 %% de sa classe : %.1f %%, a plus de 35 %% : %.1f %%" % (nom, len(L), len(A), len(C), [round(float(np.exp(x)), 2) for x in C], 100 * A[E > np.log(1.2)].sum() / A.sum(), 100 * A[E > np.log(1.35)].sum() / A.sum()))


def pose(zone, table, objs=None):
    """Apres atelier.finalise : les faces dont la finition d'origine est citee dans table {GRAIN: [finitions]} prennent la matiere a grain. Les mailles sans finitions notees ne changent pas."""
    import bpy, atelier as A
    b = A.ZONES[zone]; qui = {f: g for g, L in table.items() for f in L}; n = {}; vu = set(); inconnus = sorted(set(table) - set(FORCES)); touchees = []
    if inconnus: raise SystemExit("grain inconnu : %s ; possibles : %s" % (inconnus, sorted(FORCES)))
    for o in objs or [o for o in A.coll("BAS").objects if o.type == "MESH"]:
        me = o.data
        if me.name in vu or "finitions" not in me or "fin" not in me.attributes: continue
        vu.add(me.name); L = [v for v, _ in json.loads(me["finitions"])]; q, mi = np.zeros(len(me.polygons), np.int32), np.zeros(len(me.polygons), np.int32); me.attributes["fin"].data.foreach_get("value", q); me.polygons.foreach_get("material_index", mi); noms = [m.name if m else "" for m in me.materials]
        for i, v in enumerate(L):
            f = (q == i) & np.array([base(x) == b for x in noms] or [False])[mi]
            if v not in qui or not f.any(): continue
            m = "%s__%s" % (b, qui[v]); x = bpy.data.materials.get(m) or bpy.data.materials.new(m)
            if m not in noms: noms.append(m); me.materials.append(x)
            mi[f] = noms.index(m); n[m] = n.get(m, 0) + int(f.sum())
        me.polygons.foreach_set("material_index", mi); me.update()
        touchees.append(me)
    for g in set(table) & set(CLASSES): classes(touchees, "%s__%s" % (b, g), CLASSES[g])
    print("grains poses sur %s : %s" % (zone, n or "aucune face")); return n
