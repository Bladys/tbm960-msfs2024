# rendu logiciel de la jambe avec les cameras calees des photos ; cale.py vue etat x0 y0 x1 y1 zoom sortie [options]
import sys, os, numpy as np
sys.dont_write_bytecode = True
R0 = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'; os.environ.setdefault("FAMILLE", "aile")
sys.path[:0] = [R0 + 'travail/aile/jambe', R0 + 'commun', R0 + 'aile']
import redresse as rd
import mouvement as K, cotes_aile as G, famille as FA, finitions as FI
from PIL import Image, ImageDraw
BASE = np.array([G.X_JAMBE, G.Y_BAS_FUT, G.A_JAMBE]); D = rd.D; Z = None
def charge(f=R0 + 'travail/aile/jambe/jambe.npz'):
    global Z; Z = dict(np.load(f)); return Z
def pose(etat, sans=()):
    """triangles (n,3,3) et normales en repere jambe (u, d, h), avion pose : la jambe reste verticale"""
    e = {**K.CLES, **etat}; M = K.etat(**e); T, N = Z["T"].copy(), Z["N"].copy()
    for i, g in enumerate(Z["groupes"]):
        k = Z["G"] == i
        if not k.any(): continue
        if g in K.CHAINES: T[k] = K.deforme(g, e[K.CHAINES[g]["cle"]], T[k].reshape(-1, 3), M).reshape(-1, 3, 3); continue
        m = M[g]; T[k] = T[k] @ m[:3, :3].T + m[:3, 3]; N[k] = N[k] @ m[:3, :3].T
    q = np.array([not any(n.startswith(s) for s in sans) for n in Z["noms"]])[Z["O"]]; P = T - BASE; return P[q][:, :, [0, 2, 1]], N[q][:, :, [0, 2, 1]], Z["M"][q], Z["O"][q]
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055)
TOUT = {**FI.F, **FA.FINITIONS}
def couleur(m):
    for k in sorted(TOUT, key=len, reverse=True):
        if k in m.lower(): return np.array(TOUT[k][0])
    return np.array([.5, .5, .5])
def raster(px, z, N, M, O, W, H, lum):
    """px (n,3,2), z (n,3) profondeur croissante en s'eloignant"""
    C = np.array([couleur(str(m)) for m in Z["matieres"]]); img = np.zeros((H, W, 3), np.float32); prof = np.full((H, W), 1e9, np.float32); ident = np.full((H, W), -1, np.int32); nor = np.zeros((H, W, 3), np.float32)
    lo = np.floor(px.min(1)).astype(int); hi = np.ceil(px.max(1)).astype(int); ok = (hi[:, 0] >= 0) & (lo[:, 0] < W) & (hi[:, 1] >= 0) & (lo[:, 1] < H) & np.isfinite(px).all((1, 2))
    A = px[:, 1] - px[:, 0]; B = px[:, 2] - px[:, 0]; det = A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0]; ok &= np.abs(det) > 1e-9
    for i in np.nonzero(ok)[0]:
        x0, y0 = max(lo[i, 0], 0), max(lo[i, 1], 0); x1, y1 = min(hi[i, 0] + 1, W), min(hi[i, 1] + 1, H)
        X = np.arange(x0, x1) + .5 - px[i, 0, 0]; Y = (np.arange(y0, y1) + .5 - px[i, 0, 1])[:, None]; u = (X * B[i, 1] - Y * B[i, 0]) / det[i]; v = (Y * A[i, 0] - X * A[i, 1]) / det[i]; k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        if not k.any(): continue
        d = z[i, 0] + u * (z[i, 1] - z[i, 0]) + v * (z[i, 2] - z[i, 0]); s = prof[y0:y1, x0:x1]; k &= d < s
        if not k.any(): continue
        s[k] = d[k]; ident[y0:y1, x0:x1][k] = O[i]; n = N[i, 0] + u[..., None] * (N[i, 1] - N[i, 0]) + v[..., None] * (N[i, 2] - N[i, 0]); n = n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); nor[y0:y1, x0:x1][k] = n[k]; img[y0:y1, x0:x1][k] = C[M[i]] * np.clip(.35 + .65 * (n @ lum), .12, 1.0)[k][:, None]
    return srgb(img), prof, ident, nor
def bords(prof, ident, nor, ez=.35, en=.55):
    b = np.zeros(prof.shape, bool)
    for ax in (0, 1):
        a = [slice(None)] * 2; c = [slice(None)] * 2; a[ax] = slice(1, None); c[ax] = slice(None, -1); a, c = tuple(a), tuple(c); e = (np.abs(prof[a] - prof[c]) > ez) | (ident[a] != ident[c]) | ((nor[a] * nor[c]).sum(-1) < en) & (ident[a] >= 0); b[c] |= e
    return b
def camera(vue):
    if vue == "b":
        f, n, A, s, o = rd.CB; h0 = rd.H0B
        def pj(P): q = o + P[..., :1] * n + P[..., 1:2] * A + (P[..., 2:3] + h0) * s; return np.stack([750 + f * q[..., 0] / q[..., 2], 500.5 - f * q[..., 1] / q[..., 2]], -1), q[..., 2]
        return pj, D + 'photos/daher_trappe_basse_b.jpg', norme(-o)
    if vue == "e":
        import cam_e as CE; q = np.load(R0 + 'travail/aile/jambe/cam_e.npy')[:7]
        def pj(P): a, z = CE.pj(np.asarray(P)[..., [0, 2, 1]].reshape(-1, 3), q); return a.reshape(P.shape[:-1] + (2,)), z.reshape(P.shape[:-1])
        return pj, D + 'photos/daher_trappe_basse_e.jpg', None
    if vue == "g":
        cg = rd.cg; V = rd.V; Rm = cg.base(V[:3])
        def pj(P): Q = P + np.array([0, 0, rd.H0G]); c = V[3:6] + Q @ Rm.T; return np.stack([cg.CX + V[6] * 1000 * c[..., 0] / c[..., 2], cg.CY + V[6] * 1000 * c[..., 1] / c[..., 2]], -1), c[..., 2]
        return pj, D + 'gowx/gowx_p11_img1.jpeg', None
    if vue == "avex":
        import avex as AX; q = np.load(R0 + 'travail/aile/jambe/avex_cam.npy'); C_ = AX.cam(q)
        def pj(P): X = np.asarray(P)[..., [0, 2, 1]].reshape(-1, 3); return C_[0](X).reshape(P.shape[:-1] + (2,)), (-(X - C_[1]) @ C_[2]).reshape(P.shape[:-1])
        return pj, R0 + 'travail/aile/jambe/ref/avex_arr.png', None
    if vue in ("face", "face_d"):                         # AOPA redressee, 64 px/in, u -4..6, h 12..-8
        dx = 0 if vue == "face" else 650
        return (lambda P: (np.stack([dx + (P[..., 0] + 4) * 64, (12 - P[..., 2]) * 64], -1), -P[..., 1])), R0 + 'travail/aile/jambe/ref/aopa_grille.png', None
    if vue == "cote": return (lambda P: (np.stack([(19 - P[..., 1]) * 56, (19.5 - P[..., 2]) * 56], -1), -P[..., 0])), R0 + 'travail/aile/jambe/ref/g_cote_x065.png', None
def norme(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def fais(vue, etat, boite, zoom, sortie, sans=(), mode="tout"):
    pj, photo, _ = camera(vue); x0, y0, x1, y1 = boite; P, N, M, O = pose(etat, sans); px, z = pj(P); px = (px - np.array([x0, y0])) * zoom; W, H = int((x1 - x0) * zoom), int((y1 - y0) * zoom)
    lum = norme(dict(b=(-.55, .75, .55), g=(.8, .3, .4), face=(-.3, .9, .4), face_d=(-.3, .9, .4), cote=(.9, .3, .4), e=(.7, .6, .4), avex=(.2, -.7, .6))[vue]); img, prof, ident, nor = raster(px, z, N, M, O, W, H, lum); I = Image.open(photo).convert("RGB").crop((int(x0), int(y0), int(x1), int(y1))).resize((W, H), Image.LANCZOS); F = np.asarray(I, float) / 255
    r = np.where((ident >= 0)[..., None], img, .55); b = bords(prof, ident, nor); s = F.copy(); s[b] = (0, .95, 1); bb = b.copy(); bb[1:] |= b[:-1]; bb[:, 1:] |= b[:, :-1]; s = F.copy(); s[bb] = (0, .9, 1)
    pans = dict(tout=[F, s, r], trace=[s], cote=[F, r], deux=[s, r])[mode]; Q = np.concatenate([np.pad(p, ((0, 0), (0, 6), (0, 0)), constant_values=1) for p in pans], 1); Image.fromarray((Q.clip(0, 1) * 255).astype(np.uint8)).save(sortie); print(sortie, Q.shape[1], Q.shape[0]); return ident, prof
if __name__ == "__main__":
    A = sys.argv[1:]; O = dict(a.split("=", 1) for a in A if "=" in a); charge(R0 + 'travail/aile/jambe/' + O.get("npz", "jambe.npz")); S = R0 + 'travail/aile/jambe/vues/'
    for v in A:
        if "=" in v: continue
        if v == "b": fais("b", dict(amorti=float(O.get("amorti", .64))), tuple(float(q) for q in O.get("boite", "560,200,860,560").split(",")), float(O.get("zoom", 3)), S + "cal_b%s.png" % O.get("nom", ""), tuple(O.get("sans", "?").split(",")), O.get("mode", "tout"))
        if v == "g": fais("g", dict(amorti=float(O.get("amorti", 1))), tuple(float(q) for q in O.get("boite", "560,120,1379,776").split(",")), float(O.get("zoom", 1.6)), S + "cal_g%s.png" % O.get("nom", ""), tuple(O.get("sans", "?").split(",")), O.get("mode", "deux"))
        if v == "e": fais("e", dict(amorti=float(O.get("amorti", .85))), tuple(float(q) for q in O.get("boite", "340,340,560,570").split(",")), float(O.get("zoom", 4)), S + "cal_e%s.png" % O.get("nom", ""), tuple(O.get("sans", "?").split(",")), O.get("mode", "tout"))
        if v == "avex": fais("avex", dict(amorti=.794), tuple(float(q) for q in O.get("boite", "60,240,560,1428").split(",")), float(O.get("zoom", 1.2)), S + "cal_avex%s.png" % O.get("nom", ""), tuple(O.get("sans", "?").split(",")), O.get("mode", "deux"))
        if v == "face": fais("face", dict(amorti=.8), (0, 0, 640, 1280), 1, S + "cal_face.png", tuple(O.get("sans", "?").split(",")), "tout")
        if v == "face_d": fais("face_d", dict(amorti=.8), (650, 0, 1290, 1280), 1, S + "cal_face_d.png", tuple(O.get("sans", "?").split(",")), "tout")
        if v == "cote": fais("cote", dict(amorti=0), (0, 0, 1400, 1260), 1, S + "cal_cote.png", tuple(O.get("sans", "?").split(",")), "deux")
