# -*- coding: utf-8 -*-
"""raccord_lumiere.py : dernier ajustement de l'ombre enregistree aux joints entre le poste (CKP_COQUE) et le fuselage (planches C, P, G et moquette de cabine).
Les deux cotes sont calcules par deux chaines (deux cartes, deux ombres propres) : a un joint affleurant, de meme couleur, il reste un ecart de 10 a 25 %. Ici les deux cotes vont a la moyenne au joint (chacun la moitie du chemin), et la correction s'eteint en douceur entre 3 et 10 cm. La moquette de cabine est un carreau repete : elle ne peut pas changer, le plancher du poste fait tout le chemin.
Ce n'est pas un calcul de lumiere : la correction est bornee (MAXI) et ne touche ni les traits de contact, ni ce qui est loin d'un joint.

1. Blender : ... --python raccord_lumiere.py -- geo fus=<dossier de fus1.blend> sortie=<geo.npz> [zones=<copies des *_bas.blend>]
2. Python de l'atelier : python raccord_lumiere.py calcul fus=<dossier> dans=<cartes du fuselage> texture=<COMP peints> geo=<geo.npz> poste=<dossier socle/ensemble> [contact=<COMP de la zone coque>]
   Ecrit <poste>/coque_raccord.npz et <dans>/raccord_<lettre>.npz. ensemble.facteur et ensemble_fus.facteur les lisent, seulement s'ils vont avec la carte de lumiere en place (empreinte md5)."""
import json, os, sys, time
sys.dont_write_bytecode = True
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0] = [T + "cockpit_d/socle", T + "refonte/porte6/src"]
import numpy as np
LETTRES = "CPG"; PRES, LOIN = .03, .10; BANDE = tuple(float(x) for x in os.environ.get("RACCORD_BANDE", ".006,.021").split(",")); MAXI = 1.30; TROP = .45; TAILLE = 2048      # m ; MAXI : plus forte correction d'un cote ; TROP : au-dela, ce n'est pas un raccord mais deux endroits differents
SOL6 = -151.62
TETES = ((.32, .566, -3.62), (.02, .62, -3.35), (-.32, .566, -3.62), (.02, .25, -3.55), (.02, .70, -4.30), (.02, .10, -3.70))      # yeux : pilote, centre, copilote, bas, derriere, au ras de la console
MOQUETTE = T + "refonte/avion/projet/texture/TBM960_MOQUETTE_%s.png"


def geo(fus, sortie, zones):
    import bpy, atelier as A, assemble as AS, ensemble as EN, ensemble_fus as EF
    A.vide()
    if zones: q = AS.fichier; AS.fichier = lambda z: os.path.join(zones, z + "_bas.blend") if os.path.exists(os.path.join(zones, z + "_bas.blend")) else q(z)
    Z, _ = AS.reunit(["coque", "plafond", "planche_centre", "planche_cotes", "console"]); EN.cache_annexes(Z); com = set(A.COMMUNES); D = {}

    def prend(nom, objs, garde):
        X, U = [], []
        for o in objs:
            me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles)
            if not n or not me.uv_layers: continue
            v, t = EF.fus_h(o); l, p, mi = np.empty(n * 3, np.int32), np.empty(n, np.int32), np.empty(n, np.int32); me.loop_triangles.foreach_get("loops", l); me.loop_triangles.foreach_get("polygon_index", p); me.loop_triangles.foreach_get("material_index", mi); u = np.empty(len(me.loops) * 2, np.float32); (me.uv_layers.get("UVMap") or me.uv_layers[0]).data.foreach_get("uv", u); g = garde(o, p, mi); X.append(v[t][g] * .0254); U.append(u.reshape(-1, 2)[l].reshape(-1, 3, 2)[g])
        if X and nom + "|x" in D: X.append(D[nom + "|x"]); U.append(D[nom + "|u"])
        if X: D[nom + "|x"], D[nom + "|u"] = np.concatenate(X), np.concatenate(U); print("  %s : %d triangles" % (nom, len(D[nom + "|x"])), flush=True)
    com_ = lambda o: np.array([bool(m) and m.name.split(".")[0] in com for m in o.data.materials] or [False])
    prend("coque", [o for o in Z["coque"] if "LUM_" not in o.name and not o.name.endswith(("_LUM", "_GRAV", "_GRAVURES")) and o.name != "COQ_ARRIERE_PROVISOIRE"], lambda o, p, mi: ~com_(o)[np.minimum(mi, len(com_(o)) - 1)] & ~EN.arriere(o)[p])
    P, _, _ = EF.pieces_fus(fus)
    for l in LETTRES + "M": prend(l, [o for o, k, g, e in P if k == l and not g.startswith(EF.FIN_LEVIERS) and not o.get("jumeau")], lambda o, p, mi: np.ones(len(p), bool))
    with bpy.data.libraries.load(os.path.join(fus, "fus1.blend"), link=False) as (src, dst): dst.objects = [n for n in src.objects if n == "CABINE_PLANCHER_POSTE"]      # moquette de cabine : l'integration la garde derriere a = SOL6 (cockpit_d/integration/outils/cabine.py), le plancher du poste la remplace devant
    for o in dst.objects: bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); prend("M", [o], lambda o, p, mi: np.ones(len(p), bool))
    # points de mesure, tous les 2 mm pres d'un joint, avec ceux qu'on voit d'une des tetes : le dessous d'une levre est noir et fausserait la mesure
    from mathutils.bvhtree import BVHTree
    W, F, k = [], [], 0; bouge = {q["noeud"] for z in Z for f in [os.path.join(T, "cockpit_d/zones", z, "sortie/mouvements.json")] if os.path.exists(f) for q in json.load(open(f, encoding="utf-8"))}      # pare-soleil et manettes : ils bougent, ils ne cachent rien pour de bon
    for o in [o for O in Z.values() for o in O if not o.hide_render and o.name.split(".")[0] not in bouge and "VERRE" not in " ".join(m.name for m in o.data.materials if m)] + [o for o, l, g, e in P if not g.startswith(EF.FIN_LEVIERS)]: v, t = EF.fus_h(o); W.append(v * .0254); F.append(t + k); k += len(v)
    W, F = np.concatenate(W), np.concatenate(F); B = BVHTree.FromPolygons(W.tolist(), F.tolist()); rg = np.random.default_rng(4); case = lambda x: np.floor(x / .025).astype(np.int64) @ np.array([1, 4096, 4096 ** 2]); N_ = [n for n in ("coque", *LETTRES, "M") if n + "|x" in D]; gros = {}
    for n in N_: i, b = seme(D[n + "|x"], .008, rg); gros[n] = (np.einsum("pk,pkc->pc", b, D[n + "|x"][i]), i)
    pas = np.array([(i, j, k) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)]) @ np.array([1, 4096, 4096 ** 2])
    for n in N_:
        x, i = gros[n]; autre = np.unique(np.concatenate([case(gros[m][0]) for m in N_ if (m == "coque") != (n == "coque")])); autre = np.unique((autre[:, None] + pas).ravel()); tri = np.unique(i[np.isin(case(x), autre)]); i, b = seme(D[n + "|x"][tri], .002, rg); i = tri[i]; X = D[n + "|x"][i]; q = np.einsum("pk,pkc->pc", b, X); N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-20; g = np.isin(case(q), autre); g &= (n != "M") | (q[:, 2] < SOL6 * .0254); i, b, q, N = i[g], b[g], q[g], N[g]; vu = np.zeros(len(q), bool)
        for t in TETES:
            v = q - np.array(t); d = np.linalg.norm(v, axis=1); v /= d[:, None]; c = -(v * N).sum(1)
            for j in np.flatnonzero(~vu & (c > .1)): h = B.ray_cast(t, v[j].tolist(), float(d[j]) + .01); vu[j] = h[0] is None or h[3] > d[j] - .0008 / max(c[j], .25)
        u = np.einsum("pk,pkc->pc", b, D[n + "|u"][i])[vu]; D[n + "|p"], D[n + "|n"], D[n + "|w"] = q[vu].astype(np.float32), N[vu].astype(np.float32), u.astype(np.float32); print("  %-5s %d points pres d'un joint, %d vus" % (n, len(q), int(vu.sum())), flush=True)
    np.savez_compressed(sortie + ".neuf.npz", **D); os.replace(sortie + ".neuf.npz", sortie); print("geometrie des joints ecrite", flush=True)


def seme(X, pas, rg):
    """Points repartis sur les triangles, un par pas x pas ; rend (triangle, barycentriques)."""
    a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2; m = a / pas ** 2; n = np.floor(m + rg.random(len(m))).astype(int); i = np.repeat(np.arange(len(X)), n); r = np.sqrt(rg.random(len(i))); s = rg.random(len(i)); return i, np.stack([1 - r, r * (1 - s), r * s], 1).astype(np.float32)


def lit(a, uv): from scipy import ndimage as ND; h, w = a.shape[:2]; return ND.map_coordinates(a.astype(np.float32), [(1 - uv[:, 1]) * h - .5, uv[:, 0] * w - .5], order=1, mode="nearest")


def calcul(fus, dans, texture, fgeo, poste, contact):
    import ensemble as EN, ensemble_fus as EF
    sys.path.insert(0, EF.FUS); import jeux_fus as JF
    from PIL import Image; from scipy.spatial import cKDTree
    Image.MAX_IMAGE_PIXELS = None; t0 = time.time(); EN.SORT = poste; d = np.load(fgeo); rg = np.random.default_rng(4); im = lambda f, n=None: np.asarray((lambda q: q.resize((n, n), Image.BOX) if n else q)(Image.open(f).convert("RGB")), np.float32) / 255
    cote = {}; f_ = {}
    contact = contact or T + "cockpit_d/zones/coque/sortie/texture/CKP_COQUE_COMP.png"; f_["coque"] = EN.facteur("coque", 4096, raccord=False); cote["coque"] = (im(contact)[..., 0], im(contact.replace("_COMP", "_ALBD"), 2048))
    for l in LETTRES: j = JF.JEUX[l]; q = im(EF.peinte(l, dans, texture))[..., 0]; f_[l] = EF.facteur(l, j["nom"], fus, dans, q.shape[0], raccord=False); cote[l] = (q, im(os.path.join(fus, j["nom"] + "_couleur.png"), 2048))
    moq = im(MOQUETTE % "COMP")[..., 0].mean(), im(MOQUETTE % "ALBD").mean((0, 1)); N_ = [k for k in ("coque", *LETTRES, "M") if k + "|x" in d.files]
    Pt = []
    for k in N_:
        p, n, u = d[k + "|p"], d[k + "|n"], d[k + "|w"]
        if k == "M": r, f, c = np.full(len(p), moq[0], np.float32), np.ones(len(p), np.float32), np.repeat(moq[1][None], len(p), 0)
        else: r, f = lit(cote[k][0], u), lit(f_[k], u); c = np.stack([lit(cote[k][1][..., q], u) for q in range(3)], 1)
        Pt.append((p, n, r, f, c, np.full(len(p), N_.index(k))))
    P, N, R, F, C, K = [np.concatenate([q[i] for q in Pt]) for i in range(6)]; A = R * F; ck = K == 0; t = cKDTree(P)
    ia, ib = np.flatnonzero(ck), np.flatnonzero(~ck); dd, j = cKDTree(P[ib]).query(P[ia], distance_upper_bound=.008); g = np.isfinite(dd); q = (P[ia[g]] + P[ib[j[g]]]) / 2; nq = N[ia[g]]; g2 = (nq * N[ib[j[g]]]).sum(1) > .8; q, nq = q[g2], nq[g2]; u = np.unique(np.round(q / .01).astype(int), axis=0, return_index=True)[1]; q, nq = q[u], nq[u]; G, rejet = [], []
    for x, n in zip(q, nq):
        w = np.array(t.query_ball_point(x, BANDE[1]), int); w = w[(np.linalg.norm(P[w] - x, axis=1) > BANDE[0]) & (N[w] @ n > .85) & (np.abs((P[w] - x) @ n) < .008)]; a, b = w[ck[w]], w[~ck[w]]
        if max(len(a), len(b)) < 12 or min(len(a), len(b)) < 5: rejet.append((*x, 0, len(a), len(b))); continue
        ca, cb = np.median(C[a], 0), np.median(C[b], 0)
        if np.abs(ca - cb).max() / max(ca.max(), cb.max(), .02) > .30: rejet.append((*x, 1, np.abs(ca - cb).max(), max(ca.max(), cb.max()))); continue      # couleurs differentes : rien a raccorder
        a, b = [w[R[w] >= .85 * np.quantile(R[w], .8)] for w in (a, b)]      # sans les traits de contact (vis, pattes de pare-soleil)
        va, vb = np.median(A[a]), np.median(A[b])
        if abs(va - vb) / max(va, vb) > TROP: rejet.append((*x, 2, va, vb)); continue
        k = np.bincount(K[b]).argmax(); G.append((*x, *n, va, vb, np.median(F[a]), np.median(F[b]), k, abs(va - vb) / max(va, vb)))
    rejet = np.array(rejet).reshape(-1, 6); print("joints laisses tels quels : trop etroits %d, couleurs differentes %d, trop differents %d" % tuple((rejet[:, 3] == k).sum() for k in range(3)), flush=True)
    if os.environ.get("RACCORD_DETAIL"): np.savez(os.environ["RACCORD_DETAIL"], G=np.array(G), rejet=rejet)
    G = np.array(G); M_ = N_.index("M") if "M" in N_ else -1; va, vb, fa, fb = G[:, 6:10].T; m = G[:, 10] == M_; c = np.where(m, vb, np.sqrt(va * vb)); c = np.minimum(c, np.minimum(va / fa, np.where(m, 9, vb / fb))); la, lb = np.log(np.clip(c / va, 1 / MAXI, MAXI)), np.where(m, 0, np.log(np.clip(c / vb, 1 / MAXI, MAXI)))      # un facteur ne depasse jamais 1 : l'autre cote descend d'autant
    tj = cKDTree(G[:, :3]); V = tj.query_ball_point(G[:, :3], .030); moy = lambda v: np.array([np.median(v[[i for i in w if G[i, 3:6] @ G[o, 3:6] > .8]]) for o, w in enumerate(V)]); la, lb = moy(la), moy(lb)
    print("%d points de joint, ecart median %.1f %% avant ; %s ; correction du poste %.2f a %.2f, du fuselage %.2f a %.2f" % (len(G), 100 * np.median(G[:, 11]), {N_[int(k)]: int((G[:, 10] == k).sum()) for k in np.unique(G[:, 10])}, *np.exp(np.quantile(la, (.02, .98))), *np.exp(np.quantile(lb, (.02, .98)))), flush=True)
    for k in N_:
        if k == "M": continue
        X, U = d[k + "|x"], d[k + "|u"]; cx = X.mean(1); ray = np.linalg.norm(X - cx[:, None], axis=2).max(1); g = tj.query(cx)[0] < LOIN + ray; X, U = X[g], U[g]; Y = np.ones((TAILLE, TAILLE), np.float32); s = np.stack([U[..., 0] * TAILLE - .5, (1 - U[..., 1]) * TAILLE - .5], -1); IX, IY, PO, NO = [], [], [], []
        for x, z, n in zip(X, s, np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])):
            a0, b0 = np.maximum(np.floor(z.min(0)).astype(int) - 1, 0); a1, b1 = np.minimum(np.ceil(z.max(0)).astype(int) + 1, TAILLE - 1); q = (z[1, 0] - z[0, 0]) * (z[2, 1] - z[0, 1]) - (z[2, 0] - z[0, 0]) * (z[1, 1] - z[0, 1])
            if a1 < a0 or b1 < b0 or abs(q) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(a0, a1 + 1), np.arange(b0, b1 + 1)); e = ((gx - z[0, 0]) * (z[2, 1] - z[0, 1]) - (z[2, 0] - z[0, 0]) * (gy - z[0, 1])) / q; f = ((z[1, 0] - z[0, 0]) * (gy - z[0, 1]) - (gx - z[0, 0]) * (z[1, 1] - z[0, 1])) / q; h = abs(q) ** -.5; ok = (e > -h) & (f > -h) & (e + f < 1 + h)      # un pixel de debord
            e, f = np.clip(e[ok], 0, 1), np.clip(f[ok], 0, 1); IX.append(gx[ok]); IY.append(gy[ok]); PO.append(x[0] + e[:, None] * (x[1] - x[0]) + f[:, None] * (x[2] - x[0])); NO.append(np.repeat((n / (np.linalg.norm(n) + 1e-20))[None], len(e), 0))
        if IX:
            IX, IY, PO, NO = map(np.concatenate, (IX, IY, PO, NO)); lo = la if k == "coque" else lb; mien = np.ones(len(G), bool) if k == "coque" else G[:, 10] == N_.index(k); num, den, prox = np.zeros(len(PO)), np.zeros(len(PO)), np.full(len(PO), 9.)
            if mien.any():
                tk = cKDTree(G[mien, :3]); lk, nk = lo[mien], G[mien, 3:6]; dd, j = tk.query(PO, k=min(24, int(mien.sum())), distance_upper_bound=LOIN); dd, j = dd.reshape(len(PO), -1), j.reshape(len(PO), -1); fin = np.isfinite(dd); j = np.where(fin, j, 0); bon = fin & (np.einsum("pc,pkc->pk", NO, nk[j]) > .5); prox = np.where(bon, dd, 9).min(1); w = np.where(bon, np.exp(-((np.where(bon, dd, 9) - prox[:, None]) / .02) ** 2), 0); num, den = (w * lk[j]).sum(1), w.sum(1)
            x = np.clip((LOIN - prox) / (LOIN - PRES), 0, 1); Y[IY, IX] = np.exp(num / np.maximum(den, 1e-9) * x * x * (3 - 2 * x))
        s_ = os.path.join(poste, "coque_raccord.npz") if k == "coque" else os.path.join(dans, "raccord_%s.npz" % k); src = os.path.join(poste, "coque.npy") if k == "coque" else os.path.join(dans, "fus_%s.npz" % k); np.savez_compressed(s_ + ".neuf.npz", R=Y.astype(np.float16), md5=EF.md5(src)); os.replace(s_ + ".neuf.npz", s_); print("  raccord %-5s : %4.1f %% des pixels touches, de %.2f a %.2f" % (k, 100 * (np.abs(Y - 1) > .01).mean(), Y.min(), Y.max()), flush=True)
    print("raccord termine en %.0f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; o = dict(x.split("=", 1) for x in a if "=" in x)
    if a[0] == "geo": geo(o["fus"], o["sortie"], o.get("zones"))
    else: calcul(o["fus"], o["dans"], o["texture"], o["geo"], o["poste"], o.get("contact"))
