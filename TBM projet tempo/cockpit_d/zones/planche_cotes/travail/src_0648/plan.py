# -*- coding: utf-8 -*-
"""plan.py : places et contours de la zone planche_cotes, en mm dans le repere des toles (u vers la droite, v vers le haut, n vers le pilote). Sans bpy.
Mesures : orthophotos des photos calees D (F-WWRJ), E et A (F-HAHF), V et 03b (avion de 2025, disposition C), Q (N960JB) ; voir travail/ortho."""
import json, math, os
import numpy as np
ZONE = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/"


def adouci(poly, R, pas=11.25):
    """Arrondit les coins d'un polygone (sens direct) ; R : un rayon, ou un par coin."""
    m = len(poly); out = []
    for i in range(m):
        r = R[i] if hasattr(R, "__len__") else R; a, b, c = (np.array(poly[(i + k) % m], float) for k in (-1, 0, 1)); u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); u /= lu; v /= lv; ang = math.acos(np.clip(u @ v, -1, 1))
        if r < 1e-4 or ang > math.pi - .02: out.append(tuple(b)); continue
        d = min(r / math.tan(ang / 2), .49 * lu, .49 * lv); r = d * math.tan(ang / 2); w = u + v; o = b + w / np.linalg.norm(w) * r / math.sin(ang / 2); p0, p1 = b + u * d - o, b + v * d - o; t0 = math.atan2(p0[1], p0[0]); dt = (math.atan2(p1[1], p1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi; k = max(1, math.ceil(abs(math.degrees(dt)) / pas - 1e-6))
        out += [(o[0] + r * math.cos(t0 + dt * j / k), o[1] + r * math.sin(t0 + dt * j / k)) for j in range(k + 1)]
    return out


def rect(u0, u1, v0, v1, r=5.0, pas=11.25): return adouci([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], r, pas)
def aire(c): x, y = np.asarray(c, float).T; return .5 * float(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))


def morceaux(a, b, pas=22.0):
    """Points de a (compris) a b (non compris), tous les pas mm au plus."""
    n = max(1, math.ceil(math.dist(a[:2], b[:2]) / pas - 1e-6)); return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]


def coupe(c, pas=22.0, colle=.05):
    """Meme contour, points confondus retires, longs cotes partages en morceaux de pas mm au plus (pas de chanfrein en longue bande fine)."""
    c = [q for i, q in enumerate(c) if math.dist(q[:2], c[i - 1][:2]) > colle]; return [q for a, b in zip(c, c[1:] + c[:1]) for q in morceaux(a, b, pas)]


def sans_filets(p, h=.02):
    """Retire d'une face triangulee les triangles sans epaisseur (points alignes d'un contour) : la grande arete du voisin est coupee au point du milieu. Rien ne bouge de plus de h mm."""
    V = np.array(p.v, float).reshape(-1, 3); T = {i: tuple(f) for i, f in enumerate(p.f) if len(f) == 3}; UV = {i: [tuple(q) for q in p.uv[i]] for i in T}; M = {i: p.m[i] for i in T}; suivant = [len(p.f)]; E = {}
    if not T: return p

    def pose(i, t, u, m):
        T[i], UV[i], M[i] = t, u, m
        for k in range(3): E.setdefault(frozenset((t[k], t[(k + 1) % 3])), set()).add(i)

    def ote(i):
        t = T.pop(i)
        for k in range(3): E[frozenset((t[k], t[(k + 1) % 3]))].discard(i)
        return t, UV.pop(i), M.pop(i)

    def fend(i, a, b, c):                                # le triangle i a l'arete a-c ; b est dessus : deux triangles. Rend celui qui porte b-c.
        t, u, m = ote(i); k = next(k for k in range(3) if {t[k], t[(k + 1) % 3]} == {a, c}); x, y, d = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; ux, uy, ud = u[k], u[(k + 1) % 3], u[(k + 2) % 3]; r = np.linalg.norm(V[b] - V[x]) / max(np.linalg.norm(V[y] - V[x]), 1e-12); ub = (ux[0] + (uy[0] - ux[0]) * r, ux[1] + (uy[1] - ux[1]) * r); n = suivant[0]; suivant[0] += 2
        pose(n, (x, b, d), [ux, ub, ud], m); pose(n + 1, (b, y, d), [ub, uy, ud], m); return (n, n + 1) if x == a else (n + 1, n)

    def haut(t):
        e = [float(np.linalg.norm(V[t[(k + 1) % 3]] - V[t[k]])) for k in range(3)]; k = int(np.argmax(e)); return float(np.linalg.norm(np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]))) / max(e[k], 1e-12), k
    for i in list(T): t, u, m = T[i], UV[i], M[i]; pose(i, t, u, m)
    I = list(T); Q = V[np.array([T[i] for i in I])]; L = np.stack([np.linalg.norm(Q[:, (k + 1) % 3] - Q[:, k], axis=1) for k in range(3)], 1).max(1); g = np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) / np.maximum(L, 1e-12); file = [i for i, q in zip(I, g) if q < h]; garde = 0
    while file and garde < 5000:
        i = file.pop(); garde += 1
        if i not in T: continue
        q, k = haut(T[i])
        if q >= h: continue
        t, u, m = ote(i); a, c, b = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; v = [j for j in E.get(frozenset((a, c)), ()) if j in T and b not in T[j]]
        if v: file += list(fend(v[0], a, b, c))
    # aretes restees seules alors qu'un point du contour est pose dessus
    S = [tuple(e) for e, s in E.items() if len(s) == 1 and len(e) == 2]
    if S:
        S = np.array(S); A_ = V[S[:, 0]]; d = V[S[:, 1]] - A_; l = np.linalg.norm(d, axis=1)
        for k in np.nonzero(l > .1)[0]:
            w = V - A_[k]; r = w @ d[k] / l[k] ** 2; q = np.linalg.norm(w - r[:, None] * d[k], axis=1); g = np.nonzero((q < h) & (r * l[k] > .03) & ((1 - r) * l[k] > .03))[0]
            if not len(g): continue
            a, c = int(S[k][0]), int(S[k][1]); i = next(iter(E[frozenset((a, c))])); vu = -1.0
            for j in g[np.argsort(r[g])]:
                if (r[j] - vu) * l[k] < .03: continue
                vu = r[j]; i = fend(i, a, int(j), c)[1]; a = int(j)
    q = [i for i, f in enumerate(p.f) if len(f) != 3]; F_, U_, M_ = [p.f[i] for i in q], [p.uv[i] for i in q], [p.m[i] for i in q]
    for i in sorted(T): F_.append(T[i]); U_.append(UV[i]); M_.append(M[i])
    p.f, p.uv, p.m = F_, U_, M_; return p


def soude(p, d=.03):
    """Reunit les points relies par une arete plus courte que d mm (coins presque nuls) ; les faces qui s'effondrent disparaissent. Forme basse seulement."""
    n = len(p.v); V = np.array(p.v, float).reshape(-1, 3); par = list(range(n))

    def rac(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    vu = False
    for f in p.f:
        for a, b in zip(f, tuple(f[1:]) + (f[0],)):
            if a != b and np.linalg.norm(V[a] - V[b]) < d: a, b = rac(a), rac(b); par[max(a, b)] = min(a, b); vu = True
    if not vu: return p
    F_, U_, M_ = [], [], []
    for f, u, m in zip(p.f, p.uv, p.m):
        g = [rac(i) for i in f]; k = [i for i in range(len(g)) if g[i] != g[i - 1]]
        if len(k) < 3 or len({g[i] for i in k}) < len(k): continue
        F_.append(tuple(g[i] for i in k)); U_.append([u[i] for i in k]); M_.append(m)
    p.f, p.uv, p.m = F_, U_, M_; return p


def decale(c, d):
    """Contour ferme direct decale vers l'exterieur de d (negatif : interieur)."""
    P = np.asarray(c, float); e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); m = n + np.roll(n, 1, 0); m /= np.maximum((m * n).sum(1), .35)[:, None]; return [tuple(q) for q in P + m * d]


def dedans(p, c):
    x, y = p; P = np.asarray(c, float); Q = np.roll(P, -1, 0); k = (P[:, 1] > y) != (Q[:, 1] > y); return bool(np.sum(k & (x < (Q[:, 0] - P[:, 0]) * (y - P[:, 1]) / np.where(np.abs(Q[:, 1] - P[:, 1]) < 1e-12, 1e-12, Q[:, 1] - P[:, 1]) + P[:, 0])) % 2)


def reunion(polys):
    """Reunion de polygones simples : liste de contours fermes (exterieurs directs, trous en sens inverse)."""
    S = []
    for i, P in enumerate(polys):
        P = [np.array(q, float) for q in P]
        for a, b in zip(P, P[1:] + P[:1]):
            t = [0.0, 1.0]; d = b - a
            for j, Q in enumerate(polys):
                if j == i: continue
                for c, e in zip(Q, Q[1:] + Q[:1]):
                    c, e = np.array(c, float), np.array(e, float); f = e - c; D = d[0] * f[1] - d[1] * f[0]
                    if abs(D) < 1e-12: continue
                    w = c - a; s, r = (w[0] * f[1] - w[1] * f[0]) / D, (w[0] * d[1] - w[1] * d[0]) / D
                    if 0 < s < 1 and 0 <= r <= 1: t.append(s)
            t = sorted(set(t))
            for s, r in zip(t, t[1:]):
                p, q = a + d * s, a + d * r
                if np.linalg.norm(q - p) > 1e-7 and not any(dedans((p + q) / 2, Q) for j, Q in enumerate(polys) if j != i): S.append((tuple(p), tuple(q)))
    k = lambda p: (round(p[0], 4), round(p[1], 4)); D = {k(a): (a, b) for a, b in S}; R = []
    while D:
        k0, (a, b) = next(iter(D.items())); c = [a]; del D[k0]
        while k(b) in D: c.append(b); q = D.pop(k(b)); b = q[1]
        R.append(c)
    return R


def difference(A, B):
    """A moins les polygones B (deja reunis, sans recouvrement entre eux) : liste de contours, exterieurs dans le sens direct, trous en sens inverse."""
    A = A if aire(A) > 0 else A[::-1]; B = [b if aire(b) > 0 else b[::-1] for b in B]; S = []

    def coupe(P, autres):
        P = [np.array(q, float) for q in P]
        for a, b in zip(P, P[1:] + P[:1]):
            t = [0.0, 1.0]; d = b - a
            for Q in autres:
                for c, e in zip(Q, Q[1:] + Q[:1]):
                    c, e = np.array(c, float), np.array(e, float); f = e - c; D = d[0] * f[1] - d[1] * f[0]
                    if abs(D) < 1e-12: continue
                    w = c - a; s, r = (w[0] * f[1] - w[1] * f[0]) / D, (w[0] * d[1] - w[1] * d[0]) / D
                    if 0 < s < 1 and 0 <= r <= 1: t.append(s)
            t = sorted(set(t))
            for s, r in zip(t, t[1:]):
                if r - s > 1e-9: yield a + d * s, a + d * r
    for p, q in coupe(A, B):
        if not any(dedans((p + q) / 2, b) for b in B): S.append((tuple(p), tuple(q)))
    for i, b in enumerate(B):
        for p, q in coupe(b, [A]):
            if dedans((p + q) / 2, A): S.append((tuple(q), tuple(p)))
    k = lambda p: (round(p[0], 4), round(p[1], 4)); D = {k(a): (a, b) for a, b in S}; R = []
    while D:
        k0, (a, b) = next(iter(D.items())); c = [a]; del D[k0]
        while k(b) in D: c.append(b); q = D.pop(k(b)); b = q[1]
        R.append(c)
    return R


# ------------------------------------------------------------------ toles : contour (coins arrondis), plan
T = {
    "HM": ("bas", rect(-556.75, -373.4, 19.2, 61.7, 5)), "DEICE": ("bas", rect(-556.75, -373.4, -66.75, 17.9, 5)), "VOLG": ("bas", rect(-372.1, -265.9, -66.75, 61.7, 5)), "TRAIN": ("bas", rect(-264.7, -193.3, -48.2, 46.4, 5.5)),
    "PRESS": ("bas", rect(-191.9, -114.8, -66.4, 61.6, 5.5)), "GTCG": ("bas", rect(-111.55, 75.95, -56.75, 56.75, 4)), "GTCD": ("bas", rect(80.45, 267.95, -56.75, 56.75, 4)), "VOLD": ("bas", rect(269.6, 386.4, -66.9, 61.6, 5)),
    "PRISES": ("bas", adouci([(387.7, -66.9), (555.0, -66.9), (518.4, 61.6), (387.7, 61.6)], 5)),
    "COLG": ("colonne", adouci([(-557.3, -110), (-492.5, -110), (-492.5, 77), (-517.7, 77), (-557.3, -33)], [5, 5, 12.3, 12.5, 9])),
    "COLD": ("colonne", adouci([(492.0, -110), (556.0, -110), (556.0, -36), (519.4, 76), (492.0, 76)], [5, 5, 9, 12.5, 13]))}
TUBE = dict(G=(-318.8, 20.08), D=(318.8, 20.08), R=28.0)      # trous des colonnes de volant (mesure de la zone volants)

if __name__ == "__main__":
    J = 1.1; r = lambda c: [[round(float(x), 3), round(float(y), 3)] for x, y in c]; out = {"repere": "u vers la droite, v vers le haut, en mm, dans les plans 'bas' et 'colonne' de socle/repere.py ; n = 0 : face avant des toles", "joint_mm": J, "toles": {k: {"plan": p, "contour": r(c)} for k, (p, c) in T.items()}, "ouvertures": {}}
    JOINTS = {"bas": [[(75.3, -56.2), (81.1, -56.2), (81.1, 56.2), (75.3, 56.2)], [(-115.4, -56.2), (-110.9, -56.2), (-110.9, 56.2), (-115.4, 56.2)]], "colonne": []}      # joints larges entre les cadres Garmin et leurs voisins : fond noir, pas de peinture
    for pl in ("bas", "colonne"): out["ouvertures"][pl] = [r(c) for c in reunion([decale(c, J) for p, c in T.values() if p == pl] + JOINTS[pl]) if aire(c) > 100]
    out["trous_colonnes"] = TUBE; f = ZONE + "sortie/contours.json"; open(f + ".neuf", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False)); os.replace(f + ".neuf", f)
    for pl, L in out["ouvertures"].items(): print(pl, [(len(c), round(aire(c) / 100, 1)) for c in L])
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1180 * 2, 160 * 2), "white"); d = ImageDraw.Draw(im); g = lambda c: [((u + 590) * 2, (80 - v) * 2) for u, v in c]
    for c in out["ouvertures"]["bas"]: d.polygon(g(c), fill=(20, 20, 20))
    for p, c in T.values():
        if p == "bas": d.polygon(g(c), fill=(150, 160, 175))
    im.save(ZONE + "travail/contours.png")
