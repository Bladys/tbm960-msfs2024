import math, importlib, numpy as np
import cotes_fuselage as F, surface_fuselage as S, tolerie as T, maille_peau as MP, pieces_fus_peau as PP
PI = math.pi
def trous_panneau(tr, cote):
    k = T.Carte(PP.T0[cote]); a0, a1 = F.STATIONS[tr]; H, N = [], []
    for n in PP.OUVERTURES.get(cote, []):
        q, c = PP.trou_de(n)
        if a1 < c[:, 1].mean() < a0: H.append(k.de_theta(np.stack([T.tour(q.theta(c[:, 0], c[:, 1])), c[:, 1]], 1))); N.append(n)
    if tr == "AV" and cote == "V": w = np.linspace(0, 2 * PI, 25)[:-1]; H.append(k.dessous(np.stack([PP.PURGE[0] + PP.PURGE[2] * np.cos(w), PP.PURGE[1] + PP.PURGE[2] * np.sin(w)], 1))); N.append("purge")
    C = T.propre(T.direct(k.de_theta(PP.contour_panneau(tr, cote))))
    for n, P in PP._trous_modules():
        c = k.de_theta(P)
        if a1 < c[:, 1].min() and c[:, 1].max() < a0 and T.dedans(c, C).all(): H.append(c); N.append(n)
    M = importlib.import_module("trous_fus_porte_pilote").fusionne(H); L = []
    for m in M:
        i = [j for j, h in enumerate(H) if T.dedans(h.mean(0)[None], m)[0]]; nom = max(i, key=lambda j: np.ptp(H[j], 0).prod()) if i else 0; L.append((N[nom], np.stack([k.theta(m[:, 0], m[:, 1]), m[:, 1]], 1)))
    return L
def panneau_peau(nom, tr, cote, maille=None, dos=True):
    enc = ar = None
    if tr == "AV" and cote == "V":
        C = PP.bord_puits(); t = S.theta_x(C[:, 0], C[:, 1], True); t[-1] = PI; C = np.stack([t, C[:, 1]], 1); enc = np.r_[C, np.stack([2 * PI - C[:, 0], C[:, 1]], 1)[::-1][1:]]; enc[[0, -1], 1] -= MP.BISEAU
    if tr == "AR": b = PP.bord_transversal(F.A_QUEUE); tj = float(MP.theta_joint("AR", F.A_QUEUE)); ar = b[b <= tj + 1e-9] * (1 if cote == "G" else -1) if cote in "GD" else np.r_[b[b >= tj - 1e-9], (2 * PI - b[b >= tj - 1e-9])[::-1][1:]]
    return MP.panneau(nom, tr, cote, trous_panneau(tr, cote), "ventre_ext" if cote == "V" else "fuselage_ext", dos=("soute", "pilote", "cabine", "issue", "porte_filtre", "trappe_elt", "ram_air") if dos else (), encoche=enc, arriere=ar)
