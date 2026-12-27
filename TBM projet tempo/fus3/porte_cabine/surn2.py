# aretes vives du modele ouvert, projetees sur N2PD (seuil_n2pd.png) agrandi
import numpy as np, sys
from PIL import Image, ImageDraw
import n2
O = n2.W + "fus3/porte_cabine/"
def aretes(V, T, deg=28):
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]).astype(float); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    K = np.round(V * 500).astype(np.int64); _, inv = np.unique(K, axis=0, return_inverse=True); inv = inv.ravel(); U = inv[T]; E = np.concatenate([U[:, [0, 1]], U[:, [1, 2]], U[:, [2, 0]]]); G = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); f = np.tile(np.arange(len(T)), 3); E = np.sort(E, 1); k = E[:, 0] * (inv.max() + 1) + E[:, 1]; o = np.argsort(k, kind="stable"); k, G, f = k[o], G[o], f[o]; i = np.nonzero(k[1:] == k[:-1])[0]; c = (N[f[i]] * N[f[i + 1]]).sum(1); v = c < np.cos(np.radians(deg)); return V[G[i[v]]]
def carte(npz, noms, cadre, z, f, deg=28, plus=(), nu=True):
    D = np.load(O + npz); im = Image.open(n2.V + "seuil_n2pd.png").convert("RGB").crop(cadre).resize(((cadre[2] - cadre[0]) * z, (cadre[3] - cadre[1]) * z), 3); a = im.copy(); d = ImageDraw.Draw(im); col = [(0, 255, 0), (255, 60, 60), (255, 255, 0), (0, 255, 255), (255, 0, 255), (255, 160, 0), (120, 160, 255)]
    for j, p in enumerate(noms):
        for n in D["noms"]:
            n = str(n)
            if not n.startswith(p): continue
            A = aretes(D["v_" + n], D["t_" + n], deg); P = (n2.proj(A.reshape(-1, 3)).reshape(-1, 2, 2) - [cadre[0], cadre[1]]) * z
            for s in P: d.line([tuple(s[0]), tuple(s[1])], fill=col[j % len(col)], width=1)
    for X, c in plus:
        P = (n2.proj(X) - [cadre[0], cadre[1]]) * z; d.line([tuple(p) for p in P], fill=c, width=2)
    R = Image.new("RGB", (im.width, im.height * (2 if nu else 1))); R.paste(im, (0, 0)); R.paste(a, (0, im.height)) if nu else None; R.save(O + f, quality=90); print(R.size)
if __name__ == "__main__":
    carte("m_base_ouvert.npz", ["ESC_LIMON", "PC_SEUIL", "ESC_PALIERS", "PC_GACHES", "ESC_PALIER", "PEAU_MI_G", "KARMAN_CARENAGE_AR"], (200, 1230, 960, 1480), 3, "n2_a.jpg")
