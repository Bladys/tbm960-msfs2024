import sys, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
import numpy as np
from mes_fen import M, T, U, PH, proj, densifie
from cale_fen import X3, rayons, courbe_lisse
R = json.load(open(U + "outils/fen_releve.json"))
def cercle_local(P, i, w):
    """rayon du cercle au mieux d'un arc de demi-longueur w autour du point i, dans le plan tangent"""
    X = X3(P); N = M.nm(P[i:i + 1, 0], P[i:i + 1, 1])[0]; L = np.linalg.norm(np.roll(X, -1, 0) - X, axis=1); n = len(P); I = [i]; s = 0; j = i
    while s < w: s += L[j % n]; j += 1; I.append(j % n)
    s = 0; j = i
    while s < w: j -= 1; s += L[j % n]; I.insert(0, j % n)
    # developpement : chaque pas est ramene dans le plan (cap par la courbure geodesique)
    k = rayons(P); Q = [np.zeros(2)]; cap = 0.0
    for a, b in zip(I[:-1], I[1:]): Q.append(Q[-1] + L[a] * np.array([np.cos(cap), np.sin(cap)])); cap += k[b] * (L[a] + L[b]) / 2
    Q = np.array(Q); A = np.c_[2 * Q, np.ones(len(Q))]; c = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]; return float(np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2))
for nom, P in (("FEN actuel", densifie(M.FEN, .12)), ("N2PD", courbe_lisse(np.array(R["n2pd"]["qv"]), .2)), ("N960DH", courbe_lisse(np.array(R["n960dh"]["qv"]), .3)), ("HAHF", courbe_lisse(np.array(R["hahf651"]["qv"]), .3))):
    i = int(P[:, 0].argmax()); print("%-12s bout exterieur (%.2f, %.2f)" % (nom, *P[i]), " ".join("w %.1f : %.2f in" % (w, cercle_local(P, i, w)) for w in (.6, .9, 1.2, 1.6, 2.0, 2.5)))
# dans l'image N2PD : rayon du bord en pixels, au meme endroit
for nom, k in (("n2pd", 83.1), ("n960dh", 18.7), ("hahf651", 13.0)):
    Y = np.array(R[nom]["Y"]); n = len(Y); f = np.fft.fftfreq(n) * n; l = np.linalg.norm(np.roll(Y, -1, 0) - Y, axis=1).mean() / k; g = np.exp(-2 * (np.pi * f * .3 / l / n) ** 2); z = np.fft.ifft(np.fft.fft(Y[:, 0] + 1j * Y[:, 1]) * (1 - (1 - g) ** 2)); Z = np.stack([z.real, z.imag], 1) / k; i = int(Z[:, 0].argmax()); r = []
    for w in (.6, .9, 1.2, 1.6): m = int(round(w / l)); Q = Z[np.arange(i - m, i + m + 1) % n]; A = np.c_[2 * Q, np.ones(len(Q))]; A[:, :2] -= 0; c = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]; r.append("w %.1f : %.2f" % (w, np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)))
    I = np.array(R[nom]["I"]) / k; j = int(I[:, 0].argmax()); r2 = []
    for w in (.6, .9, 1.2, 1.6): m = int(round(w / l)); Q = I[np.arange(j - m, j + m + 1) % n]; A = np.c_[2 * Q, np.ones(len(Q))]; c = np.linalg.lstsq(A, (Q ** 2).sum(1), rcond=None)[0]; r2.append("w %.1f : %.2f" % (w, np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)))
    print(nom, "dans l'image, rayon apparent (in, echelle le long de l'aile) photo :", " ".join(r), "| modele :", " ".join(r2))
