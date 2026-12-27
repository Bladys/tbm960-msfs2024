# -*- coding: utf-8 -*-
"""essai.py : construit la zone SANS Blender (leurres dans faux/), controle la topologie et dessine des vues rapides (numpy). Sert a mettre au point ; les controles qui font foi sont ceux du socle.
python essai.py [bas|haut] [vue...]"""
import math, os, sys, time, types
sys.dont_write_bytecode = True
ICI = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src/"; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
sys.path[:0] = [ICI + "faux", ICI, S]
import numpy as np
import atelier as A, pieces as P, matieres as MA, repere as R
import geo
OBJ = []                                               # (nom, piece H en pouces, forme "BAS" ou "HAUT", copie)


class Obj(dict):
    def __init__(self, nom, piece, M, ou): super().__init__(); self.name, self.piece, self.M, self.ou = nom, piece, np.asarray(M, float), ou; self.data = piece if not nom.endswith(("_GRAV", "_GRAVURES")) else types.SimpleNamespace(transform=lambda m: None); self.matrix_world = types.SimpleNamespace(inverted=lambda: None, copy=lambda: None); OBJ.append(self)


class Tas:
    def __init__(self): self.d = {}
    def get(self, n): return next((o for o in OBJ if o.name == n), None)
    def __getitem__(self, n): return self.get(n)
    def __contains__(self, n): return self.get(n) is not None


def objet(piece, nom, M=None, ou="BAS", angle=None, recalcul=False, pivot=None): return Obj(nom, piece, np.eye(4) if M is None else M, ou)
def instance(o, nom, M, ou=None): n = Obj(nom, o.piece, M, ou or o.ou); n.update(o); return n


A.objet, A.instance, A.ponderees = objet, instance, lambda o, *a: o
P.objet, P.instance, P.ponderees = objet, instance, lambda o, *a: o


def pose(self, code, M, positions=None, noms=None, densite=1.0, cellule=None, haute=True):
    out = {}
    for part, p in list(self.bas.items()) + [("LUM_" + c, q) for c, q in self.lum.items()]:
        seul = len(self.bas) == 1 and part == "FIXE"; nom = (noms or {}).get(part) or (code if part == "MOBILE" or seul else code + "_" + part); o = objet(p, nom, M, "BAS"); o["copie"] = (self.cle, part) in P._CACHE; P._CACHE[(self.cle, part)] = 1; hp = self.haut.get(part)
        if hp is not None: h = objet(hp, nom + "__H", M, "HAUT"); h["copie"] = o["copie"]
        out[part] = o; mv = self.mouv.get(part)
        if mv: g, axe, pv, pos, rap = mv; P.MOUVEMENTS.append(dict(noeud=nom, genre=g, axe=(M[:3, :3] @ np.array(axe, float)).tolist(), pivot=M[:3, 3].tolist(), positions=pos))
    return out


P.Famille.pose = pose
import types, bpy
bpy.data = types.SimpleNamespace(objects=Tas(), materials=[], collections=Tas())
A.vide = lambda: None
A.coll = lambda n: types.SimpleNamespace(objects=[o for o in OBJ if o.ou == n])
A.tris = lambda o: sum(len(f) - 2 for f in o.piece.f)


def topologie(p, eps=2e-3):
    """Aretes libres, a plus de deux faces, sens contraire, doublons, faces nulles, longues et fines. Sommets soudes a eps mm."""
    k = np.round(p.v / eps).astype(np.int64); u, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); E = {}; dbl, nul, fin = 0, 0, 0; vu = set(); ng = 0; t = 0
    for f in p.f:
        g = [inv[i] for i in f]; g = [a for a, b in zip(g, g[1:] + g[:1]) if a != b]; t += len(f) - 2; ng += len(f) > 4
        if len(g) < 3: nul += 1; continue
        c = tuple(sorted(g)); dbl += c in vu; vu.add(c); q = p.v[list(f)]; n = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(q) - 1)); a = np.linalg.norm(n) / 2; l = max(np.linalg.norm(q[i] - q[i - 1]) for i in range(len(q))); nul += a < 1e-7; fin += l * l / max(a, 1e-9) > 40
        for a, b in zip(g, g[1:] + g[:1]): E.setdefault((min(a, b), max(a, b)), []).append(a < b)
    return dict(tris=t, libres=sum(len(v) == 1 for v in E.values()), multiples=sum(len(v) > 2 for v in E.values()), contraire=sum(len(v) == 2 and v[0] == v[1] for v in E.values()), doublons=dbl, nulles=nul, fines=fin, plus4=ng)


ATLAS = [None]


def graves(CN):
    """Gravures de la zone posees comme dans Blender, avec leur atlas."""
    import gravures as GR, textes as TX
    from PIL import Image
    f = ICI + "../travail/essai_gravures/"; os.makedirs(f, exist_ok=True); GR.matiere = lambda *a, **k: None; GR.pose_voyants = lambda *a: None; g = TX.lot(CN.E, CN.B, CN.HS); g.cellule("LVL", 9.0, 4.4, "NOIR", "LVL", 3.1, "CYAN", "gras"); import json; json.dump(dict(zone=g.zone, gravures=g.L, cellules=g.C), open(f + "entree.json", "w", encoding="utf-8")); GR.dessine(f, [f + "entree.json"]); GR.pose(g.zone, dict(gravures=g.L), f); ATLAS[0] = np.asarray(Image.open(f + "CKP_GRAVURES_ALBD.png").convert("RGBA")).astype(np.float32) / 255; return g


def coul(m):
    if m in MA.F: return np.array(MA.F[m][0], float)
    return dict(CKP_VERRE=np.array([24, 40, 70.]), CKP_VOYANTS=np.array([240, 240, 240.])).get(m, np.array([255, 0, 255.]))


def rend(objs, oeil, vise, champ, f, taille=(1280, 720), haut=(0, 1, 0), ortho=None, sur=2, dos=True):
    """Tampon de profondeur en numpy ; normales lissees par sommet soude quand l'angle est faible ; le DOS des faces sort en magenta."""
    from PIL import Image
    t0 = time.time(); W, Hh = taille[0] * sur, taille[1] * sur; o, v = np.asarray(oeil, float), np.asarray(vise, float); z = (o - v) / np.linalg.norm(o - v); x = np.cross(haut, z); x /= np.linalg.norm(x); y = np.cross(z, x); zb = np.full((Hh, W), 1e9, np.float32); im = np.zeros((Hh, W, 3), np.float32); im[:] = (.62, .64, .66); foc = W / 2 / math.tan(math.radians(champ) / 2) if not ortho else W / (ortho / 25.4); lum = [((-.45, .75, .5), .95), ((.7, .25, .65), .35), ((0, 0, 1), .25)]; nt = 0
    for ob in sorted(objs, key=lambda q: q.name.endswith(("_GRAV", "_GRAVURES"))):
        grv = ob.name.endswith(("_GRAV", "_GRAVURES")); p = ob.piece; V = p.v @ ob.M[:3, :3].T + ob.M[:3, 3]; q = V - o; C = np.stack([q @ x, q @ y, -(q @ z)], 1)
        if not ortho and C[:, 2].max() < .5: continue
        T, FI = [], []
        for i, g in enumerate(p.f): T += [(g[0], g[k], g[k + 1]) for k in range(1, len(g) - 1)]; FI += [i] * (len(g) - 2)
        T, FI = np.array(T), np.array(FI); N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); a = np.linalg.norm(N, axis=1); N = N / np.maximum(a, 1e-15)[:, None]; k = np.round(V * 25.4 / 2e-3).astype(np.int64); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); S = np.zeros((inv.max() + 1, 3))
        cols = {m: (coul(m) / 255) ** 2.2 for m in set(p.m)}; vn = {}
        for j in range(3): np.add.at(S, inv[T[:, j]], N * a[:, None])
        S /= np.maximum(np.linalg.norm(S, axis=1), 1e-15)[:, None]; d = C[:, 2] if not ortho else np.ones(len(C)); X = np.stack([W / 2 + foc * C[:, 0] / np.maximum(d, 1e-3), Hh / 2 - foc * C[:, 1] / np.maximum(d, 1e-3)], 1)
        for i, t in enumerate(T):
            if (C[t, 2] < .3).any() and not ortho: continue
            A_, B_, C_ = X[t]; x0, x1 = int(max(0, math.floor(min(A_[0], B_[0], C_[0])))), int(min(W - 1, math.ceil(max(A_[0], B_[0], C_[0])))); y0, y1 = int(max(0, math.floor(min(A_[1], B_[1], C_[1])))), int(min(Hh - 1, math.ceil(max(A_[1], B_[1], C_[1]))))
            if x1 < x0 or y1 < y0: continue
            det = (B_[0] - A_[0]) * (C_[1] - A_[1]) - (B_[1] - A_[1]) * (C_[0] - A_[0])
            if abs(det) < 1e-9: continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); w1 = ((gx - A_[0]) * (C_[1] - A_[1]) - (gy - A_[1]) * (C_[0] - A_[0])) / det; w2 = ((B_[0] - A_[0]) * (gy - A_[1]) - (B_[1] - A_[1]) * (gx - A_[0])) / det; w0 = 1 - w1 - w2; m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any(): continue
            nt += 1; iz = 1 / C[t, 2] if not ortho else C[t, 2]; D = w0 * iz[0] + w1 * iz[1] + w2 * iz[2]; D = 1 / D if not ortho else D; s = zb[y0:y1 + 1, x0:x1 + 1]; m &= D < s
            if grv:                                    # gravure : couleur et transparence de l'atlas
                if not m.any(): continue
                g_ = p.f[FI[i]]; uv = np.array(p.uv[FI[i]], float)[[g_.index(j) for j in t]]; q_ = [iz[j] * (w0, w1, w2)[j][m] for j in range(3)] if not ortho else [w0[m], w1[m], w2[m]]; som = q_[0] + q_[1] + q_[2]; uu = sum(uv[j, 0] * q_[j] for j in range(3)) / som; vv = sum(uv[j, 1] * q_[j] for j in range(3)) / som; AT = ATLAS[0]; px = AT[np.clip(((1 - vv) * AT.shape[0]).astype(int), 0, AT.shape[0] - 1), np.clip((uu * AT.shape[1]).astype(int), 0, AT.shape[1] - 1)]; z_ = im[y0:y1 + 1, x0:x1 + 1]; al = px[:, 3:4]; z_[m] = z_[m] * (1 - al) + px[:, :3] ** 2.2 * 1.5 * al; continue
            if not m.any(): continue
            n = N[i]; n3 = np.array([S[inv[j]] if S[inv[j]] @ n > .82 else n for j in t]); nn = w0[m][:, None] * n3[0] + w1[m][:, None] * n3[1] + w2[m][:, None] * n3[2]; nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-9)[:, None]; face = (N[i] @ (V[t[0]] - o) < 0) if not ortho else (N[i] @ z > 0); c = cols[p.m[FI[i]]]
            if not face:
                if not dos: continue
                s[m] = D[m]; im[y0:y1 + 1, x0:x1 + 1][m] = (1, 0, 1); continue
            e = .22 + sum(f_ * np.maximum(0, nn @ (np.array(l[0] * x + l[1] * y + l[2] * z) / np.linalg.norm(l))) for l, f_ in lum); s[m] = D[m]; im[y0:y1 + 1, x0:x1 + 1][m] = c * (e * 2.2)[:, None]
    im = np.clip(im, 0, 1) ** (1 / 2.2); im = im.reshape(taille[1], sur, taille[0], sur, 3).mean((1, 3)); os.makedirs(os.path.dirname(f), exist_ok=True); Image.fromarray((im * 255 + .5).astype(np.uint8)).save(f, quality=92); print("vue %s : %d triangles vus, %.0f s" % (os.path.basename(f), nt, time.time() - t0), flush=True)


def noir(o): return "_LUM" not in o.name


if __name__ == "__main__":
    import construit as CN
    a = sys.argv[1:]; CN.HAUTES = "haut" in a; CN.construit(); L = [o for o in OBJ if o.ou == ("HAUT" if "haut" in a else "BAS")]; tot = 0
    for o in L:
        tot += A.tris(o)
        if not o.get("copie"): r = topologie(o.piece); print("%-22s %s" % (o.name, {k: v for k, v in r.items() if v}))
    if "grav" in a: graves(CN); L += [o for o in OBJ if o.name.endswith(("_GRAV", "_GRAVURES"))]
    print("TOTAL %d triangles, %d objets" % (tot, len(L))); d = ICI + "../travail/images/"; V = [o for o in L if noir(o)] + ([o for o in OBJ if o.ou == "BAS" and o.name.endswith(("_VERRE", "_FOND"))] if "haut" in a else []); E, B = CN.E, CN.B; sansh = [o for o in V if not o.name.startswith("CEN_001")]
    if "oeil" in a: rend(V, R.OEIL, R.OEIL + np.array([-3.0, -9.5, 22.0]), 78, d + "e_oeil.jpg")
    if "face" in a: rend(V, E.p(0, 40, 800), E.p(0, 40), 40, d + "e_face.jpg", ortho=1000, taille=(1800, 620))
    for q in a:
        if q.startswith("gros:"): n, u, v, l, cap, site = q[5:].split(","); u, v, l, cap, site = map(float, (u, v, l, cap, site)); pl = dict(E=E, B=B, H=CN.HS)[n[0]]; c, s = math.radians(cap), math.radians(site); w = pl.n * math.cos(c) * math.cos(s) + pl.u * math.sin(c) * math.cos(s) + pl.v * math.sin(s); P0 = pl.p(u, v); rend(V if n[0] != "B" else sansh, P0 + w * l * 1.8 / 25.4, P0, 31, d + "g_%s.jpg" % n[1:], haut=pl.v, taille=(1200, 760))
