# releve du bord de la glace dans la photo N2PD : FEN projete, puis bord blanc/noir cherche le long de la normale ; ramene en (q, v)
import sys, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
import numpy as np, surf_saumon as SS
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.optimize import least_squares
U = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/"
M = SS.charge(); T = M.T; PH = json.load(open(U + "../ailerons/outils/photos_saumon.json"))["cameras"]
R0 = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
FIC = dict(n2pd=R0 + "equipements/n2pd_930_left_lamp_bay_1920.jpg", hahf651=R0 + "photos_videos/TBM960_F-HAHF_2023-05_EBACE_EB237651_3840.jpg", n960dh=R0 + "photos_videos/TBM960_N960DH_2023-07-29_3840.jpg")
def proj(c, X): d = (np.asarray(X) - np.array(c["pos"])) @ np.array(c["R"]).T; return c["f"] * d[..., :2] / d[..., 2:3] + [c["w"] / 2, c["h"] / 2]
def densifie(C, pas):
    C = np.asarray(C, float); D = np.vstack([C, C[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]; n = int(round(L[-1] / pas)); s = np.arange(n) * L[-1] / n; return np.stack([np.interp(s, L, D[:, i]) for i in (0, 1)], 1)
def lisse_ferme(P, sig):
    n = len(P); k = np.fft.fftfreq(n) * n; g = np.exp(-2 * (np.pi * k * sig / n) ** 2); return np.real(np.fft.ifft(np.fft.fft(P[:, 0] + 1j * P[:, 1]) * g)).reshape(-1), None
def releve(nom, C, portee, sig, poids):
    c = PH[nom]; im = np.asarray(Image.open(FIC[nom]).convert("RGB"), float); assert im.shape[1] == c["w"], im.shape
    g = gaussian_filter(im.mean(2), sig); X = M.pt(C[:, 0], C[:, 1]); I = proj(c, X); t = np.roll(I, -1, 0) - np.roll(I, 1, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([t[:, 1], -t[:, 0]], 1); ce = I.mean(0); s = np.sign(((I - ce) * n).sum(1)); 
    a = .5 * float((I[:, 0] * np.roll(I[:, 1], -1) - np.roll(I[:, 0], -1) * I[:, 1]).sum()); n = n * (1 if a > 0 else -1)      # normale sortante dans l'image
    h = np.arange(-portee, portee + .25, .25); S = I[:, None] + h[None, :, None] * n[:, None]; Z = map_coordinates(g, [S[..., 1], S[..., 0]], order=1, mode="nearest"); G = np.gradient(Z, axis=1)      # monte vers l'exterieur blanc
    cout = -np.maximum(G, 0) + poids * (h[None] / portee) ** 2; k = len(h); m = len(I); J = 6; pen = .02 * np.arange(-J, J + 1) ** 2
    D = np.concatenate([cout, cout], 0); A = np.full(D.shape, 1e9); B = np.zeros(D.shape, int); A[0] = D[0]
    for i in range(1, len(D)):
        c_ = np.stack([np.r_[np.full(max(-j, 0), 1e9), A[i - 1][max(j, 0):k + min(j, 0)], np.full(max(j, 0), 1e9)] + pen[j + J] for j in range(-J, J + 1)]); b = c_.argmin(0); A[i] = D[i] + c_[b, np.arange(k)]; B[i] = b - J
    j = int(A[-1].argmin()); W = [j]
    for i in range(len(D) - 1, 0, -1): j = int(np.clip(j + B[i][j], 0, k - 1)); W.append(j)
    W = np.array(W[::-1]); W = np.r_[W[m:m + m // 2], W[m // 2:m]] if m > 3 else W[:m]
    e = h[W]; Y = I + e[:, None] * n; return c, im, I, n, e, Y, G[np.arange(m), W]
def lever(c, Y, C0):
    """pixels -> (q, v) sur la peau, partant de C0"""
    x = np.array(C0, float)
    for _ in range(25):
        f = proj(c, M.pt(x[:, 0], x[:, 1])) - Y; d = 1e-3; a = (proj(c, M.pt(x[:, 0] + d, x[:, 1])) - Y - f) / d; b = (proj(c, M.pt(x[:, 0], x[:, 1] + d)) - Y - f) / d; det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; det = np.where(np.abs(det) < 1e-3, 1e-3, det); dx = np.stack([-(f[:, 0] * b[:, 1] - f[:, 1] * b[:, 0]) / det, -(a[:, 0] * f[:, 1] - a[:, 1] * f[:, 0]) / det], 1); x = x + np.clip(dx, -.3, .3)
    return x, np.linalg.norm(proj(c, M.pt(x[:, 0], x[:, 1])) - Y, axis=1)
if __name__ == "__main__":
    C = densifie(M.FEN, .12); print("FEN", len(M.FEN), "points, densifie", len(C), "aire (u,v)", round(abs(T.aire(M.uvq(M.FEN))), 2))
    R = {}
    for nom, po, sg, pd in (("n2pd", 45, 1.6, 4.0), ("hahf651", 9, .8, 3.0), ("n960dh", 8, .8, 3.0)):
        c, im, I, n, e, Y, G = releve(nom, C, po, sg, pd); x, r = lever(c, Y, C); R[nom] = dict(I=I.tolist(), Y=Y.tolist(), qv=x.tolist(), grad=G.tolist(), e=e.tolist()); ech = np.linalg.norm(proj(c, M.pt(239., 0.)) - proj(c, M.pt(240., 0.)))
        print(nom, "echelle %.1f px/in ; ecart photo - modele : moyen %.1f px, abs %.1f, max %.1f ; gradient mini %.1f ; reste du lever %.2f px" % (ech, e.mean(), np.abs(e).mean(), np.abs(e).max(), G.min(), r.max()))
        k = 1 if nom == "n2pd" else 6; x0, y0 = np.floor(I.min(0) - 60 / k * 2).astype(int); x1, y1 = np.ceil(I.max(0) + 60 / k * 2).astype(int); v = Image.fromarray(im.astype(np.uint8)).crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); d = ImageDraw.Draw(v)
        for P, col in ((I, (0, 160, 255)), (Y, (255, 0, 0))): q = [tuple((p - [x0, y0]) * k) for p in P]; d.line(q + q[:1], fill=col, width=2)
        v.save(U + "vues/fen_%s.png" % nom)
    R["C"] = C.tolist(); json.dump(R, open(U + "outils/fen_releve.json", "w"))
