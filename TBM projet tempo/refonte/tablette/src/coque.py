# -*- coding: utf-8 -*-
"""Coque de la tablette en une seule peau continue : dos, arrondi, tranche, joint du verre et tour de l'ecran. Avant, le dos etait une plaque posee sur le cadre : leurs coins n'avaient pas le meme nombre de pans et laissaient deux trous de 6 x 3 mm.
Repere de la tablette, metres : x vers la droite de la page, z vers le haut, -y vers le pilote. Tous les anneaux ont leurs coins centres au meme point ; seul le rayon change (cotes relevees sur le modele de l'utilisateur)."""
import numpy as np
CX, CZ = .116, .076; G_, S_, R_, T_, V_ = "Aluminum • graphite", "Obsidian • seals", "Trim • anodized red", "Bevel • titanium", "Glass • black bezel"
#        rayon du coin, hauteur y (mm), matiere de la bande qui suit
ANNEAUX = {0: ((11.85, 5.70, G_), (12.80, 5.57, G_), (13.42, 5.15, G_), (13.82, 4.58, G_), (14.00, 3.87, G_), (14.00, -2.50, S_), (14.00, -2.90, R_), (13.98, -3.55, S_), (13.87, -3.90, T_), (13.52, -4.30, T_), (12.95, -4.47, S_), (12.60, -4.50, V_), (12.85, -4.74, V_), (12.57, -5.035, V_)),
           1: ((11.85, 5.70, G_), (13.42, 5.15, G_), (14.00, 3.87, G_), (14.00, -2.90, R_), (13.98, -3.55, T_), (12.95, -4.47, V_), (12.57, -5.035, V_))}
PANS = {0: 8, 1: 3}; BORD = (.1110, .0710, .0052)                                  # bord interieur du tour, cache sous la vitre de l'ecran (.122 x .082, coin .0078) et assez loin dessous pour qu'un regard rasant ne passe pas entre les deux


def anneau(r, y, n, cx=CX, cz=CZ):
    P = []
    for c, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1): a = np.radians(90 * c + 90 * i / n); P.append((sx * cx + r * np.cos(a), y, sz * cz + r * np.sin(a)))
    return P


def coque(q):
    """sommets, faces (quadrilateres, un polygone au dos), matiere par face"""
    n = PANS[q]; A = ANNEAUX[q]; V = [p for r, y, _ in A for p in anneau(r / 1000, y / 1000, n)] + anneau(BORD[2], A[-1][1] / 1000, n, *BORD[:2]); N = 4 * (n + 1); F, M = [tuple(range(N))[::-1]], ["Back • brushed aluminum"]
    for k in range(len(A)):
        for i in range(N): j = (i + 1) % N; F.append((k * N + i, k * N + j, (k + 1) * N + j, (k + 1) * N + i)); M.append(A[k][2])
    return np.array(V), F, M


def pastille(cote, c, l, h, s, m, n=4):
    """bouton en gelule sur la tranche : cote (axe 0 = droite, 2 = haut), centre (y, abscisse), longueur, largeur, saillie ; il part de l'interieur de la coque"""
    r = h / 2; e = .00022; B = []
    for dr, d in ((0, -.0002), (0, s - e), (-e, s)):
        for sg in (1, -1):
            for i in range(n + 1): a = np.radians(-90 + 180 * i / n) + (0 if sg > 0 else np.pi); B.append((sg * (l / 2 - r) + (r + dr) * np.cos(a), (r + dr) * np.sin(a), d))
    B = np.array(B); N = 2 * (n + 1); V = np.zeros((len(B), 3)); o = {0: .130, 2: .090}[cote]; V[:, cote] = o + B[:, 2]; V[:, 2 - cote] = c[1] + B[:, 0] * (1 if cote == 0 else -1) * -1; V[:, 1] = c[0] + B[:, 1]; F = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in (0, 1) for i in range(N)] + [tuple(range(2 * N, 3 * N))]
    f = F[-1]; g = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])
    if g[cote] < 0: F = [x[::-1] for x in F]
    return V, F, [m] * len(F)


def boutons():
    return [("Power  |  button", pastille(2, (.00055, -.0970), .0166, .0027, .00096, R_)), ("Volume  |  +", pastille(0, (.00055, .0550), .0114, .0028, .00097, "Aluminum • controls")), ("Volume  |  −", pastille(0, (.00055, .0390), .0114, .0028, .00097, "Aluminum • controls"))]


if __name__ == "__main__":
    import leger as L
    for q in (0, 1):
        V, F, M = coque(q); T = [t for f in F for t in L.triangule(V, f)]; X = V[np.array(T)]; vol = np.einsum("ij,ij->", X[:, 0], np.cross(X[:, 1], X[:, 2])) / 6; print("niveau", q, len(T), "triangles, volume %.1f cm3 (positif : faces dehors)" % (vol * 1e6))
    for n, (V, F, M) in boutons(): T = np.array([t for f in F for t in L.triangule(V, f)]); X = V[T]; print(n, len(T), (V.min(0) * 1000).round(2), (V.max(0) * 1000).round(2), "volume", np.einsum("ij,ij->", X[:, 0] - V.mean(0), np.cross(X[:, 1] - V.mean(0), X[:, 2] - V.mean(0))) / 6 * 1e9)
