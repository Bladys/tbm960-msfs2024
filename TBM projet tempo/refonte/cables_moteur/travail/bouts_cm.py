"""bouts_cm.py [src=essai|avion] : zero bout libre, par calcul (methode de moteur/travail/bouts.py et bouts2.py, d'un seul tenant).
Pour chaque tube, cable ou manchon de mes pieces, et chacun de ses deux bouts :
  1. distance du tour du bout a la surface etrangere la plus proche (pouces), et part du tour a moins de .08 in ;
  2. chaine de contacts (.07 in) du bout jusqu'a une grosse piece, sans repasser par le tube lui-meme : fiche, collier et patte comptent s'ils touchent a leur tour un corps ;
  3. bouts qui ne touchent que d'autres bouts.
Ecrit bouts_cm.txt ; code LIBRE, PEND (ne mene a aucune grosse piece), BOUTS (ne touche que des bouts)."""
import pickle, sys
import atelier as AT, numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ZO = AT.ZO; MES = set(open(ZO + "remplace_liste.txt").read().strip().split(",")); D, E = AT.tout(None)
OTE = set("NEZ_REDUCTEUR BOULONS_BRIDE_A COUVERCLES_LATERAUX BRIDES_REDUCTEUR BRIDE_ARRIERE CAPTEURS_BETA CAPTEUR_COUPLE BALAIS_DEGIVRAGE DETECTEUR_LIMAILLE FERRURES_CONDUIT".split())
tri, lab, tid, tubes = [], [], [], []
for n, p in D.items():
    if n in OTE or n.startswith(("TIGE", "TIRANT", "PORTE")): continue
    T, k = AT.triangles(p); tri.append(T); lab.append(n); tid.append(np.array(AT.ids(p))[k]); tubes += [(n, t) for t in getattr(p, "tubes", []) if n in MES]
z = np.load(ZO + "../../essais/cables_moteur/npz/depart.npz")                     # pieces faites dans Blender : plenum, conduits, anneau de fixation...
for n in z.files:
    if n not in D and not n.startswith(("TIGE", "TIRANT", "PORTE", "CROCHET")): tri.append(z[n].astype(float)); lab.append(n); tid.append(np.full(len(z[n]), -1))
sh, nom, base = [], [], 0
for q, n in zip(tri, lab):
    u, i = np.unique(np.round(q.reshape(-1, 3), 3), axis=0, return_inverse=True); i = i.reshape(-1, 3); a = np.r_[i[:, 0], i[:, 1]]; b = np.r_[i[:, 1], i[:, 2]]; c, l = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(u), len(u))), False); sh.append(l[i[:, 0]] + base); base += c; nom += [n] * c
sh = np.concatenate(sh); tid = np.concatenate(tid); tri = np.concatenate(tri)
e = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2; pas = .07; m = np.minimum(4000, np.maximum(1, np.ceil(e / pas ** 2)).astype(int)); k = np.repeat(np.arange(len(tri)), m); r = np.random.default_rng(0).random((len(k), 2)); s = np.sqrt(r[:, 0]); X = tri[k, 0] * (1 - s)[:, None] + tri[k, 1] * (s * (1 - r[:, 1]))[:, None] + tri[k, 2] * (s * r[:, 1])[:, None]
A = cKDTree(X); S = sh[k]; TI = tid[k]; o = np.argsort(S, kind="stable"); deb = np.searchsorted(S[o], np.arange(base + 1)); mn = np.full((base, 3), 1e9); mx = -mn; np.minimum.at(mn, S, X); np.maximum.at(mx, S, X); diag = np.linalg.norm(mx - mn, axis=1); print(len(tri), "triangles", base, "coques", len(X), "points", len(tubes), "tubes", flush=True)
BO = {}
for n, t in tubes: BO.setdefault(t["no"], (t["P"][0], t["P"][-1]))
def voisins(c, sauf):
    p = X[o[deb[c]:deb[c + 1]]]; p = p[:: max(1, len(p) // 500)]; q = set()
    for j in A.query_ball_point(p, .07): q.update(S[j].tolist())
    return q - sauf - {c}
tubes_ = [t for n, t in tubes] + [t for n, p in D.items() if n not in MES for t in getattr(p, "tubes", [])]
def dans(c, t2):
    P = np.asarray(t2["P"], float); rr = np.asarray(t2["r"], float) * np.ones(len(P)); a, b = P[:-1], P[1:]; u = b - a; k = np.clip(((c - a) * u).sum(1) / np.maximum((u * u).sum(1), 1e-12), 0, 1); d = np.linalg.norm(a + u * k[:, None] - c, axis=1); i = int(np.argmin(d)); return d[i] < rr[i] - .005
def enroule(c):
    a, b, e_ = tri[:, 0] - c, tri[:, 1] - c, tri[:, 2] - c; la, lb, lc = (np.linalg.norm(x, axis=1) for x in (a, b, e_)); d = la * lb * lc + (a * b).sum(1) * lc + (b * e_).sum(1) * la + (e_ * a).sum(1) * lb; return np.bincount(sh, 2 * np.arctan2((a * np.cross(b, e_)).sum(1), d), base) / (4 * np.pi)
R = []; st = lambda q: "(%.2f ; %.2f ; s %.2f)" % (q[0], q[1], -3.85 - q[2])
for n, t in tubes:
    moi = set(np.unique(sh[tid == t["no"]]).tolist()); P = np.asarray(t["P"], float); rr = np.asarray(t["r"], float) * np.ones(len(P))
    if len(P) < 2: continue
    for i in (0, 1):
        c = P[0] if i == 0 else P[-1]; v = P[0] - P[1] if i == 0 else P[-1] - P[-2]; v = v / max(np.linalg.norm(v), 1e-9); r = float(rr[0 if i == 0 else -1]); a = np.cross(v, (0, 1, 0) if abs(v[1]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(v, a); f = np.linspace(0, 2 * np.pi, 13)[:-1]; C = c + r * (np.cos(f)[:, None] * a + np.sin(f)[:, None] * b)
        j = np.array(A.query_ball_point(c, r + .45), int); j = j[TI[j] != t["no"]] if len(j) else j
        if len(j):
            d = cKDTree(X[j]).query(C)[0]; dm = float(d.min()); part = float((d < .10).mean()); w = X[j] - c; ax = w @ v; ra = np.linalg.norm(w - ax[:, None] * v, axis=1); dedans = bool(((ra < r + .30) & (ax > .02) & (ax < .45)).sum() > 6)
        else: dm, part, dedans = 9., 0., False
        # 2. chaine
        j2 = np.array(A.query_ball_point(c, r + .09), int); j2 = j2[TI[j2] != t["no"]] if len(j2) else j2; dc = np.linalg.norm(X[j2] - c, axis=1) if len(j2) else np.zeros(0); F = [int(x) for x in np.unique(S[j2]) if x not in moi] if len(j2) else []; q, vu, big = list(F), set(F), None
        while q and big is None and len(vu) < 80:
            g = q.pop(0)
            if diag[g] > max(8 * r, 3.2) and not (TI[o[deb[g]]] >= 0 and min(np.linalg.norm(BO.get(int(TI[o[deb[g]]]), (c + 9, c + 9))[0] - c), np.linalg.norm(BO.get(int(TI[o[deb[g]]]), (c + 9, c + 9))[1] - c)) < .6): big = g; break
            for h in voisins(g, moi | vu): vu.add(h); q.append(h)
        noye = None
        if dm > .08 or big is None:                                                     # bout noye dans un volume ferme (nombre d'enroulement) ou dans un autre tube : on repart de ce qui le contient
            W_ = enroule(c - v * .03); H_ = [int(g) for g in np.nonzero(abs(W_) > .5)[0] if g not in moi]
            for t2 in tubes_:
                if t2["no"] != t["no"] and dans(c - v * .03, t2): H_ += [int(g) for g in np.unique(sh[tid == t2["no"]])]
            if H_:
                noye = sorted({nom[g] for g in H_}); q, vu = list(H_), set(H_)
                while q and big is None and len(vu) < 80:
                    g = q.pop(0)
                    if diag[g] > max(8 * r, 3.2): big = g; break
                    for h in voisins(g, moi | vu): vu.add(h); q.append(h)
        code = "ok" if big is not None and (dm <= .08 or noye) else "LIBRE" if dm > .08 and not noye else "PEND"
        R.append(dict(piece=n, no=t["no"], qui="%s:%d" % t["qui"][0][:2], fin=t["fin"], bout=i, c=c, r=r, dm=dm, part=part, dedans=dedans, gros=nom[big] if big is not None else None, contact=sorted({nom[g] for g in F}), code=code, noye=noye))
L = [q for q in R if q["code"] != "ok"]; out = ["%d bouts ; %d libres, %d qui ne menent a aucune grosse piece" % (len(R), sum(q["code"] == "LIBRE" for q in R), sum(q["code"] == "PEND" for q in R))]
for q in L: out.append("%-5s %-20s %-26s %-14s %-5s %s r %.3f  ecart %.2f in  tour %.0f %%  touche %s  noye %s" % (q["code"], q["piece"], q["qui"], q["fin"], "debut" if q["bout"] == 0 else "fin", st(q["c"]), q["r"], q["dm"], 100 * q["part"], ",".join(q["contact"]), ",".join(q["noye"] or [])))
open(ZO + "bouts_cm.txt", "w", encoding="utf-8").write("\n".join(out)); print("\n".join(out[:90])); pickle.dump(R, open(ZO + "../../essais/cables_moteur/bouts_cm.pkl", "wb"))
