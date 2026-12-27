# -*- coding: utf-8 -*-
"""textures.py (Blender) : mise a plat, cuisson 4K et livraison de la coque.   blender ... --python textures.py -- uv | cuire | final   (plusieurs a la fois possibles)
uv     : deplie chaque nappe, range tout dans une planche 4096, ecrit uv.npz
cuire  : formes basses sans leurs moities en miroir + formes hautes -> trois cartes ; ecrit sortie/coque_haut.blend
final  : formes basses completes, coordonnees recopiees sur les miroirs, grains communs, gravures, mouvements, controle, sortie/coque_bas.blend"""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail")
from monte_tex import *
import numpy as np, normales, decoupe
T0 = time.time(); A_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["uv"]; ECH = ([float(a[4:]) for a in A_ if a.startswith("ech=")] or [2.0])[0]; TAILLE = ([int(a[7:]) for a in A_ if a.startswith("taille=")] or [4096])[0]
ESSAI = "essai" in A_; SORT = (W + "essai/") if ESSAI else (Z + "sortie/"); os.makedirs(SORT + "texture", exist_ok=True)
UVF = W + ("uv_essai.npz" if ESSAI else "uv.npz")
def dit(*a): print("[%4d s]" % (time.time() - T0), *a, flush=True)
FIGE = W + ("nappes_essai.npz" if ESSAI else "nappes_fige.npz")      # la forme lue au depart : un nouvel export pendant le calcul ne change rien
def liste(): d, I = charge(FIGE); return d, teintes(I)
def basses(d, I): return [k for k in range(len(I)) if "%d_b_v" % k in d]
def coins_(me): lv = np.zeros(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", lv); return lv
def uv_de(me): u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", u); return u.reshape(-1, 2)
def filtre(q): return [i for i in range(len(q)) if q[i] != q[i - 1]]
def uv_tour(me):
    """bouteille : le corps deroule en rectangle, fond et dome en disques (longueurs vraies, en mm)"""
    P = np.array([v.co[:] for v in me.vertices]) * 1000; c = (P.max(0) + P.min(0)) / 2; ax = np.linalg.svd(P - P.mean(0), full_matrices=False)[2][0]; h = (P - c) @ ax; e1 = np.cross(ax, [1.0, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    b = P[np.abs(h) < np.ptp(h) * .3]; o_ = np.array([(b @ e).min() + (b @ e).max() for e in (e1, e2)]) / 2; x, y = P @ e1 - o_[0], P @ e2 - o_[1]; r = np.hypot(x, y); R = r.max(); t = np.arctan2(y, x); u = np.zeros((len(me.loops), 2), np.float32)
    for f in me.polygons:
        i = list(f.vertices); n = f.normal; q = abs(n[0] * ax[0] + n[1] * ax[1] + n[2] * ax[2]); m = np.arctan2(y[i].mean(), x[i].mean()); a = m + (t[i] - m + np.pi) % (2 * np.pi) - np.pi; a = np.where(r[i] < 1e-3, m, a)
        if q < .55 and r[i].min() > R * .8: w = np.c_[a * R, h[i]]
        else: g = np.sign(h[i].mean()); z = np.abs(h[h * g > 0]).max(); l = np.hypot(r[i], (z - np.abs(h[i])) * .6); w = np.c_[1000 * g + l * np.cos(a) * g, 1000 + l * np.sin(a)]
        u[list(f.loop_indices)] = w
    me.uv_layers[0].data.foreach_set("uv", u.ravel()); me.update()
def mise_a_plat():
    vide(); d, I = liste(); O = {}; ecl = 0; EC = {}
    for k in basses(d, I):
        n = I[k]
        if n["sym"]: continue
        me, src = maille_("t%d" % k, d["%d_b_v" % k], d["%d_b_q" % k], d["%d_b_m" % k], n["fin"], 2e-6)
        o = bpy.data.objects.new("t%d" % k, me); coll("BAS").objects.link(o); av = np.array([v.co[:] for v in me.vertices])[coins_(me)]; bpy.context.view_layer.objects.active = o; deplie(o, 30.0 if n['ile'] in ('goulot', 'moyeu') else 50.0); ap_ = np.array([v.co[:] for v in o.data.vertices])[coins_(o.data)]; assert np.abs(av - ap_).max() < 1e-7, (n["ile"], "ordre des coins change"); o["densite"] = densite(n); O[k] = (o, src)
        if n['ile'] == 'bouteille': uv_tour(o.data)
        elif "CKP_VERRE" not in n["fin"]:
            m_ = o.data; u_ = uv_de(m_).astype(float); fl = np.repeat(np.arange(len(m_.polygons)), [p.loop_total for p in m_.polygons]); u_, il, e_ = decoupe.recolle(u_, coins_(m_), fl, np.array([v.co[:] for v in m_.vertices]) * 1000, np.array([p.material_index for p in m_.polygons])); u_, n_, _ = decoupe.coupe(u_, fl, il); m_.uv_layers[0].data.foreach_set("uv", u_.astype(np.float32).ravel()); EC[k] = e_; ecl += len(e_)
        if all(f == 'CKP_VERRE' for f in n['fin']): z = uv_de(o.data); o.data.uv_layers[0].data.foreach_set('uv', ((z - z.min(0)) / max(np.ptp(z, axis=0).max(), 1e-6)).ravel())
    dit(len(O), "nappes mises a plat,", ecl, "eclats recolles"); m = range_textures([o for o, _ in O.values()], taille=TAILLE); S = dict(px=np.array([m]))
    for k, e_ in EC.items():      # apres le rangement, chaque eclat revient au milieu de sa grande face
        m_ = O[k][0].data; z = uv_de(m_)
        for f, g in e_: a_, b_ = m_.polygons[f], m_.polygons[g]; z[a_.loop_start:a_.loop_start + a_.loop_total] = z[b_.loop_start:b_.loop_start + b_.loop_total].mean(0)
        m_.uv_layers[0].data.foreach_set("uv", z.ravel())
    for k, (o, src) in O.items(): S["%d_uv" % k] = uv_de(o.data); S["%d_src" % k] = np.array(src, np.int32); S["%d_px" % k] = np.array([o.data.get("px_mm", 0)])
    np.savez_compressed(W + "uv.neuf.npz", **S); os.replace(W + "uv.neuf.npz", UVF); G_ = {}
    for k in O:
        for f in I[k]["fin"]: G_.setdefault(f, []).append(float(S["%d_px" % k][0]))
    for f, L in sorted(G_.items()): print("   %-18s %.2f a %.2f px/mm" % (f, min(L), max(L)))
def monte_bas(d, I, garde, ou="BAS", suffixe=""):
    """un objet par noeud, avec ses coordonnees de texture ; garde(n) : nappes retenues"""
    with np.load(UVF) as z: S = {k: z[k] for k in z.files}
    par_ile = {n["ile"]: k for k, n in enumerate(I) if not n["sym"] and "%d_uv" % k in S}; N = {}; R = []
    for k in basses(d, I):
        if garde(I[k]): N.setdefault(I[k]["noeud"], []).append(k)
    for nom, L in N.items():
        V, Q, M, noms, UV, nv = [], [], [], [], [], 0
        for k in L:
            n = I[k]; v, q, m = (d["%d_b_%s" % (k, c)] for c in "vqm"); s = par_ile[n["sym"]] if n["sym"] else k; qs = d["%d_b_q" % s]; assert len(qs) == len(q), (n["ile"], len(q), len(qs)); u, src = S["%d_uv" % s], S["%d_src" % s]
            _, rs = np.unique(np.round(B_(d["%d_b_v" % s]) / 2e-6).astype(np.int64), axis=0, return_inverse=True); rs = rs.ravel(); D_ = {}; i = 0      # sommets soudes comme dans maille_
            for l in src: g = filtre(rs[qs[l]].tolist()); D_[int(l)] = {int(qs[l][c]): u[i + j] for j, c in enumerate(g)} | {("w", int(rs[qs[l][c]])): u[i + j] for j, c in enumerate(g)}; i += len(g)
            assert i == len(u), n["ile"]; UV += [(D_.get(l), q[l], rs) for l in range(len(q))]; t = []
            for f in n["fin"]:
                if f not in noms: noms.append(f)
                t.append(noms.index(f))
            V.append(v); Q.append(q + nv); M.append(np.array(t or [0], np.int32)[m]); nv += len(v)
        V, Q, M = np.concatenate(V), np.concatenate(Q), np.concatenate(M); me, src = maille_(nom + suffixe, V, Q, M, noms, 2e-6); _, r = np.unique(np.round(B_(V) / 2e-6).astype(np.int64), axis=0, return_inverse=True); r = r.ravel(); W_ = np.zeros((len(me.loops), 2), np.float32); i = 0
        for l in src:
            dd, ql, rs = UV[l]
            for c in filtre(r[Q[l]].tolist()):
                x = int(ql[c]); W_[i] = dd[x] if x in dd else dd[("w", int(rs[x]))]; i += 1
        assert i == len(W_), nom; me.uv_layers.new(name="UVMap").data.foreach_set("uv", W_.ravel()); me.set_sharp_from_angle(angle=math.radians(62 if nom.startswith("COQ_") else 35)); me["px_mm"] = float(S["px"][0]); o = bpy.data.objects.new(nom + suffixe, me); coll(ou).objects.link(o); R.append(o)
    return R
def cuisson():
    import cuire
    vide(); d, I = liste(); O = monte_bas(d, I, lambda n: not n["sym"]); C = monte_bas(d, I, lambda n: bool(n["sym"]), "CTX", "__MIROIR"); normales.pose(O + C); H = objets(d, I, "h", "HAUT", "__H", filtre=lambda n: not n["sym"] and any(f != "CKP_VERRE" for f in n["fin"])); dit(len(O), "formes basses,", len(H), "hautes")
    P_ = [o for o in O if not o.name.startswith("COQ_ARRIERE")]; prov = [o for o in O if o.name.startswith("COQ_ARRIERE")]
    for o in prov:      # le volume provisoire ne fait pas d'ombre sur le poste ; il se cuit sur lui-meme
        for h in list(bpy.data.collections["HAUT"].objects):
            if h.name.split("__")[0] == o.name: bpy.data.objects.remove(h)
    cuire.zone("coque", taille=TAILLE, cage=2.0, portee=4.0, contexte=C, ech=ECH, dist_ao=14, dist_ens=60, sortie=SORT + "texture"); dit("cartes cuites")
    for o in C: bpy.data.objects.remove(o)
    sauve(SORT + "coque_haut.blend"); dit("coque_haut.blend")
def final():
    import grave, pose, grains, controle
    vide(); d, I = liste(); O = monte_bas(d, I, lambda n: True); normales.pose(O); dit("formes basses", sum(tris(o) for o in O), "triangles"); g = grave.lot().pose() if ESSAI else grave.pose_tout();      # un essai n'ecrit rien dans sortie/
    finalise("coque"); grains.pose("coque", GRAINS); pose.tout(O, ecrit=not ESSAI)
    if not ESSAI: json.dump({}, open(os.path.join(dossier("coque", "sortie"), "voyants.json"), "w"))
    sauve(SORT + "coque_bas.blend"); dit("coque_bas.blend")
    if ESSAI: return
    try: controle.tout("coque")
    except SystemExit as e: print("controle :", e)
    dit("controle")
if "uv" in A_: import shutil; shutil.copyfile(W + "nappes.npz", FIGE); mise_a_plat()
if "cuire" in A_: cuisson()
if "final" in A_: final()
