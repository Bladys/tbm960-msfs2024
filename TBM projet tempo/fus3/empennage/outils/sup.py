# sup.py <pieces.pkl> <photo : n14|fhahf554|n961pg|n960dh|n330kt|fhahf22|...> x y a demi_l demi_h sortie [L=1000] [mode=trois|deux|un] [gamma=1] [sans=NOM,NOM] [seul=NOM,...] : photo | photo + contours verts | modele, autour d'un point 3D
import sys, json, pickle
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
Image.MAX_IMAGE_PIXELS = None
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; R0 = W + "/relecture_fus/travail_arriere/"
J = json.load(open(W + "/fuselage/src/photos_fus.json"))
def camera(k):
    if k == "n14": return json.load(open(R0 + "cam_n14.json")), W + "/fuselage/recherche/empennage/photos/aero25_833_960.jpg"
    if k == "fhahf22": return json.load(open(W + "/relecture_fus/travail_arriere_contre/cam_hf22.json")), W + "/fuselage/pointage/photos/fhahf22.jpg"
    return J["cameras"][k], W + "/fuselage/pointage/photos/%s.jpg" % k
_G = None
def contexte():
    global _G
    if _G is None:
        g = np.load(R0 + "geom.npz"); I = json.load(open(R0 + "geom_pieces.json")); P = g["P"]; m = np.isin(P, [i for i, x in enumerate(I) if x[1] != "EMPENNAGE" and (x[0].startswith("PEAU") or x[1] == "PEAU" or x[0].startswith("EQ_"))]); F = g["F"][m]; _G = dict(V=g["V"].astype(float), T=F, N=g["N"][F].astype(float), P=P[m], noms=[x[0] for x in I])
    return _G
def scene(pkl, sans=(), seul=None):
    L = pickle.load(open(pkl, "rb")) if isinstance(pkl, str) else pkl; V, T, N, C, Q, noms = [], [], [], [], [], []; o = 0
    if seul is None:
        g = contexte(); V.append(g["V"]); T.append(g["T"]); N.append(g["N"]); C.append(np.tile([188, 190, 194], (len(g["T"]), 1))); Q.append(g["P"].astype(int)); noms = list(g["noms"]); o = len(g["V"])
    for r in L:
        if any(r["nom"].startswith(s) for s in sans) or (seul and not any(r["nom"].startswith(s) for s in seul)): continue
        V.append(r["V"]); T.append(r["T"] + o); N.append(r["N"]); C.append(r["C"]); Q.append(np.full(len(r["T"]), len(noms))); noms.append(r["nom"]); o += len(r["V"])
    return np.concatenate(V), np.concatenate(T), np.concatenate(N), np.concatenate(C).astype(float), np.concatenate(Q), noms
def trame(V, T, R, pos, f, cx, cy, w, h):
    Xc = (V - pos) @ np.asarray(R).T; z = Xc[:, 2]; u = cx + f * Xc[:, 0] / np.maximum(z, 1e-3); v = cy + f * Xc[:, 1] / np.maximum(z, 1e-3); Tr = np.arange(len(T)); ok = (z[T] > 5).all(1); T, Tr = T[ok], Tr[ok]; U, Q = u[T], v[T]; ok = (U.max(1) >= 0) & (U.min(1) <= w) & (Q.max(1) >= 0) & (Q.min(1) <= h); T, Tr, U, Q = T[ok], Tr[ok], U[ok], Q[ok]
    i0 = np.clip(np.ceil(U.min(1) - .5), 0, w).astype(int); i1 = np.clip(np.floor(U.max(1) - .5) + 1, 0, w).astype(int); j0 = np.clip(np.ceil(Q.min(1) - .5), 0, h).astype(int); j1 = np.clip(np.floor(Q.max(1) - .5) + 1, 0, h).astype(int); nx, ny = i1 - i0, j1 - j0
    D = (U[:, 1] - U[:, 0]) * (Q[:, 2] - Q[:, 0]) - (U[:, 2] - U[:, 0]) * (Q[:, 1] - Q[:, 0]); ok = (nx > 0) & (ny > 0) & (np.abs(D) > 1e-9); T, Tr, U, Q, i0, j0, nx, ny, D = (t[ok] for t in (T, Tr, U, Q, i0, j0, nx, ny, D)); Z = 1 / z[T]
    zb = np.zeros(w * h); tr = np.full(w * h, -1, np.int64); ba = np.zeros((w * h, 3), np.float32); s = np.maximum(nx, ny); bas = 0
    for L in (1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128, 256, 512, 1024, 4096):
        k = np.nonzero((s > bas) & (s <= L))[0]; bas = L
        if not len(k): continue
        lot = max(1, int(4e6 // (L * L)))
        for c in range(0, len(k), lot):
            q = k[c:c + lot]; gx, gy = np.meshgrid(np.arange(min(L, int(nx[q].max()))), np.arange(min(L, int(ny[q].max())))); gx, gy = gx.ravel()[None], gy.ravel()[None]; a, b = np.nonzero((gx < nx[q][:, None]) & (gy < ny[q][:, None])); t = q[a]; X = i0[t] + gx[0][b]; Y = j0[t] + gy[0][b]; x, y = X + .5, Y + .5
            U_, Q_, D_ = U[t], Q[t], D[t]; w1 = ((x - U_[:, 0]) * (Q_[:, 2] - Q_[:, 0]) - (U_[:, 2] - U_[:, 0]) * (y - Q_[:, 0])) / D_; w2 = ((U_[:, 1] - U_[:, 0]) * (y - Q_[:, 0]) - (x - U_[:, 0]) * (Q_[:, 1] - Q_[:, 0])) / D_; w0 = 1 - w1 - w2; ok = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not ok.any(): continue
            t, X, Y = t[ok], X[ok], Y[ok]; B = np.stack([w0[ok], w1[ok], w2[ok]], 1); iz = (B * Z[t]).sum(1); p = Y * w + X; o = np.lexsort((iz, p)); p, iz, t, B = p[o], iz[o], t[o], B[o]; der = np.r_[p[1:] != p[:-1], True]; p, iz, t, B = p[der], iz[der], t[der], B[der]; g = iz > zb[p]; p, iz, t, B = p[g], iz[g], t[g], B[g]; zb[p] = iz; tr[p] = t; ba[p] = B
    ok = tr >= 0; Bp = ba * 0; Bp[ok] = ba[ok] * Z[tr[ok]]; Bp[ok] /= Bp[ok].sum(1)[:, None]; tri = np.full(w * h, -1, np.int64); tri[ok] = Tr[tr[ok]]; return zb, tri, Bp
def image(sc, R, pos, f, cx, cy, w, h, ss=1, lum=(.45, .8, .35), fond=(150, 165, 180)):
    V, T, N, C, Q, noms = sc; pos = np.array(pos, float); zb, tri, B = trame(V, T, R, pos, f * ss, cx * ss, cy * ss, w * ss, h * ss); ok = tri >= 0; n = np.zeros((len(tri), 3)); n[ok] = (N[tri[ok]] * B[ok][..., None]).sum(1); n[ok] /= np.maximum(np.linalg.norm(n[ok], axis=1), 1e-9)[:, None]; I = np.zeros((len(tri), 3)); I[:] = fond; pc = np.full(len(tri), -1); pc[ok] = Q[tri[ok]]
    X = (V[T[tri[ok]]] * B[ok][..., None]).sum(1); vue = pos - X; vue /= np.linalg.norm(vue, axis=1)[:, None]; l = np.array(lum, float); l /= np.linalg.norm(l); m = n[ok]; m = m * np.where((m * vue).sum(1) < 0, -1.0, 1.0)[:, None]; d = np.clip(m @ l, 0, 1); hv = l + vue; hv /= np.linalg.norm(hv, axis=1)[:, None]; sp = np.clip((m * hv).sum(1), 0, 1) ** 50; I[ok] = np.clip(C[tri[ok]] * ((.42 + .2 * m[:, 1]) + .55 * d)[:, None] + 60 * sp[:, None] + 6, 0, 255); I = I.reshape(h * ss, w * ss, 3)
    if ss > 1: I = I.reshape(h, ss, w, ss, 3).mean((1, 3))
    return Image.fromarray(I.clip(0, 255).astype(np.uint8)), zb.reshape(h * ss, w * ss), pc.reshape(h * ss, w * ss), n.reshape(h * ss, w * ss, 3), np.where(ok[:, None], C[np.maximum(tri, 0)], 0).reshape(h * ss, w * ss, 3)
def traits(pc, zb, n, al, sn=.4, sz=.004):
    e = np.zeros(pc.shape, bool)
    for ax in (0, 1):
        a = [slice(None)] * 2; b = [slice(None)] * 2; a[ax] = slice(1, None); b[ax] = slice(None, -1); a, b = tuple(a), tuple(b); z = np.abs(zb[a] - zb[b]) / np.maximum(np.maximum(zb[a], zb[b]), 1e-9) > sz; k = z | (np.abs(al[a] - al[b]).max(-1) > 40) | (np.linalg.norm(n[a] - n[b], axis=-1) > sn); e[a] |= k
    return e
def redresse(C, fic, x0, y0, x1, y1, L, gamma=1.0):
    I = np.asarray(Image.open(fic).convert("RGB")).astype(np.float32); H = int(round(L * (y1 - y0) / (x1 - x0))); X, Y = np.meshgrid((np.arange(L) + .5) * (x1 - x0) / L + x0, (np.arange(H) + .5) * (y1 - y0) / H + y0); g = C["f"]; cx, cy = C["w"] / 2, C["h"] / 2; ux, uy = (X - cx) / g, (Y - cy) / g; k = 1 + C["k1"] * (ux ** 2 + uy ** 2); ex, ey = I.shape[1] / C["w"], I.shape[0] / C["h"]; px, py = (cx + g * ux * k) * ex - .5, (cy + g * uy * k) * ey - .5
    o = np.stack([map_coordinates(I[..., i], [py, px], order=1, cval=128) for i in range(3)], -1); o = 255 * np.clip(o / 255, 0, 1) ** (1 / gamma) if gamma != 1 else o; return Image.fromarray(o.clip(0, 255).astype(np.uint8))
def ideal(C, X): q = (np.asarray(X, float).reshape(-1, 3) - np.array(C["pos"])) @ np.array(C["R"]).T; return np.stack([C["w"] / 2 + C["f"] * q[:, 0] / q[:, 2], C["h"] / 2 + C["f"] * q[:, 1] / q[:, 2]], 1), q[:, 2]
def empile(L, vert, g=6):
    O = Image.new("RGB", (max(i.width for i in L) if vert else sum(i.width + g for i in L), sum(i.height + g for i in L) if vert else max(i.height for i in L)), (255, 0, 255)); p = 0
    for i in L: O.paste(i, (0, p) if vert else (p, 0)); p += (i.height if vert else i.width) + g
    return O
def planche(sc, k, c, dl, dh, L=1000, gamma=1.0, vert=None, dx=0., dy=0., mode="trois"):
    """dx, dy : recalage local en pixels de la photo (le modele est deplace d'autant)"""
    C, fic = camera(k); (uv,), (z,) = ideal(C, [c]); s = C["f"] / z; x0, y0, x1, y1 = uv[0] - dl * s, uv[1] - dh * s, uv[0] + dl * s, uv[1] + dh * s; a = redresse(C, fic, x0, y0, x1, y1, L, gamma); q = L / (x1 - x0); H = a.height; r = image(sc, np.array(C["R"]), C["pos"], C["f"] * q, (C["w"] / 2 - x0 + dx) * q, (C["h"] / 2 - y0 + dy) * q, L, H); e = traits(*r[1:3], r[3], r[4]); b = np.asarray(a).copy(); b[e] = (0, 255, 60); m = image(sc, np.array(C["R"]), C["pos"], C["f"] * q, (C["w"] / 2 - x0 + dx) * q, (C["h"] / 2 - y0 + dy) * q, L, H, 2)[0]; print("%s : %.1f px/po sur la photo, %.1f ici" % (k, s, L / 2 / dl)); I = {"trois": [a, Image.fromarray(b), m], "deux": [a, Image.fromarray(b)], "un": [Image.fromarray(b)], "pm": [a, m]}[mode]; return empile(I, vert if vert is not None else dl > 1.6 * dh)
if __name__ == "__main__":
    s = [a for a in sys.argv[1:] if "=" not in a]; o = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); sc = scene(s[0], tuple(t for t in o.get("sans", "").split(",") if t), o["seul"].split(",") if "seul" in o else None); planche(sc, s[1], [float(t) for t in s[2:5]], float(s[5]), float(s[6]), int(o.get("L", 1000)), float(o.get("gamma", 1)), None if "vert" not in o else o["vert"] == "1", float(o.get("dx", 0)), float(o.get("dy", 0)), o.get("mode", "trois")).save(s[7], quality=92)
