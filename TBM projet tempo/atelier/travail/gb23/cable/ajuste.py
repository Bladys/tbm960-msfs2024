# -*- coding: utf-8 -*-
"""Place des os : le melange lineaire des deux os voisins doit suivre au mieux les courbes d'equilibre (moindres carres). Ecrit gb23/mouv_gb23_cable.npz.
Os 0 : fixe, derriere le trou ; dernier os : solidaire de la fiche. Abscisse materielle s comptee depuis la fin rigide de la fiche."""
from commun_cable import *
import mouv_gb23_cable as C
S = pickle.load(open(T + "formes101.pkl", "rb")); GUIDE, FOND = 1.15, 2.20        # passe-cable qui depasse ; profondeur, derriere la tole, ou attendent les os non sortis
AXE = -np.asarray(G.DIR_BOUCHE); FD_NPZ = A + "gb23/mouv_gb23_cable.npz"


def cible(v, X, h, s):
    """point et tangente (vers l'interieur du bac) de la courbe voulue a l'abscisse s ; droite au-dela des bouts"""
    F = C.fiche(v); g = h * np.arange(len(X)); L = g[-1]; s = np.asarray(s, float); P = np.stack([np.interp(s, g, X[:, k]) for k in range(3)], 1)
    from scipy.interpolate import CubicSpline
    c = CubicSpline(g, X, bc_type=((1, F[:3, 2]), (1, AXE))); P = c(np.clip(s, 0, L)); D = c(np.clip(s, 0, L), 1); D /= np.linalg.norm(D, axis=1)[:, None]
    P = P + np.minimum(s, 0)[:, None] * F[:3, 2] + np.maximum(s - L, 0)[:, None] * AXE; return P, D


def skew(a): O = np.zeros(len(a)); return np.stack([O, -a[:, 2], a[:, 1], a[:, 2], O, -a[:, 0], -a[:, 1], a[:, 0], O], 1).reshape(-1, 3, 3)
def expo(r): t = np.linalg.norm(r); return np.eye(3) if t < 1e-12 else G.rot(r / t, np.degrees(t))[:3, :3]


def poids_anneau(u, k):
    """poids de l'os suivant pour un anneau a la fraction u d'un intervalle qui en porte k : choisi pour que, sur un arc de cercle, tous les anneaux tombent a la meme distance de l'arc (le decalage commun est repris par la place des os)"""
    c = np.where(k <= 2, .1875, .25); m = np.abs(u - .5) < 1e-6; return np.where(m, .5, (c - u * u) / np.where(m, 1, 1 - 2 * u)) if np.ndim(u) else None


def reperes(v, X, h, sk, REPOS=None):
    """reperes nominaux des os : colonne Z le long du cable (de la fiche vers le trou), X transporte sans torsion depuis la fiche, la vrille restante etalee sur la longueur sortie"""
    L = h * (len(X) - 1); Lt = L + GUIDE + FOND; t = np.minimum(sk, Lt); g = np.unique(np.r_[np.linspace(0, Lt, 240), t]); P, D = cible(v, X, h, g); F = C.fiche(v); n = F[:3, 0]; N = [n - (n @ D[0]) * D[0]]; N[0] /= np.linalg.norm(N[0])
    for i in range(len(P) - 1):                                                    # double reflexion
        w = P[i + 1] - P[i]; c = w @ w; r = N[i] - 2 / c * (w @ N[i]) * w; q = D[i] - 2 / c * (w @ D[i]) * w; w = D[i + 1] - q; c = w @ w; m = r - (2 / c * (w @ r) * w if c > 1e-14 else 0); m = m - (m @ D[i + 1]) * D[i + 1]; N.append(m / np.linalg.norm(m))
    return g, P, D, np.array(N), t


def anneaux(sk, m, k1=2, k2=4, lin=False):
    """anneaux du maillage : k1 par intervalle sur les m intervalles pres de la fiche, k2 ailleurs, aux fractions (q + .5) / k ; plus un anneau a chaque bout ; (s, u, j, poids) du trou vers la fiche"""
    n = len(sk); J, U, K_ = [0], [0.0], [0]
    for j in range(n - 1):
        k = k1 if j >= n - 1 - m else k2
        for q in range(k): J.append(j); U.append((q + .5) / k); K_.append(k)
    J.append(n - 2); U.append(1.0); K_.append(0); J, U, K_ = np.array(J), np.array(U), np.array(K_); w = np.where((K_ == 0) | (lin & (J < n - 1 - m)), U, poids_anneau(U, K_)); return sk[J] + (sk[J + 1] - sk[J]) * U, U, J, w


def tous(sk, m_, ajuste=True, REG=.02, k1=2, k2=4, TG=.5, lin=False, RA=.02, FL=.15):
    """[etat][os] matrices ; sk decroissants de l'os 0 (trou) au dernier (0, fiche) ; mesures faites aux anneaux du maillage"""
    out, prec, mes, vr = [], None, [], []; n = len(sk); base = {}
    for (v, L, h, X, e) in S[::-1]:                                                # de la forme branchee (liaison) a la forme rangee
        g, P, D, N, t = reperes(v, X, h, sk)
        if not base: ref = N[-1]
        a = np.arctan2(np.cross(N[-1], ref) @ D[-1], N[-1] @ ref); a = a if prec is None else prec + (a - prec + np.pi) % (2 * np.pi) - np.pi; prec = a; vr.append(np.degrees(a))
        i = np.searchsorted(g, t); Lt = L + GUIDE + FOND; w = np.clip(t / (L + GUIDE), 0, 1); w = w * w * (3 - 2 * w); M = np.tile(np.eye(4), (n, 1, 1))
        for k in range(n):
            d = D[i[k]]; x = C_tourne(N[i[k]], d, 0 * w[k]); M[k, :3, 0], M[k, :3, 1], M[k, :3, 2], M[k, :3, 3] = x, np.cross(d, x), d, P[i[k]]
        if not base:                                                               # liaison
            M0 = M.copy(); s, u, j, w_ = anneaux(sk, m_, k1, k2, lin); P0, _ = cible(v, X, h, s); base = dict(M0=M0, s=s, j=j, u=u, w=w_, P0=P0, loc=[np.einsum("nji,nj->ni", M0[j + q, :3, :3], P0 - M0[j + q, :3, 3]) for q in (0, 1)])
        s, j, u, loc, w = (base[q] for q in ("s", "j", "u", "loc", "w")); lib = np.nonzero((sk > 1e-9) & (sk < Lt - 1e-6))[0]; Mn = M.copy(); kf = lib[0]; sorti = Lt - sk[kf]; regl = np.full(n, REG); regl[kf - 1] = RA + 3 * np.exp(-sorti / .5); cales = lib; lib = np.r_[kf - 1, lib]

        def peau(M): return (1 - w)[:, None] * (M[j, :3, 3] + np.einsum("nij,nj->ni", M[j, :3, :3], loc[0])) + w[:, None] * (M[j + 1, :3, 3] + np.einsum("nij,nj->ni", M[j + 1, :3, :3], loc[1]))
        gf = np.linspace(0, Lt, 2400); Pf, Df = cible(v, X, h, gf); bord = sk[kf - 1]; vis = s < bord - 1e-9; serre = np.clip((Lt - sk[kf]) / (bord - sk[kf]), 0, 1); voulue = np.where(s <= sk[kf], s, sk[kf] + (s - sk[kf]) * serre)

        def ecarts(M):
            p = peau(M); k = ((p[:, None] - Pf[None]) ** 2).sum(2).argmin(1); d = p - Pf[k]; T_ = Df[k]; along = (d * T_).sum(1); return p, d - along[:, None] * T_, T_, gf[k] + along
        if ajuste:
            for tour in range(6):
                p, dn, T_, ab = ecarts(M); m = len(lib); J = np.zeros((len(s) * 4 + 6 * m, 6 * m)); r = np.zeros(len(J)); col = -np.ones(n, int); col[lib] = np.arange(m); poids = (1 + 3 * np.clip((ab - L + 1.5) / 1.0, 0, 1)) * (FL + (1 - FL) * np.clip((L + GUIDE + .5 - ab) / .5, 0, 1)) * vis * np.where(s > sk[kf], np.clip(sorti / 1.5, 0, 1), 1.0)
                for q in (0, 1):
                    ww = (1 - w) if q == 0 else w; oo = j + q; c = col[oo]; I = np.nonzero((c >= 0) & (ww > 1e-9) & vis)[0]; ax = np.einsum("nij,nj->ni", M[oo, :3, :3], loc[q]); Pn = np.eye(3) - T_[:, :, None] * T_[:, None, :]
                    for B, dec in ((ww[:, None, None] * np.eye(3), 0), (-ww[:, None, None] * skew(ax), 3)):
                        Bn = poids[:, None, None] * (Pn @ B); Bt = TG * vis[:, None] * np.einsum("ni,nij->nj", T_, B)
                        for z in range(3):
                            for l in range(3): J[4 * I + l, 6 * c[I] + dec + z] += Bn[I, l, z]
                            J[4 * I + 3, 6 * c[I] + dec + z] += Bt[I, z]
                r[:4 * len(s)] = np.c_[dn * poids[:, None], TG * vis * (ab - voulue)].ravel()
                for q, k in enumerate(lib):
                    o = 4 * len(s) + 6 * q; J[o:o + 3, 6 * q:6 * q + 3] = np.eye(3) * regl[k]; r[o:o + 3] = regl[k] * (M[k, :3, 3] - Mn[k, :3, 3]); d = Mn[k, :3, 2]; dR = M[k, :3, :3] @ Mn[k, :3, :3].T; rv = np.array([dR[2, 1] - dR[1, 2], dR[0, 2] - dR[2, 0], dR[1, 0] - dR[0, 1]]) / 2; W = 6 * regl[k] * (np.eye(3) + 8 * np.outer(d, d)); J[o + 3:o + 6, 6 * q + 3:6 * q + 6] = W; r[o + 3:o + 6] = W @ rv
                x = -np.linalg.lstsq(J.T @ J + 1e-10 * np.eye(6 * m), J.T @ r, rcond=None)[0].reshape(-1, 6)
                for q, k in enumerate(lib): M[k, :3, 3] += x[q, :3]; M[k, :3, :3] = expo(x[q, 3:]) @ M[k, :3, :3]
        p, dn, T_, ab = ecarts(M); e = np.linalg.norm(dn, axis=1); vu = vis & (ab < L + GUIDE); z = p[vu]; tp = np.diff(z, axis=0); lt = np.linalg.norm(tp, axis=1); tp /= np.maximum(lt, 1e-9)[:, None]; pli = np.degrees(np.arccos(np.clip((tp[1:] * tp[:-1]).sum(1), -1, 1))); pc, _ = cible(v, X, h, np.clip(ab[vu], 0, None)); tc = np.diff(pc, axis=0); tc /= np.maximum(np.linalg.norm(tc, axis=1), 1e-9)[:, None]; plic = np.degrees(np.arccos(np.clip((tc[1:] * tc[:-1]).sum(1), -1, 1))); gl = (ab > L) & (ab < L + GUIDE + .1)
        # longueur de peau entre deux os sortis, rapportee a la longueur vraie
        al = [1.0]
        for k in cales[1:-1]:
            I = np.nonzero(j == k)[0]; I = np.r_[I[0] - 1, I]; al.append(np.linalg.norm(np.diff(p[I], axis=0), axis=1).sum() / (s[I[0]] - s[I[-1]]))
        mes.append((v, e[vu].max(), (pli - plic).max(), pli.max(), min(al), max(al), p[vis][:, 1].min(), e[vis & gl].max() if (vis & gl).any() else 0)); out.append(M)
    return np.array(out[::-1]), np.array(mes[::-1]), base, np.array(vr[::-1])


def C_tourne(v, u, a): return v * np.cos(a) + np.cross(u, v) * np.sin(a) + u * (u @ v) * (1 - np.cos(a))


Ltot = S[-1][1] + GUIDE + FOND


def repartition(n, fin=34.0, m=15, p=1.0):
    """n os : m intervalles egaux sur les fin premiers pouces apres la fiche, puis des intervalles croissants jusqu'au trou"""
    a = np.linspace(0, fin, m + 1); r = n - 1 - m; q = np.linspace(0, 1, r + 1)[1:]; h0 = fin / m; reste = Ltot - fin; x = q + p * q * (q - 1) * (1 - h0 * r / reste); b = fin + reste * x; return np.r_[a, b][::-1]


def bilan(nom, m, vr):
    q = lambda c: "%.3f a %.2f" % (m[:, c].max(), m[m[:, c].argmax(), 0])
    print("%-16s ecart max %s (0 : %.3f ; 1 : %.3f) ; pli en trop %s ; pli max %s (0 : %.1f) ; longueur entre os %.3f a %.3f ; dans le passe-cable %s ; vrille %.0f a %.0f deg" % (nom, q(1), m[0, 1], m[100, 1], q(2), q(3), m[0, 3], m[:, 4].min(), m[:, 5].max(), q(7), vr.min(), vr.max()), flush=True)


def sauts(O):
    """pas et saut du pas des os entre images (pouces, degres)"""
    d = np.linalg.norm(np.diff(O[:, :, :3, 3], axis=0), axis=2); dd = np.linalg.norm(np.diff(O[:, :, :3, 3], 2, axis=0), axis=2); c = np.einsum("tkij,tkij->tk", O[1:, :, :3, :3], O[:-1, :, :3, :3]); a = np.degrees(np.arccos(np.clip((c - 1) / 2, -1, 1))); return d.max(), dd.max(), (np.unravel_index(dd.argmax(), dd.shape)), a.max(), np.unravel_index(a.argmax(), a.shape)


if __name__ == "__main__":
    for nom, fin, m_, k1, k2, lin in (("15x2 + 8x4", 34, 15, 2, 4, False), ("13x2 + 10x3", 31, 13, 2, 3, False), ("13x2 + 10x3 lin", 31, 13, 2, 3, True), ("12x2 + 11x3", 32, 12, 2, 3, False), ("12x2 + 11x3 lin", 32, 12, 2, 3, True), ("11x3 + 12x3", 32, 11, 3, 3, False), ("11x3 + 12x3 lin", 32, 11, 3, 3, True)):
        sk = repartition(24, fin, m_); O, m, base, vr = tous(sk, m_, True, k1=k1, k2=k2, lin=lin); bilan("%s (%d ann)" % (nom, len(base["s"])), m, vr); print("      pas %.2f in, saut %.2f in %s, rotation %.1f deg/image %s" % sauts(O))
