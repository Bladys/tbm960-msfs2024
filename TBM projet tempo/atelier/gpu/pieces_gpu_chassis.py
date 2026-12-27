# -*- coding: utf-8 -*-
"""Châssis du groupe de parc Raystudio « GPU TBM SERIES » : plateau, jupes, pare-chocs avant et arrière avec leurs feux, catadioptres, garde-boue, dessous, essieux, roues, crochets et attelage.

Toutes les cotes locales sont en MILLIMÈTRES VRAIS : s vers l'arrière depuis la face avant de la caisse, h au-dessus du sol, lat vers la gauche ; H() les passe en pouces dans le repère du chariot.
(Sous h = 600 les hauteurs des planches sont gardées telles quelles ; le garde-boue, rond, garde ses proportions au-dessus.)

Relevés faits pour ce module (planche A calée sur les arêtes du pare-chocs, planche B à 0,90 mm par pixel, planche C) :
  pare-chocs avant : pan coupé de 180 mm en largeur sur 85 mm en profondeur (largeur : A 107 à gauche et 223 à droite, B 195 de face, C 200 ; profondeur : A 75 à 95, B 155 de côté ; la cote commune dit 95 x 95) : tourné vers l'avant, il laisse voir les deux phares depuis l'angle de la planche A et de face ;
  bas des coins h 436 (A 438, B 426 ; cote commune 459), milieu plus bas sur |lat| < 318, chanfrein du dessous ;
  garde-boue : l'arc s'arrête à +14 degrés à l'arrière (h 395), au-dessus du bas du pare-chocs, sur les trois planches (la cote commune dit -8) ; épaule à 45 degrés de 36 mm, retombée courte ;
  roue arrière : liseré de jante r 172 à 184, voile r 121, écrous r 83, chapeau de 88 mm de diamètre, 30 pavés d'épaule, cercle du flanc r 257 ; roue avant : bord de jante r 142 (la cote commune dit 165), flanc r 203, 24 pavés ;
  attelage arrière : la planche C le montre sous le pare-chocs, axe du trou à 240 mm du sol (la cote commune dit 395, qui tomberait dans la tôle).
Dessous, suspension et essieux : aucune planche ne les montre ; formes devinées [E] d'après les silhouettes sombres vues sous les pare-chocs."""
import math, sys
import numpy as np
import bpy
from geo import *
from formes import repere, bloc, rect, enveloppe, balaye, norme
import cotes_gpu as G
import mouv_gpu_chassis as MV

# ================================================================== repère et petits outils
def H(s, h, lat):
    """millimètres (s, h, lat) -> pouces dans le repère du chariot"""
    s, h, lat = np.broadcast_arrays(np.asarray(s, float), np.asarray(h, float), np.asarray(lat, float)); return np.stack([lat, h, -s], -1) / G.IN


def V(ds, dh, dlat): return np.array([dlat, dh, -ds], float)
def pm(P): return [(a / G.IN, b / G.IN) for a, b in P]
def rep(s, h, lat, z, x=None): return repere(H(s, h, lat), V(*z), None if x is None else V(*x))
def tourne(prof, n, fin, **k): return revolution(pm(prof), n, fin, **k)          # profil [(z, r)] en mm, autour de Z local


AXE_L, AXE_H = repere((0, 0, 0), (1, 0, 0), (0, 0, -1)), repere((0, 0, 0), (0, 1, 0), (1, 0, 0))      # contour (s, h) épais selon lat ; contour (lat, s) épais selon h
def ex_s(C, s0, s1, fin, c=2.0, bas=None, trous=()): return bloc(pm(C), -s1 / G.IN, -s0 / G.IN, c / G.IN, fin, (c if bas is None else bas) / G.IN, [pm(t) for t in trous])      # contour (lat, h)
def ex_l(C, l0, l1, fin, c=2.0, bas=None, trous=()): return bloc(pm(C), l0 / G.IN, l1 / G.IN, c / G.IN, fin, (c if bas is None else bas) / G.IN, [pm(t) for t in trous]).T(AXE_L)
SEMELLE = [(-35, 0), (10, 0), (40, 14.5), (43, 20), (43, 82), (35, 90), (-35, 90), (-43, 82), (-43, 8)]      # semelle de l'arceau (écart vers l'extérieur depuis lat 408, s) : devant, elle suit le pan coupé du pare-chocs au lieu de dépasser son biseau [E]


def ex_h(C, h0, h1, fin, c=2.0, bas=None, trous=()): return bloc(pm(C), h0 / G.IN, h1 / G.IN, c / G.IN, fin, (c if bas is None else bas) / G.IN, [pm(t) for t in trous]).T(AXE_H)
def pave(s, h, lat, fin, c=2.0):
    """pavé droit ; c = 0 : arêtes vives (pièces cachées), sinon toutes les arêtes chanfreinées"""
    return ex_s(rect(lat[1] - lat[0], h[1] - h[0], c, (lat[0] + lat[1]) / 2, (h[0] + h[1]) / 2, 90) if c > 0 else [(lat[0], h[0]), (lat[1], h[0]), (lat[1], h[1]), (lat[0], h[1])], s[0], s[1], fin, c)
def miroir(p): return p.T(np.diag([-1.0, 1, 1, 1]))
def deux(p): return p + miroir(p)
def tige_(P, Q, r, fin, n=12, ch=1.0): a, b = H(*P), H(*Q); return tige(0, float(np.linalg.norm(b - a)), r / G.IN, n, fin, ch / G.IN).T(repere(a, b - a))


def vis(r=7.0, h=5.0, n=8, fin="acier_phosphate"):
    """vis à tête ronde, six pans creux ; le pied est noyé de 1 mm (sans dessous)"""
    return tourne([(-1, r), (h * .45, r), (h, r * .74), (h, r * .42), (h * .35, r * .30), (h * .35, 0)], n, fin, seuil=50, fins=[fin] * 3 + ["fond_vis"] * 2)


def petite(r=4.2, h=3.2, n=7, fin="acier_phosphate"): return tourne([(-1, r), (h, r * .72), (h, r * .40), (h * .3, 0)], n, fin, seuil=50, fins=[fin, fin, "fond_vis"])      # petite vis bombée, empreinte simplifiée


def boulon(plat=17.0, h=10.0, fin="acier_phosphate", ch=1.5):
    """tête ou écrou six pans, pied noyé de 1 mm (sans dessous) ; ch : chanfrein du dessus"""
    R = plat / math.sqrt(3); return tourne([(-1, R)] + ([(h - ch, R), (h, R - 1.1 * ch)] if ch else [(h, R)]) + [(h, 0)], 6, fin, seuil=20)


def ligne(N, R=None, pas=23.0):
    """ligne brisée plane (mm) dont les coins sont arrondis au rayon R[i] (0 : coin vif)"""
    N = [np.array(q, float) for q in N]; R = R or [0] * len(N); out = [N[0]]
    for i in range(1, len(N) - 1):
        a, b, c = N[i - 1:i + 2]; u, v = norme(a - b), norme(c - b); ang = math.acos(np.clip(u @ v, -1, 1))
        if R[i] <= 0 or ang > math.pi - .02: out.append(b); continue
        t = R[i] / math.tan(ang / 2); o = b + norme(u + v) * R[i] / math.sin(ang / 2); tot = math.pi - ang; k = max(1, math.ceil(math.degrees(tot) / pas - 1e-6)); e0, e1 = (b + u * t - o) / R[i], (b + v * t - o) / R[i]
        out += [o + R[i] * (math.sin(tot * (1 - j / k)) * e0 + math.sin(tot * j / k) * e1) / math.sin(tot) for j in range(k + 1)]
    out.append(N[-1]); return np.array(out)


class Plan:
    """Ligne brisée plane N à coins arrondis R, et ses parallèles : trace(d) = la ligne décalée de d du côté sortant (sens = +1 : à gauche du parcours), avec toujours le même nombre de points ;
    place(u, d) = point à la longueur développée u. fixe : direction de décalage imposée à certains nœuds (bouts)."""
    def __init__(self, N, R=None, sens=1, pas=23.0, fixe=None):
        self.N = N = np.asarray(N, float); self.R, self.pas = list(R or [0] * len(N)), pas; t = np.diff(N, axis=0); t = t / np.linalg.norm(t, axis=1, keepdims=True); n = sens * np.stack([-t[:, 1], t[:, 0]], 1); a, b = np.r_[n[:1], n], np.r_[n, n[-1:]]; m = a + b; self.m = m / (m * a).sum(1)[:, None]
        for k, q in (fixe or {}).items(): self.m[k] = q
        c = np.r_[0, t[:-1, 0] * t[1:, 1] - t[:-1, 1] * t[1:, 0], 0]; self.sg = np.where(c * sens < 0, 1.0, -1.0); self.P = self.trace(0.0); self.L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.P, axis=0), axis=1))]

    def trace(self, d): return ligne(self.N + d * self.m, [max(r + s * d, .35) if r > 0 else 0 for r, s in zip(self.R, self.sg)], self.pas)

    def place(self, u, d):
        x = np.interp(np.asarray(u, float), self.L, np.arange(len(self.L))); q = self.trace(float(d)); return tuple(np.interp(x, np.arange(len(q)), q[:, i]) for i in (0, 1))

    def rang(self, q): return int(np.argmin(np.linalg.norm(self.P - np.array(q, float), axis=1)))


def nappe(Q, fin, ep, vers, trous=(), coupes=((), ()), fin_dos=None, fin_chant=None):
    """Tôle pliée d'épaisseur ep, fermée. Q (nu, nv, 3) : sa face visible, en mm (s, h, lat) ; vers : un point du côté du dos ; trous : (i0, i1, j0, j1) mailles enlevées ; coupes : colonnes et rangées où couper le dépliage.
    Le dos est décalé à l'onglet exact dans chaque pli."""
    Q = np.asarray(Q, float); P = H(Q[..., 0], Q[..., 1], Q[..., 2]); nu, nv = P.shape[:2]; e = ep / G.IN; m = np.ones((nu - 1, nv - 1), bool)
    for i0, i1, j0, j1 in trous: m[i0:i1, j0:j1] = False
    N = np.cross(P[1:, 1:] - P[:-1, :-1], P[:-1, 1:] - P[1:, :-1]); a = np.linalg.norm(N, axis=2); N = N / np.maximum(a, 1e-12)[..., None]; c = (P[1:, 1:] + P[:-1, :-1] + P[:-1, 1:] + P[1:, :-1]) / 4
    sg = 1 if (((H(*vers) - c) * N).sum(2) * a * m).sum() < 0 else -1; N = N * sg; D = np.zeros_like(P)
    for i in range(nu):
        for j in range(nv):
            K = [N[x, y] for x in (i - 1, i) for y in (j - 1, j) if 0 <= x < nu - 1 and 0 <= y < nv - 1 and m[x, y] and a[x, y] > 1e-7]
            if K: D[i, j] = np.linalg.lstsq(np.array(K), -e * np.ones(len(K)), rcond=.1)[0]
    n = nu * nv; I = np.arange(n).reshape(nu, nv); F, UV, M = [], [], []; W = np.zeros((nu, nv, 2)); k = 0
    for a0, a1 in zip([0, *coupes[0]], [*coupes[0], nu - 1]):
        for b0, b1 in zip([0, *coupes[1]], [*coupes[1], nv - 1]):
            g = m[a0:a1, b0:b1]
            if not g.any(): continue
            B = P[a0:a1 + 1, b0:b1 + 1]; q = B.reshape(-1, 3); o = q.mean(0); nn = norme(((N * a[..., None])[a0:a1, b0:b1] * g[..., None]).sum((0, 1)))
            if np.abs((q - o) @ nn).max() < .03:                                 # pan plat : projection exacte
                x = B[-1, 0] - B[0, 0]; x = x if np.linalg.norm(x) > .05 else B[-1, -1] - B[0, 0]; x = norme(x - (x @ nn) * nn); W = np.stack([(B - o) @ x, (B - o) @ np.cross(nn, x)], -1)
            else:                                                                # pan plié ou cintré : longueurs développées, comptées depuis la dernière rangée
                du, dv = np.linalg.norm(np.diff(B, axis=0), axis=2), np.linalg.norm(np.diff(B, axis=1), axis=2); u = np.r_[0, np.cumsum(du.mean(1))]; v = np.c_[np.zeros(len(B)), np.cumsum(dv, 1)]; v = v - v[:, -1:]; W = np.stack([sg * np.broadcast_to(u[:, None], v.shape), v], -1)
            for i in range(a0, a1):
                for j in range(b0, b1):
                    if not m[i, j]: continue
                    f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = f if sg > 0 else f[::-1]; w = [W[x - a0, y - b0] for x, y in f]
                    F.append([I[q] for q in f]); UV.append([(p[0] + 100 * k, p[1]) for p in w]); M.append(fin)
                    F.append([I[q] + n for q in f[::-1]]); UV.append([(-p[0] + 100 * k + 5000, p[1]) for p in w[::-1]]); M.append(fin_dos or fin)
            k += 1
    lu, lv = np.concatenate([np.zeros((1, nv)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]), np.concatenate([np.zeros((nu, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1)
    def bord(p, q, x0, x1, dec): F.append([I[q], I[p], I[p] + n, I[q] + n]); UV.append([(dec + x1, 0), (dec + x0, 0), (dec + x0, e), (dec + x1, e)]); M.append(fin_chant or fin)
    for i in range(nu - 1):
        for j in range(nv - 1):
            if not m[i, j]: continue
            for ok, p, q, L, dec in ((j == 0 or not m[i, j - 1], (i, j), (i + 1, j), lu, 9000 + 200 * j), (j == nv - 2 or not m[i, j + 1], (i + 1, j + 1), (i, j + 1), lu, 9100 + 200 * j), (i == 0 or not m[i - 1, j], (i, j + 1), (i, j), lv, 19000 + 200 * i), (i == nu - 2 or not m[i + 1, j], (i + 1, j), (i + 1, j + 1), lv, 19100 + 200 * i)):
                if ok: p, q = (p, q) if sg > 0 else (q, p); bord(p, q, L[p], L[q], dec)
    return Piece().ajoute(np.concatenate([P.reshape(-1, 3), (P + D).reshape(-1, 3)]), F, UV, M).T(np.eye(4))


def purge(p):
    """retire les sommets sans face (mailles enlevées d'une nappe)"""
    from formes import propre
    return propre(p)


class Fenetre:
    """Contour rectangulaire à coins ronds, développé (u, h) sur une ligne en plan : cadres, glaces et platines des feux qui tournent autour d'un coin.
    e : écart vers l'extérieur du contour ; d : saillie hors de la tôle (mm)."""
    def __init__(self, plan, u0, u1, h, b, r=12.0, pas=4):
        self.plan, self.uc, self.a, self.h, self.b, self.r, self.pas = plan, (u0 + u1) / 2, (u1 - u0) / 2, h, b, r, pas; self.plis = [u for u in plan.L[1:-1] if u0 + r + .5 < u < u1 - r - .5]      # les plis doivent tomber dans la partie droite des bords

    def chaine(self, e):
        """bord haut, des grands u vers les petits"""
        r = max(self.r + e, .6); x, y = self.a + e - r, self.b + e - r; t = np.radians(np.linspace(0, 90, self.pas + 1)); d = [(self.uc + x + r * math.cos(q), self.h + y + r * math.sin(q)) for q in t]; g = [(self.uc - x - r * math.sin(q), self.h + y + r * math.cos(q)) for q in t]
        return np.array(d + [(u, self.h + self.b + e) for u in self.plis[::-1]] + g)

    def tour(self, e): C = self.chaine(e); return np.r_[C, np.c_[C[:, 0], 2 * self.h - C[:, 1]][::-1]]
    def pos(self, C, d): lat, s = self.plan.place(C[:, 0], d); return H(s, C[:, 1], lat)

    def _boucles(self, niv, ferme, fin, dec):
        n = len(self.tour(0)); m = len(niv); C0 = self.tour(0) / G.IN; L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(C0, -1, 0) - C0, axis=1))]; P = np.concatenate([self.pos(self.tour(e), d) for e, d in niv]); F, UV, M = [], [], []; w = 0.0
        for k in range(m if ferme else m - 1):
            q = (k + 1) % m; l = max(math.dist(niv[k], niv[q]) / G.IN, .02)
            for i in range(n): j = (i + 1) % n; F.append((k * n + i, k * n + j, q * n + j, q * n + i)); UV.append([(dec + L[i], w), (dec + L[i + 1], w), (dec + L[i + 1], w + l), (dec + L[i], w + l)]); M.append(fin[k] if not isinstance(fin, str) else fin)
            w += l
        return P, F, UV, M

    def anneau(self, prof, fin, dec=0.0): return Piece().ajoute(*self._boucles(prof, True, fin, dec))

    def galette(self, niv, fin, dec=0.0):
        """empilage de contours (e, d) fermé aux deux bouts par une face qui suit les plis"""
        P, F, UV, M = self._boucles(niv, False, fin if isinstance(fin, str) else fin[1:-1], dec); n = len(self.tour(0)); m = n // 2
        for k, sens, f in ((0, -1, fin if isinstance(fin, str) else fin[0]), (len(niv) - 1, 1, fin if isinstance(fin, str) else fin[-1])):
            C = self.tour(niv[k][0]) / G.IN
            for i in range(m - 1): q = [i, i + 1, n - 2 - i, n - 1 - i][::sens]; F.append([k * n + x for x in q]); UV.append([(sens * C[x, 0] + 300 * (k + 1), C[x, 1]) for x in q]); M.append(f)
        return Piece().ajoute(P, F, UV, M)

    def boite(self, u0, u1, h0, h1, d0, d1, fin, c=0.0, dos=True):
        """petit pavé posé sur la surface développée ; c : dépouille du dessus"""
        B = np.array([(u0, h0), (u1, h0), (u1, h1), (u0, h1)], float); T_ = B + np.array([(c, c), (-c, c), (-c, -c), (c, -c)]); P = np.concatenate([self.pos(B, d0), self.pos(T_, d1)]); l, h, e = (u1 - u0) / G.IN, (h1 - h0) / G.IN, abs(d1 - d0) / G.IN
        k = 0 if dos else 1; return Piece().ajoute(P, [(0, 1, 2, 3), (4, 7, 6, 5)][k:] + [(i, i + 4, (i + 1) % 4 + 4, (i + 1) % 4) for i in range(4)], [[(0, 0), (l, 0), (l, h), (0, h)], [(l + 1, 0), (l + 1, h), (1, h), (1, 0)]][k:] + [[(3 + i, 0), (3 + i, e), (3 + i + (h if i % 2 else l), e), (3 + i + (h if i % 2 else l), 0)] for i in range(4)], fin)


# ================================================================== pare-chocs avant
PA = G.PARECHOC_AV; LA, SA0, SA1, HA0, HA1 = PA["lat"], *PA["s"], *PA["h"]
COIN, COIN_S, H_COIN, L_BAS, BIS = 180.0, 85.0, 436.0, 318.0, 26.0               # pan coupé (largeur, profondeur), bas des coins, demi-largeur de la partie basse, biseau du dessus : relevés, voir l'en-tête
JOINT, EP = 2.0, 5.0                                                             # demi-joint entre pare-chocs et jupe ; tôle épaisse
FA = G.FEU_AV; FEU_U0, FEU_U1, FEU_B = 30.0, 52.0, FA["face"][1] / 2 - 11.5       # le feu commence à 30 mm de l'arête de face et dépasse l'arête du flanc de 52 mm (planche A : 50 à 60 ; de côté il finit à s 103, planche B : 118) ; demi-hauteur du jour : la cote commune (77) est celle du cadre, glace de 54 mm (46 sur la planche A, 52 à 58 sur la B)
_d = FEU_U0 / math.hypot(COIN, COIN_S); _N = [(LA - 5, SA1 - JOINT), (LA, SA1 - JOINT - 5), (LA, SA0 + COIN_S + FEU_U1), (LA, SA0 + COIN_S), (LA - COIN * (1 - _d), SA0 + COIN_S * _d), (LA - COIN, SA0), (L_BAS, SA0), (0, SA0)]
PLAN_AV = Plan(_N + [(-x, y) for x, y in _N[-2::-1]], [0, 0, 0, 9, 0, 9, 0, 0, 0, 9, 0, 9, 0, 0, 0], fixe={0: (1, 0), 1: (1, 0), 13: (-1, 0), 14: (-1, 0)}); P_AV = PLAN_AV.P; NAV = len(P_AV); I_FE, I_FS, I_BAS = (PLAN_AV.rang(_N[k]) for k in (2, 4, 6))


def bas_av(lat, s): return H_COIN if s > SA0 + 1 else float(np.interp(abs(lat), [L_BAS, LA - COIN - 4], [HA0, H_COIN]))


def parechoc_av():
    haut = ligne([(0, 500), (0, HA1 - BIS), (BIS, HA1), (80, HA1)], [0, 7, 5, 0])[1:-1]; b = FEU_B + 3; mi = NAV // 2; R = [(34, None, -16), (15, None, -16), (0, None, 0), (0, FA["h"] - b, 0), (0, FA["h"] + b, 0)] + [(e, h, 0) for e, h in haut]; Q = np.zeros((NAV, len(R) + 1, 3))
    cible = np.array([(352, SA1 - JOINT), (352, SA1 - JOINT - 5), (352, SA0 + COIN_S + FEU_U1)] + [(352, x) for x in (86, 77, 68, 59)] + [(352, 47)] + [(352, 36), (343, 30), (330, 30)] + [(290, 30), (0, 30)], float); assert len(cible) == mi + 1, (len(cible), mi)
    bas = np.array([bas_av(*q) for q in P_AV])
    for j, (e, h, dh) in enumerate(R): q = PLAN_AV.trace(-e); Q[:, j] = np.stack([q[:, 1], (bas if h is None else np.full(NAV, h)) + dh, q[:, 0]], 1)
    Q[:, -1] = np.stack([np.r_[cible[:, 1], cible[-2::-1, 1]], np.full(NAV, HA1), np.r_[cible[:, 0], -cible[-2::-1, 0]]], 1); ic = PLAN_AV.rang(_N[5])
    return purge(nappe(Q, "gpu_chassis", EP, (130, 480, 0), [(I_FE, I_FS, 3, 4), (NAV - 1 - I_FS, NAV - 1 - I_FE, 3, 4)], ((ic, NAV - 1 - ic), (2, 6, 9)), "gpu_fond"))


def quincaillerie_av():
    """pattes à charnière, semelles de l'arceau ; vis à part"""
    p, v = Piece(), Piece(); nb = norme(np.array([0, .7071, .7071]))
    for c in (1, -1):
        l = 242.0 * c
        p = p + ex_s(rect(88, 52, 9, l, HA1 - BIS - 30, 45), SA0 - 4, SA0 + .8, "gpu_chassis", 1.2, 0.0)                                                    # feuille basse, sur la face
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = (1, 0, 0), np.cross(nb, (1, 0, 0)), nb; M[:3, 3] = H(SA0 + BIS / 2, HA1 - BIS / 2, l); p = p + bloc(pm(rect(88, 31, 6, 0, 0, 90)), -.8 / G.IN, 3.6 / G.IN, 1.2 / G.IN, "gpu_chassis").T(M)      # feuille haute, sur le biseau
        for k in (-1, 0, 1): p = p + tourne([(-14.3, 0), (-14.3, 5.8), (14.3, 5.8), (14.3, 0)], 8, "gpu_chassis").T(rep(SA0 - 1.5, HA1 - BIS - .5, l + 29.4 * k, (0, 0, 1)))      # charnons
        v = v + vis(6.5, 4.5).T(rep(SA0 - 4, HA1 - BIS - 42, l - 26, (-1, 0, 0))) + vis(8.0, 5.5).T(rep(SA0, 418, 276 * c, (-1, 0, 0)))
        for k in (-28, 28): v = v + petite().T(M @ tra(k / G.IN, 0, 3.6 / G.IN))
        p = p + ex_h([(408 * c + c * x, y) for x, y in SEMELLE][::c], HA1 - .8, G.ARCEAU["pied"][1] + .6, "gpu_arceau", 1.5, 0.0)                                       # semelle sous le cordon de soudure de l'arceau (planche A : aucun boulon visible)
    return p, v


def feux_av(c):
    """feu avant gauche (c = 1) ou droit : cadre, glace claire, diodes. Rend (corps, glace, diodes)."""
    u0, u1 = PLAN_AV.L[I_FE] + 3, PLAN_AV.L[I_FS] - 3; h = FA["h"]; f = Fenetre(PLAN_AV, u0, u1, h, FEU_B, 9.0, 3)
    corps = f.anneau([(11.5, -1), (11.5, 1.4), (8.4, 4.2), (4.2, 4.2), (0, 1.0), (0, -17)], ["gpu_chassis", "gpu_chassis", "gpu_chassis", "plastique_noir", "plastique_noir", "plastique_noir"])
    corps = corps + f.anneau([(.3, -15.5), (.3, -.4), (-2.6, -.4), (-6.5, -15.5)], ["alu_brut", "inox", "alu_brut", "alu_brut"], 80.0) + f.galette([(-.5, -15.0), (-.5, -18.0)], "alu_brut", 160.0)      # jonc clair, paroi et fond du réflecteur
    glace = f.galette([(-6.0, .9), (-3.7, .1), (-3.7, -3.2)], "glace_claire"); g = Fenetre(PLAN_AV, u0 + 8, u1 - 8, h, FEU_B - 8, 5.0, 1); diodes = g.galette([(-1.5, -9.0), (0, -10.5), (0, -14.4)], "lumiere_blanche"); n = 9; w = 2 * g.a / n
    for k in range(1, n): corps = corps + f.boite(g.uc - g.a + w * k - .4, g.uc - g.a + w * k + .4, h - g.b + 1, h + g.b - 1, -9.8, -7.6, "plastique_blanc", .2)      # nervures entre les diodes
    corps = corps + Fenetre(PLAN_AV, g.uc - g.a, g.uc + g.a, h, .6, .3, 1).galette([(-.2, -7.2), (0, -9.8)], "plastique_blanc", 240.0)                                    # séparation des deux rangées
    return tuple(q if c > 0 else miroir(q) for q in (corps, glace, diodes))


# ================================================================== jupes, catadioptres, boucles d'arrimage
LO, PL = G.LONGERON, G.PLATEAU; LJ = LO["lat"]; SR, HR_AR = G.ROUE_AR["s"], MV.R_AR; GB = G.GARDE_BOUE
H_GBAV, H_GBAR = 364.0, 395.0                                                    # bouts du garde-boue, coupés à l'horizontale


def jupe():
    """jupe gauche : retour, chanfrein du bas, face, biseau, dessus ; bord avant en biais au-dessus de la roue, bord arrière qui suit le garde-boue"""
    e = PL["h"][1] - PL["h"][0]; milieu = [(LJ, h) for h in (361, 366, 400, 432, 480, 530)]; N = [(LJ - 16, LO["h"][0] - 16), (LJ, LO["h"][0])] + milieu + [(LJ, PL["h"][0]), (LJ - e, PL["h"][1]), (350, PL["h"][1])]; pl = Plan(N, [0, 4] + [0] * len(milieu) + [6, 5, 0], -1); (sa, ha), (sb, hb) = LO["chanfrein"]; n = len(pl.P); Q = np.zeros((6, n, 3)); hh = pl.P[:, 1]
    a = np.where(hh >= hb, SA1 + JOINT, SA1 + JOINT + (hb - hh) * (sa - sb) / (hb - ha)); b = np.array([LO["s"][1] - 2 if h <= 362 else SR - math.sqrt((GB["r"] + 4.5) ** 2 - (h - HR_AR) ** 2) for h in hh])
    for k, (d, s) in enumerate(((16, a), (4, a), (0, a + 4), (0, b - 3), (3, b), (12, b))): q = pl.trace(-d); Q[k] = np.stack([s, q[:, 1], q[:, 0]], 1)
    return nappe(Q, "gpu_chassis", 4.0, (800, 440, 380), (), ((2, 3), (2, n - 6, n - 3)), "gpu_fond")


def catadioptre():
    """catadioptre gauche : cadre noir, corps rouge, nid d'abeilles"""
    C = G.CATADIOPTRE; pl = Plan([(LJ, 600), (LJ, 200)]); f = Fenetre(pl, 600 - C["s"][1], 600 - C["s"][0], sum(C["h"]) / 2, (C["h"][1] - C["h"][0]) / 2, 5.0, 2)
    p = f.anneau([(2.4, -.8), (2.4, 1.6), (1.4, 2.6), (-1.2, 2.6), (-1.2, -.8)], "plastique_noir") + f.galette([(-3.2, 4.4), (-1.6, 3.2), (-1.6, -.6)], "gpu_rouge", 50.0); nid = Piece(); u, h = f.uc, f.h; pas = 13.6
    for y in range(-2, 3):
        for x in range(-4, 5):
            a, b = u + x * pas + (y % 2) * pas / 2, h + y * pas * .866
            if abs(a - u) > f.a - 11 or abs(b - h) > f.b - 9: continue
            t = [math.radians(60 * k + 30) for k in range(6)]; r = pas * .53; P = np.r_[f.pos(np.array([(a + r * math.cos(q), b + r * math.sin(q)) for q in t]), 3.8), f.pos(np.array([(a, b)]), 6.0)]
            nid.ajoute(P, [(k, (k + 1) % 6, 6) for k in range(6)], [[(k * .3, 0), (k * .3 + .3, 0), (k * .3 + .15, .26)] for k in range(6)], "gpu_rouge")      # sans dessous : posé sur le corps
    return p, nid


def boucles():
    """deux boucles d'arrimage sous la jupe gauche"""
    p = Piece(); w, b = G.OREILLES["l"] / 2, LO["h"][0] - 18; y = b - G.OREILLES["h"]
    for s in G.OREILLES["s"]:
        ext = [(s - w, b + 6.6), (s - w, b - 14), (s - w * .66, y), (s + w * .66, y), (s + w, b - 14), (s + w, b + 6.6)]; t = [(s - w * .56, b - 6), (s - w * .34, y + 15), (s + w * .34, y + 15), (s + w * .56, b - 6)]
        p = p + ex_l([tuple(q) for q in ligne(ext + ext[:1], [0, 0, 9, 9, 0, 0, 0], 90)[:-1]], 514, 544, "gpu_arceau", 4.0, None, [t])
    return p


# ================================================================== garde-boue
def garde_boue():
    """garde-boue gauche : collerette contre la caisse, bandeau cylindrique, épaule à 45 degrés, retombée à lèvre roulée ; à l'arrière et sous le dessus du pare-chocs, seule la partie extérieure continue"""
    R, l1 = GB["r"], GB["lat"][1]; T0 = ligne([(375.4, R + 13), (375.4, R), (522, R), (l1 - 36, R), (l1, R - 36), (l1, R - 55), (l1 - 7, R - 60), (l1 - 13, R - 57)], [0, 0, 0, 11, 8, 0, 0, 0], 46); jn = int(np.argmin(np.abs(T0[:, 0] - 522) + np.abs(T0[:, 1] - R)))
    tn, tc = 46.5, 133.0; n = (5, 12, 5); Q = np.zeros((sum(n) + 1, len(T0), 3))
    for j, (l, r) in enumerate(T0):
        t0, t1 = math.degrees(math.asin((H_GBAR - HR_AR) / r)), 180 - math.degrees(math.asin((H_GBAV - HR_AR) / r)); t = np.r_[np.linspace(t0, tn, n[0] + 1), np.linspace(tn, tc, n[1] + 1)[1:], np.linspace(tc, t1, n[2] + 1)[1:]]
        Q[:, j] = np.stack([SR + r * np.cos(np.radians(t)), HR_AR + r * np.sin(np.radians(t)), np.full(len(t), l)], 1)
    a, b = (np.array([(SR + r * math.cos(math.radians(t)), HR_AR + r * math.sin(math.radians(t))) for t in (47.0, 41.0, 35.0)]) for r in (R - 1.0, R - 5.0))
    p = ex_l([tuple(k) for k in np.r_[b, a[::-1]]], 484, 523.6, "gpu_chassis", 0) + purge(nappe(Q, "gpu_chassis", GB["ep"], (SR, HR_AR, 470), [(0, n[0], 0, jn), (sum(n[:2]), sum(n), 0, 1)], ((n[0], sum(n[:2])), (1, jn + 1, jn + 3)), "gpu_fond")); v, q = Piece(), Piece()                       # d'abord le petit bout de bandeau qui se voit derrière le coin biseauté du pare-chocs
    for t in (58, 90, 122): v = v + petite(4.6, 3.6).T(rep(SR + (R + 7) * math.cos(math.radians(t)), HR_AR + (R + 7) * math.sin(math.radians(t)), 375.4, (0, 0, 1)))
    for t in (62, 118):                                                          # équerres sous le bandeau, vissées à l'aile et à la joue du passage de roue
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); M = rep(SR + (R - GB["ep"]) * c, HR_AR + (R - GB["ep"]) * s, 0, (-c, -s, 0), (0, 0, 1)); q = q + ex_plat([(356, -22), (470, -22), (470, 22), (356, 22)], -.8, 5, M, c=0) + ex_plat([(352.5, -22), (358.5, -22), (358.5, 22), (352.5, 22)], 4.2, 60, M, c=0)
    q = q + pave((2070, 2074.5), (372, 424), (527, 556), "caoutchouc_noir", 0)                                                                                     # bavette courte
    for x in (534, 549): v = v + petite(4.0, 3.0).T(rep(2074.5, 415, x, (1, 0, 0)))
    return p, q, v


def ex_plat(C, z0, z1, M, fin="gpu_fond", c=1.0): return bloc(pm(C), z0 / G.IN, z1 / G.IN, c / G.IN, fin, 0.0).T(M)


# ================================================================== pare-chocs arrière, feux rouges, attelage
PR = G.PARECHOC_AR; LR, SR0, SR1, HR0, HR1 = PR["lat"], *PR["s"], *PR["h"]; FR = G.FEU_AR; COIN_R = 38.0


def parechoc_ar():
    T0 = ligne([(48, HR0), (31, HR0), (0, 403), (0, HR1 - BIS), (BIS, HR1), (80, HR1)], [0, 0, 12, 7, 5, 0], 46)[:-1]; c = COIN_R; pl = Plan([(-LR, 1900), (-LR, SR1 - c), (-LR + c, SR1), (LR - c, SR1), (LR, SR1 - c), (LR, 1900)], [0, 8, 8, 8, 8, 0]); n = len(pl.P); Q = np.zeros((n, len(T0) + 1, 3))
    cible = np.array([(-352, 1981), (-352, 2008), (-352, 2018), (-352, 2028), (-352, 2040), (-342, 2040), (-332, 2040)]); cible = np.r_[cible, (cible * [-1, 1])[::-1]]; assert len(cible) == n, (len(cible), n)
    for j, (e, h) in enumerate(T0): q = pl.trace(-e); s = q[:, 1].copy(); s[[0, -1]] = max(SR + math.sqrt(330 ** 2 - (h - HR_AR) ** 2), 1981); Q[:, j] = np.stack([s, np.full(n, h), q[:, 0]], 1)
    Q[:, -1] = np.stack([cible[:, 1], np.full(n, HR1), cible[:, 0]], 1); return nappe(Q, "gpu_chassis", EP, (2000, 480, 0), (), ((2, n - 3), (3, 5, 7)), "gpu_fond")


def feux_ar(c):
    """feu rouge arrière : embase noire, corps rouge, glace rouge en cuvette, matrice de diodes"""
    pl = Plan([(200, SR1), (560, SR1)]); u0, u1 = FR["lat"][0] - 200, FR["lat"][1] - 200; h, b = sum(FR["h"]) / 2, (FR["h"][1] - FR["h"][0]) / 2; f = Fenetre(pl, u0, u1, h, b, 5.0, 2)
    corps = f.anneau([(7, -1), (7, 2.4), (4.6, 4.6), (.6, 4.6), (.6, -1)], "plastique_noir") + f.galette([(-6.5, 11.5), (-4.6, 10.0), (-4.6, -.8)], "gpu_rouge", 60.0)
    glace = f.galette([(-3.6, 20.0), (-.2, 17.0), (-.2, 1.2), (-3.4, 1.2), (-3.7, 16.4)], "glace_rouge"); diodes = Piece(); nx, ny, L_, H_ = 9, 3, 112.0, 37.0
    for i in range(nx):
        for j in range(ny): x, y = f.uc + (i - (nx - 1) / 2) * L_ / nx, h + (j - (ny - 1) / 2) * H_ / ny; diodes = diodes + f.boite(x - 5.4, x + 5.4, y - 5.2, y + 5.2, 10.8, 13.6, "lumiere_rouge", 1.0, False)
    return tuple(q if c > 0 else miroir(q) for q in (corps, glace, diodes))


H_ATT = 242.0                                                                    # axe de l'attelage : la planche C le montre SOUS le pare-chocs (trou à 240 mm du sol) ; la cote commune (395) le mettrait dans sa face


def attelage():
    """boîte à trou rond, coins du bas abattus, sur une traverse à coins ronds ; noir satiné (planche C)"""
    A = G.ATTELAGE_AR; l, h = A["l"] / 2, A["h"] / 2; rt = 34.0; s1 = 2092.0; y0, y1 = H_ATT - h, H_ATT + h
    p = ex_s([(-l, y0 + 30), (-l + 7, y0 + 10), (-l + 26, y0), (l - 26, y0), (l - 7, y0 + 10), (l, y0 + 30), (l, y1 - 12), (l - 12, y1), (-l + 12, y1), (-l, y1 - 12)], 2008, s1, "gpu_arceau", 4.0, 0.0, [cercle(0, H_ATT, rt, 24)])
    p = p + tourne([(-1, rt + 7), (2.6, rt + 7), (4, rt + 5), (4, rt - .8), (-1, rt - .8)], 24, "gpu_arceau", ferme=True).T(rep(s1, H_ATT, 0, (1, 0, 0)))      # bague d'usure soudée
    X, Y0, Y1 = 172, H_ATT - 4, H_ATT + 55; p = p + ex_s([(-X, Y0 + 20), (-X + 6, Y0 + 6), (-X + 20, Y0), (X - 20, Y0), (X - 6, Y0 + 6), (X, Y0 + 20), (X, Y1), (-X, Y1)], 1972, 2010, "gpu_arceau", 5.0)      # traverse
    for x in (-150, 150): p = p + ex_l([(1976, Y1 - 6), (2034, Y1 - 6), (2060, 345), (2060, 420), (1976, 420)], x - 5, x + 5, "gpu_arceau", 0)      # goussets
    q = tourne([(-h - 16, 0), (-h - 14, 10), (h + 8, 10), (h + 8, 19), (h + 16, 19), (h + 18, 16), (h + 18, 0)], 12, "acier_phosphate").T(rep(2058, H_ATT, 0, (0, 1, 0)))      # broche
    q = q + tore(0, 13 / G.IN, 2.0 / G.IN, 12, 4, "inox").T(rep(2058, H_ATT - h - 9, 11, (0, 1, .25)))                                                              # goupille en anneau
    return p, q


# ================================================================== crochets avant
def crochets():
    """de chaque côté : étrier soudé sous le pare-chocs, montant et bloc de prise à deux vis, tube qui les relie"""
    C = G.CROCHET_AV; s0, s1 = C["s"][0] - 11, C["s"][1] - 11; p, v = Piece(), Piece(); U = [(296, 428), (296, 356), (314, 336), (384, 336), (384, 348), (320, 348), (308, 361), (308, 428)]      # le montant ferme le côté extérieur
    p = p + ex_s(U, s0 + 6, s1 - 2, "gpu_arceau", 2.0) + pave((s0 + 8, s1 - 4), (338, 428), (382, 446), "gpu_arceau", 3) + pave((s0 - 2, s1 + 2), (290, 341), (380, 448), "gpu_arceau", 5) + pave((s0 + 10, s1 - 6), (300, 330), (300, 384), "gpu_arceau", 0)
    for x in (405, 424): v = v + petite(4.2, 3.4).T(rep(s0 - 2, 318, x, (-1, 0, 0)))
    return deux(p), deux(v)


# ================================================================== plateau, ossature, dessous
def ossature():
    """plateau, deux longerons en tube carré, quatre traverses"""
    p = ex_h([(-349, 34), (349, 34), (349, 2038), (-349, 2038)], PL["h"][0] + 2, PL["h"][1] - 1, "gpu_chassis", 3.0)
    q = deux(pave((72, 2036), (502, 571), (270, 330), "gpu_chassis", 0))
    for s in (150, 640, 1240, 1955): q = q + pave((s - 25, s + 25), (516, 566), (-271, 271), "gpu_chassis", 0)
    return p, q


def dessous():
    """tôles sombres : fond entre les jupes, tunnel central, joues des passages de roue"""
    p = pave((560, 1296), (287, 291), (-548, 548), "gpu_fond", 0)
    p = p + ex_l([(60, 480), (60, 356), (100, 322), (470, 322), (562, 288.5), (1330, 288.5), (1440, 313), (1560, 330), (1600, 370), (1600, 480)], -160, 160, "gpu_fond", 5.0)      # tunnel : au milieu, entre les roues
    p = p + ex_l([(1866, 480), (1866, 345), (1890, 313), (1985, 313), (1985, 480)], -160, 160, "gpu_fond", 6.0)
    for c in (1, -1):
        L_ = lambda a, b: (min(a * c, b * c), max(a * c, b * c)); p = p + pave((556, 560.6), (289, 573), L_(158, 548), "gpu_fond", 0) + pave((1291.4, 1295.4), (289, 573), L_(158, 548), "gpu_fond", 0)
        p = p + pave((66, 557), (430, 573), L_(350, 354), "gpu_fond", 0) + pave((1295, 1988), (430, 596), L_(350, 354), "gpu_fond", 0) + pave((1440, 1984), (592, 596.4), L_(353, 374.4), "gpu_fond", 0)
        p = p + pave((1962, 1992), (573, 578), L_(355, 490), "gpu_fond", 0)                      # couvre-joint sous la fente entre le garde-boue et le pare-chocs arrière
    return p


def joint_assise():
    """cordon de caoutchouc écrasé entre le plateau et la caisse : ferme le jour de quelques millimètres sous les panneaux"""
    d = G.DEMI; p = deux(pave((30, 2037), (PL["h"][1] - 2, 599.6), (d - 19, d - 8), "caoutchouc_noir", 0)); return p + pave((9, 30.5), (HA1 - .6, 598.6), (-346, 346), "caoutchouc_noir", 0) + pave((2036.5, 2050), (HR1 - .6, 599.1), (-352, 352), "caoutchouc_noir", 0)


def faisceau():
    """câbles des feux sous gaine, le long des longerons, avec leurs colliers ; butées de caoutchouc au-dessus de l'essieu arrière"""
    p = balaye([H(120, 508, 262), H(1500, 508, 262), H(1960, 500, 262), H(2040, 462, 330), H(2092, 458, 372)], 6.5 / G.IN, 6, "caoutchouc_noir")
    for s in (420, 900, 1380): p = p + pave((s - 7, s + 7), (498, 519), (254, 271), "plastique_noir", 0)
    return deux(p + tourne([(-1, 0), (-1, 21), (30, 21), (44, 13), (44, 0)], 8, "caoutchouc_noir").T(rep(SR, 502, 300, (0, -1, 0))))


# ================================================================== essieux et suspension [E]


def lames(sc, h, lat, demi, n, ep=8.8, larg=50.0, fleche=14.0):
    """ressort à lames d'un seul tenant : la maîtresse en bas, légèrement cintrée, les autres en escalier au-dessus ; deux yeux"""
    d = [demi * (1 - .24 * k) for k in range(n)]; y = lambda x: h + fleche * (x / demi) ** 2; D = [(d[0], y(d[0]) + ep)]
    for k in range(1, n): D += [(d[k], y(d[k]) + k * ep), (d[k], y(d[k]) + (k + 1) * ep)]
    C = [(x, y(x)) for x in np.linspace(-demi, demi, 5)] + D + [(-a, b) for a, b in D[::-1]]; p = ex_l([(sc + a, b) for a, b in C], lat - larg / 2, lat + larg / 2, "acier_phosphate", 0)
    for e in (-1, 1): p = p + tourne([(-larg / 2 - 1, 0), (-larg / 2 - 1, 16), (larg / 2 + 1, 16), (larg / 2 + 1, 0)], 8, "acier_phosphate").T(rep(sc + e * (demi + 8), h + fleche + 8, lat, (0, 0, 1)))
    return p


def etrier(sc, h0, h1, lat, larg, demi):
    """brides en U de part et d'autre de l'essieu, plaque et écrous dessous"""
    p, v = Piece(), Piece()
    for a in (-1, 1):
        x = sc + a * demi; p = p + ex_s([(lat - larg - 5, h0 - 16), (lat - larg + 5, h0 - 16), (lat - larg + 5, h1 - 5), (lat + larg - 5, h1 - 5), (lat + larg - 5, h0 - 16), (lat + larg + 5, h0 - 16), (lat + larg + 5, h1 + 5), (lat - larg - 5, h1 + 5)], x - 5, x + 5, "acier_phosphate", 0)
        for b in (-1, 1): v = v + boulon(15, 9, ch=0).T(rep(x, h0 - 1, lat + b * larg, (0, -1, 0)))
    return p + pave((sc - demi - 12, sc + demi + 12), (h0, h0 + 9), (lat - larg - 14, lat + larg + 14), "acier_phosphate", 0), v


def frein(r, l, z0, sens, s, h): return tourne([(-4, 0), (-4, r), (3, r), (3, r - 9), (l, r - 14), (l, 0)], 18, "gpu_fond").T(rep(s, h, z0 * sens, (0, 0, sens)))      # flasque et tambour


def essieu_ar():
    h, s = HR_AR, SR; p = tourne([(-354, 0), (-354, 30), (354, 30), (354, 0)], 16, "gpu_fond").T(rep(s, h, 0, (0, 0, 1))); v = Piece(); q = Piece()
    for c in (1, -1):
        l = 300.0 * c; p = p + pave((s - 42, s + 42), (h + 24, h + 39), (l - 30, l + 30), "gpu_fond", 0); q = q + lames(s, h + 38, l, 268, 4); a, b = etrier(s, h - 45, h + 88, l, 33, 24); q, v = q + a, v + b
        for e in (-1, 1):                                                        # mains de ressort sous le longeron, boulon d'axe
            for x in (-38, 28): p = p + ex_l([(s + e * 276 - 24, h + 48), (s + e * 276 + 24, h + 48), (s + e * 276 + 34, 508), (s + e * 276 - 34, 508)], l + x, l + x + 10, "gpu_fond", 0)
            v = v + boulon(19, 11).T(rep(s + e * 276, h + 60, l + 38 * c, (0, 0, c)))
        p = p + frein(121, 72, 356, c, s, h)
    return p, q, v


def essieu_av():
    """essieu avant directeur : poutre relevée au milieu, pivots, fusées, leviers et barre d'accouplement, bras inférieurs à baïonnette (silhouette de la planche B)"""
    s, h = G.ROUE_AV["s"], MV.R_AV; C = [(0, 388), (222, 388), (326, 330), (326, 220), (290, 220), (290, 298), (212, 336), (0, 336)]; p = ex_s(C[1:7] + [(-x, y) for x, y in C[6:0:-1]], s - 27, s + 27, "gpu_fond", 0); q, v = Piece(), Piece()
    for c in (1, -1):
        L_ = lambda a, b: (min(a * c, b * c), max(a * c, b * c)); p = p + pave((s - 24, s + 24), (218, 246), L_(320, 356), "gpu_fond", 0) + pave((s - 24, s + 24), (298, 326), L_(320, 356), "gpu_fond", 0)
        q = q + tourne([(-64, 0), (-64, 13), (64, 13), (64, 0)], 10, "acier_phosphate").T(rep(s, 272, 340 * c, (0, 1, 0)))                                                                     # pivot
        p = p + tourne([(-25.5, 0), (-25.5, 24), (25.5, 24), (25.5, 0)], 10, "gpu_fond").T(rep(s, 272, 340 * c, (0, 1, 0))) + pave((s - 23, s + 23), (h - 20, 290), L_(344, 366), "gpu_fond", 0)      # fusée
        p = p + frein(100, 58, 366, c, s, h) + ex_h([(326 * c, s + 6), (352 * c, s + 6), (338 * c, s + 112), (312 * c, s + 112)][::c], 290, 303, "gpu_fond", 0) + pave((228, 292), (287, 392), L_(158, 188), "gpu_fond", 0)      # frein, levier de direction, chape sous le tunnel
        q = q + tourne([(-3, 0), (-3, 9), (13, 13), (19, 8), (19, 0)], 8, "acier_phosphate").T(rep(s + 100, 303, 324 * c, (0, 1, 0)))                                                           # rotule
        q = q + balaye([H(260, 299, 180 * c), H(260, 297, 206 * c), H(260, 240, 230 * c), H(262, 233, 318 * c)], 10.5 / G.IN, 8, "acier_phosphate")                                   # bras inférieur à baïonnette
        q = q + lames(s, 392, 250 * c, 205, 3, 8.8, 46, 12); a, b = etrier(s, 326, 430, 250 * c, 31, 20); q, v = q + a, v + b
    q = q + tourne([(-316, 0), (-316, 9), (316, 9), (316, 0)], 10, "acier_phosphate").T(rep(s + 100, 311.5, 0, (0, 0, 1)))                                                             # barre d'accouplement
    return p, q, v


# ================================================================== roues
def tournee(P, N, fin, ferme=False, seuil=35.0, dec0=0.0, bouts=True):
    """révolution autour de Z du profil P = [(z, r)] en mm, avec un nombre de segments propre à chaque anneau ; fin : une finition ou une par bande ; bouts : disques aux deux extrémités d'un profil ouvert"""
    P = pm(P); k = len(P); nb = k if ferme else k - 1; fins = [fin] * nb if isinstance(fin, str) else list(fin); V_, idx, F, UV, M = [], [], [], [], []
    for (z, r), n in zip(P, N): idx.append(len(V_)); V_ += [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for j in range(n)]
    d = [(P[(i + 1) % k][0] - P[i][0], P[(i + 1) % k][1] - P[i][1]) for i in range(nb)]; typ = ["plat" if abs(b) > 1.5 * abs(a) else "cyl" for a, b in d]; ilots, cour = [], [0]
    for i in range(1, nb):
        a = math.degrees(abs(math.atan2(d[i - 1][0] * d[i][1] - d[i - 1][1] * d[i][0], d[i - 1][0] * d[i][0] + d[i - 1][1] * d[i][1])))
        if typ[i] == typ[i - 1] and a < seuil and fins[i] == fins[i - 1]: cour.append(i)
        else: ilots.append(cour); cour = [i]
    ilots.append(cour); dec = dec0
    for il in ilots:
        Rm = max(max(P[i][1], P[(i + 1) % k][1]) for i in il); arc = 0.0; mc = max(1, math.ceil(2 * math.pi * Rm / 14.0)) if typ[il[0]] == "cyl" else 1
        for i in il:
            h = (i + 1) % k; na, nc = N[i], N[h]; l = math.hypot(*d[i]); g = math.gcd(na, nc); pa, pb = na // g, nc // g; fs = []
            for s in range(g):
                a = b = 0
                if na == nc: fs.append(((0, s), (0, s + 1), (1, s + 1), (1, s))); continue
                while a < pa or b < pb:
                    if b >= pb or (a < pa and (a + 1) / pa <= (b + 1) / pb + 1e-9): fs.append(((0, s * pa + a), (0, s * pa + a + 1), (1, s * pb + b))); a += 1
                    else: fs.append(((0, s * pa + a), (1, s * pb + b + 1), (1, s * pb + b))); b += 1
            for f in fs:
                an = [360.0 * j / (nc if c else na) for c, j in f]; m = sum(an) / len(an); pc = min(int(m // (360.0 / mc)), mc - 1); F.append([idx[h if c else i] + j % (nc if c else na) for c, j in f]); M.append(fins[i])
                UV.append([(x * RAD * Rm + dec + 60 * pc, arc + (l if c else 0)) if typ[i] == "cyl" else (P[h if c else i][1] * math.cos(x * RAD) + dec, P[h if c else i][1] * math.sin(x * RAD)) for x, (c, _) in zip(an, f)])
            arc += l
        dec += 1000.0
    if not ferme and bouts:
        for i, s in ((0, -1), (k - 1, 1)): q = list(range(N[i]))[::s]; F.append([idx[i] + j for j in q]); UV.append([(V_[idx[i] + j][0] * s + dec, V_[idx[i] + j][1]) for j in q]); M.append(fins[0 if i == 0 else -1]); dec += 100
    return Piece().ajoute(V_, F, UV, M)


def pave_roue(ch, t0, t1, fin, biais=0.0, z0=0.0, milieu=True):
    """pavé de gomme : profil ch [(z, r)] étiré de t0 à t1 degrés ; ses deux points extrêmes sont noyés dans la carcasse (sans dessous) ; milieu : une arête de plus au milieu des faces visibles, pour la rondeur ; biais : degrés par mm de largeur"""
    k = len(ch); tm = (t0 + t1) / 2; L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(ch, ch[1:])])] / G.IN; rm = max(r for _, r in ch) / G.IN; pos = lambda x, z, r: (r * math.cos(math.radians(x + biais * (z - z0))) / G.IN, r * math.sin(math.radians(x + biais * (z - z0))) / G.IN, z / G.IN)
    P = [pos(x, *q) for x in (t0, t1) for q in ch] + ([pos(tm, *q) for q in ch[1:-1]] if milieu else []); a, b, m = range(k), range(k, 2 * k), [None] + list(range(2 * k, 3 * k - 2)) + [None]; u = math.radians(t1 - t0) / 2 * rm; F, UV = [], []
    def f(*q): F.append([i for i, _, _ in q]); UV.append([(x, L[j]) for _, x, j in q])
    for j in range(k - 1):
        A, B, C, D = (a[j], -u, j), (b[j], u, j), (b[j + 1], u, j + 1), (a[j + 1], -u, j + 1)
        if not milieu: f(A, B, C, D)
        elif j == 0: f(A, B, C, (m[1], 0, 1), D)
        elif j == k - 2: f(A, (m[j], 0, j), B, C, D)
        else: M0, M1 = (m[j], 0, j), (m[j + 1], 0, j + 1); f(A, M0, M1, D); f(M0, B, C, M1)
    for q, s in ((list(a), 1), (list(b)[::-1], -1)): F.append(q); UV.append([(ch[j % k][0] / G.IN * s + 10 * s, ch[j % k][1] / G.IN) for j in q])
    return P, F, UV, fin


TRAITS = {"1": (.30, [[(0, .74), (.24, 1), (.24, 0)]]), "8": (.56, [[(.28, .54), (.06, .70), (.06, .86), (.28, 1), (.50, .86), (.50, .70), (.28, .54), (0, .36), (0, .14), (.28, 0), (.56, .14), (.56, .36), (.28, .54)]]), "5": (.54, [[(.50, 1), (.07, 1), (.03, .56), (.32, .62), (.54, .32), (.32, 0), (0, .10)]]),
          "/": (.36, [[(0, -.06), (.36, 1.06)]]), "7": (.52, [[(0, 1), (.52, 1), (.18, 0)]]), "0": (.54, [[(.16, 0), (0, .25), (0, .75), (.16, 1), (.38, 1), (.54, .75), (.54, .25), (.38, 0), (.16, 0)]]), "R": (.56, [[(0, 0), (0, 1), (.38, 1), (.55, .77), (.38, .52), (0, .52)], [(.30, .52), (.56, 0)]]), "4": (.56, [[(.42, 0), (.42, 1), (0, .30), (.56, .30)]]), " ": (.34, [])}


def relief(texte, R, Hl, z, phi=90.0, demi=1.3, haut=1.0):
    """mot moulé en relief sur le flanc : cordons à deux versants, au rayon R, centré sur l'angle phi (degrés) ; z(r) donne la surface du flanc"""
    w = [TRAITS[c][0] * Hl for c in texte]; e = .24 * Hl; L = sum(w) + e * (len(w) - 1); x0 = -L / 2; P, F, UV = [], [], []
    for c, l in zip(texte, w):
        for q in TRAITS[c][1]:
            q = [np.array([x0 + x * Hl, (y - .5) * Hl]) for x, y in q]; ferme = np.linalg.norm(q[0] - q[-1]) < 1e-9; q = q[:-1] if ferme else q; n = len(q); D = [norme(q[(i + 1) % n] - q[i]) for i in range(n if ferme else n - 1)]; N = [np.array([-d[1], d[0]]) for d in D]; o = len(P)
            for i in range(n):
                a = N[i - 1] if i or ferme else N[0]; b = N[i] if i < len(N) else N[-1]; m = (a + b) / max(1 + a @ b, .55) * demi
                for s, hh in ((-1, -.5), (0, haut), (1, -.5)): x, y = q[i] + s * m; r = R + y; t = math.radians(phi) - x / R; P.append((r * math.cos(t) / G.IN, r * math.sin(t) / G.IN, (z(r) + hh) / G.IN))
            for i in range(len(D)):
                j = (i + 1) % n; l_ = math.dist(q[i], q[j]) / G.IN
                for a in (0, 1): F.append((o + 3 * i + a, o + 3 * i + a + 1, o + 3 * j + a + 1, o + 3 * j + a)); UV.append([(i * .7, a * .06), (i * .7, a * .06 + .06), (i * .7 + l_, a * .06 + .06), (i * .7 + l_, a * .06)])
            if not ferme: F += [(o, o + 2, o + 1), (o + 3 * n - 3, o + 3 * n - 2, o + 3 * n - 1)]; UV += [[(9, 0), (9.1, 0), (9.05, .05)]] * 2
        x0 += l + e
    return P, [q[::-1] for q in F], [q[::-1] for q in UV], "pneu"                # faces tournées vers le dehors


RJ_AV = 142.0                                                                    # bord de la jante avant relevé sur la planche B (liseré r 132, contre 175 à l'arrière pour une cote de 181) et confirmé par la planche A ; la cote commune (165) la ferait trop grande
AR = dict(R=MV.R_AR, l=G.ROUE_AR["l"], rj=G.ROUE_AR["r_jante"], n=30, r_flanc=257.0, r_voile=119.0, r_ecrou=84.0, r_moyeu=56.0, r_chapeau=46.0, r_trou=91.0, z_voile=-8.0, z_jante=81.0, z_chapeau=71.0, ecrou=20.0, lisere=2)
AV = dict(R=MV.R_AV, l=G.ROUE_AV["l"], rj=RJ_AV, n=24, r_flanc=203.0, r_voile=104.0, r_ecrou=68.0, r_moyeu=45.0, r_chapeau=37.0, r_trou=74.0, z_voile=-4.0, z_jante=77.0, z_chapeau=66.0, ecrou=17.0, lisere=1)
SEG, DEMI = 40, 20                                                               # segments des cercles visibles, des cercles cachés


def pneu(d, texte=None):
    """carcasse fermée ; pavés à part, sans dessous. Les entailles d'épaule s'arrêtent 10 mm avant le cordon du flanc (planche B). Repère de la roue : Z vers l'extérieur du chariot."""
    R, b, rj, rf, n = d["R"], d["l"] / 2, d["rj"], d["r_flanc"], d["n"]; g = R - rj; flanc = [(b - 3.4, rf + 10), (b - .1, rf + 1.8), (b - 1.4, rf - 1.4), (b, rf - .17 * g), (b - 7.0, rf - .48 * g), (b - 14.5, rj + 3.0), (b - 18.5, rj - 1.5)]      # épaule, cordon, flanc bombé, talon
    dedans = [(-b + 18.5, rj - 1.5), (-b + 8, rf - .5 * g), (-b, rf - .2 * g), (-b + 3.4, rf + 10), (-b + 20, R - 12), (b - 20, R - 12)]; P = dedans + flanc; c = tournee(P, [DEMI] * 6 + [SEG] * 7, "pneu", ferme=True, seuil=40); pa = 360.0 / n; fe, fc = math.degrees(8.0 / R), math.degrees(4.0 / R); pav = Piece()
    ext = [(23, R - 16), (23, R - .6), (b - 18, R - 3), (b - 1.3, rf + 10), (b - 6, rf + 8)]; inte = [(-b + 5, rf + 6), (-b + 18, R - 3), (-23, R - .6), (-23, R - 16)]; r1, r2 = [(3.2, R - 16), (3.2, R), (19.5, R - .3), (19.5, R - 16)], [(-19.5, R - 16), (-19.5, R - .3), (-3.2, R), (-3.2, R - 16)]
    for k in range(n):
        x = k * pa; pav.ajoute(*pave_roue(ext, x + fe / 2, x + pa - fe / 2, "pneu_use", .03, 23)); pav.ajoute(*pave_roue(inte, x + pa * .5 + fe / 2, x + pa * 1.5 - fe / 2, "pneu_use", .03, -23, False)); x += pa * .2
        pav.ajoute(*pave_roue(r1, x + fc / 2, x + pa - fc / 2, "pneu_use", .24, 3.2, False)); pav.ajoute(*pave_roue(r2, x + fc / 2, x + pa - fc / 2, "pneu_use", -.24, -3.2, False))
    if texte: q = sorted((r, z) for z, r in flanc); pav.ajoute(*relief(texte, rf - .32 * g, .13 * g, lambda r: float(np.interp(r, [a for a, _ in q], [a for _, a in q]))))
    return c, garde_sens(pav)


def jante(d):
    """jante noire creuse à liseré clair, voile, fût du moyeu, obturateur et valve ; écrous et goujons ; chapeau champagne à flanc métal"""
    rj, zj, zv, rv, rm, rc, zc = (d[k] for k in ("rj", "z_jante", "z_voile", "r_voile", "r_moyeu", "r_chapeau", "z_chapeau")); v = Piece()
    P = [(zv - 12, rm - 8), (zv - 12, rv - 6), (-zj + 12, rj - 27), (-zj + 1, rj - 7), (-zj + 1, rj + 1.5), (zj, rj + 2.0), (zj + 1.2, rj - 1.0), (zj - 1.6, rj - 4.6), (zj - 34, rj - 11), (zj - 40, rj - 19), (zv + 8, rj - 25), (zv + 1, rv + 6), (zv, rv - 2), (zv, rm + 9), (zv + 6, rm + 1), (zc - 33, rm), (zc - 31, rc - 8)]
    j = tournee(P, [16] * 5 + [SEG] * 7 + [DEMI] + [28] * 4, ["gpu_jante"] * (7 - d["lisere"]) + ["inox"] * d["lisere"] + ["gpu_jante"] * 10, ferme=True, seuil=38); e = d["ecrou"] / math.sqrt(3); k6 = d["ecrou"] / 20.0
    for k in range(5):
        x = math.radians(72 * k); v = v + (tourne([(-1, e), (14.5, e), (16.5, e * .84), (16.5, 6.2 * k6)], 6, "visserie", seuil=20) + tourne([(16.3, 6.2 * k6), (22, 5.6 * k6), (22, 0)], 6, "visserie", seuil=40)).T(tra(d["r_ecrou"] * math.cos(x) / G.IN, d["r_ecrou"] * math.sin(x) / G.IN, zv / G.IN))
    c = tourne([(zc - 33, 0), (zc - 33, rc + 2.6), (zc - 28.5, rc + 2.6), (zc - 27.5, rc), (zc - 2.6, rc - .4), (zc, rc - 3.6), (zc + .5, 0)], 28, "inox", seuil=30, fins=["inox"] * 4 + ["inox_poli", "gpu_moyeu"])
    j = j + tourne([(-1, 0), (-1, 9.0), (2.0, 8.0), (2.4, 0)], 8, "caoutchouc_noir", seuil=60).T(tra(-d["r_trou"] / G.IN, 0, zv / G.IN)); x = math.radians(216); r = rj - 27      # obturateur du trou bas du voile
    return j + tourne([(0, 0), (0, 5.5), (8, 4.0), (38, 4.0), (38, 0)], 6, "caoutchouc_noir").T(repere(np.array([r * math.cos(x), r * math.sin(x), zv + 14]) / G.IN, (-.25 * math.cos(x), -.25 * math.sin(x), 1))), v, c      # valve


# ================================================================== assemblage
def pieces():
    L = []

    def met(p, nom, libelle, ref, eclate, os_="CHARIOT", atlas="N", densite=1.0, niv=0, **k): L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas=atlas, densite=densite, niv=niv, **k))
    met(parechoc_av(), "CHASSIS_PARECHOC_AV", "Pare-chocs avant : tôle épaisse pliée, coins à 45 degrés, bas relevé aux coins", "[M] planches A et B", (0, 0, 20)); q, v = quincaillerie_av()
    met(q, "CHASSIS_CHARNIERES_AV", "Pattes à charnière du pare-chocs et semelles de l'arceau", "[M] planche A ; semelles [E]", (0, 4, 24)); met(v, "CHASSIS_VIS_PARECHOC_AV", "Vis du pare-chocs avant et de ses pattes", "[P] planches A et B", (0, 4, 28), niv=1, ouvert=1)
    for c, n, m in ((1, "G", "gauche"), (-1, "D", "droit")):
        a, b, d = feux_av(c); met(a, "CHASSIS_FEU_AV_" + n, "Feu avant %s : cadre noir en creux et réflecteur, qui tournent autour du coin" % m, "[M] planches A, B et C", (6 * c, 0, 26), densite=1.4); met(b, "CHASSIS_GLACE_AV_" + n, "Glace claire du feu avant %s" % m, "[M] planche C", (7 * c, 0, 30), atlas="V"); met(d, "CHASSIS_DIODES_AV_" + n, "Deux rangées de diodes blanches du feu avant %s" % m, "[P] planche C", (6.5 * c, 0, 28), atlas="L")
    j = jupe(); cad, nid = catadioptre(); bo = boucles(); gb, eq, vg = garde_boue()
    for c, n, m, m2 in ((1, "G", "gauche", "gauche"), (-1, "D", "droite", "droit")):
        x = (lambda p: p) if c > 0 else miroir
        met(x(j), "CHASSIS_JUPE_" + n, "Jupe latérale %s, entaillée au-dessus de la roue avant" % m, "[M] planches A et B", (14 * c, 0, 0)); met(x(cad), "CHASSIS_CATADIOPTRE_" + n, "Catadioptre rouge %s de la jupe" % m2, "[M] planche B", (18 * c, 0, 0), densite=1.3); met(x(nid), "CHASSIS_NID_" + n, "Relief en nid d'abeilles du catadioptre %s" % m2, "[E] pas du relief", (20 * c, 0, 0), niv=1, ouvert=1)
        met(x(bo), "CHASSIS_BOUCLES_" + n, "Boucles d'arrimage sous la jupe %s" % m, "[M] planche B", (10 * c, -8, 0)); met(x(gb), "CHASSIS_GARDE_BOUE_" + n, "Garde-boue arrière %s à lèvre roulée" % m2, "[M] planches A et B", (18 * c, 8, 0)); met(x(eq), "CHASSIS_EQUERRES_" + n, "Équerres du garde-boue %s et bavette de caoutchouc" % m2, "[E]", (14 * c, 4, 0), densite=.6); met(x(vg), "CHASSIS_VIS_GARDE_BOUE_" + n, "Vis du garde-boue %s" % m2, "[E]", (20 * c, 8, 0), niv=1, ouvert=1)
    met(parechoc_ar(), "CHASSIS_PARECHOC_AR", "Pare-chocs arrière : tôle pliée, bas rentrant, retours jusqu'aux garde-boue", "[M] planche B", (0, 0, -20)); v = Piece()
    for x in (-265, 265): v = v + vis(8.0, 5.5).T(rep(SR1, 425, x, (1, 0, 0))) + petite(4.6, 3.6).T(rep(SR1, 534, x - 9, (1, 0, 0))) + petite(4.6, 3.6).T(rep(SR1, 534, x + 9, (1, 0, 0)))
    met(v, "CHASSIS_VIS_PARECHOC_AR", "Vis du pare-chocs arrière", "[P] planche C", (0, 0, -26), niv=1, ouvert=1)
    for c, n, m in ((1, "G", "gauche"), (-1, "D", "droit")):
        a, b, d = feux_ar(c); met(a, "CHASSIS_FEU_AR_" + n, "Feu arrière %s : embase noire et corps rouge" % m, "[M] planche B", (0, 0, -24), densite=1.3); met(b, "CHASSIS_GLACE_AR_" + n, "Glace rouge en cuvette du feu arrière %s" % m, "[M] planche B", (0, 0, -29), atlas="V"); met(d, "CHASSIS_DIODES_AR_" + n, "Matrice de diodes rouges du feu arrière %s" % m, "[P] planche B", (0, 0, -26.5), atlas="L", ouvert=1)
    a, b = attelage(); met(a, "CHASSIS_ATTELAGE", "Boîte d'attelage arrière sous le pare-chocs, sur sa traverse", "[M] planche C", (0, -8, -16)); met(b, "CHASSIS_BROCHE", "Broche d'attelage et sa goupille en anneau", "[E]", (0, 6, -18), niv=1)
    a, b = crochets(); met(a, "CHASSIS_CROCHETS_AV", "Étriers et blocs de prise sous le pare-chocs avant", "[P] planche A ; formes [E]", (0, -10, 16)); met(b, "CHASSIS_VIS_CROCHETS", "Vis des blocs de prise", "[P] planche A", (0, -10, 20), niv=1, ouvert=1)
    a, b = ossature(); met(a, "CHASSIS_PLATEAU", "Plateau : plancher plat qui porte la caisse", "[M] planche B", (0, -4, 0), densite=.4); met(b, "CHASSIS_OSSATURE", "Longerons en tube carré et traverses", "[E]", (0, -8, 0), densite=.4)
    met(dessous(), "CHASSIS_DESSOUS", "Tôles de fond, tunnel central et joues des passages de roue", "[E] ; hauteurs [M] planche B", (0, -14, 0), densite=.4)
    met(joint_assise(), "CHASSIS_JOINT_ASSISE", "Joint de caoutchouc entre le plateau et la caisse", "[E]", (0, 3, 0), densite=.4); met(faisceau(), "CHASSIS_FAISCEAU", "Câbles des feux sous gaine et butées de caoutchouc de l'essieu arrière", "[E]", (0, -11, 0), densite=.5)
    a, b, v = essieu_ar(); met(a, "CHASSIS_ESSIEU_AR", "Essieu arrière rigide, mains de ressort, flasques et tambours de frein", "[E]", (0, -18, 0), densite=.6); met(b, "CHASSIS_LAMES_AR", "Ressorts à lames arrière et leurs étriers", "[E]", (0, -13, 0), densite=.6); w = v
    a, b, v = essieu_av(); met(a, "CHASSIS_ESSIEU_AV", "Essieu avant directeur : poutre, fusées et leviers", "[E] ; silhouette [P] planche B", (0, -18, 0), densite=.6); met(b, "CHASSIS_DIRECTION", "Pivots, bras inférieurs, barre d'accouplement et ressorts avant", "[E] ; silhouette [P] planche B", (0, -13, 0), densite=.6); met(w + v, "CHASSIS_BOULONS_ESSIEUX", "Boulons des essieux et des ressorts", "[E]", (0, -20, 0), densite=.6, niv=1, ouvert=1)
    for d, n, m, t in ((AV, "AV", "avant", None), (AR, "AR", "arrière", "185/70 R 14")):
        c_, p_ = pneu(d, t); j_, e_, k_ = jante(d)
        for c, x, f in ((1, "G", "gauche"), (-1, "D", "droite")):
            o = "ROUE_%s_%s" % (n, x); M = repere(MV.CENTRES[o], (c, 0, 0), (0, 1, 0)); s = lambda p: (garde_sens(p.T(M)) if getattr(p, "sens", False) else p.T(M))
            met(s(c_), o + "_PNEU", "Pneu %s %s : flanc lisse et talons" % (m, f), "[M] planche B", (16 * c, 0, 0), os_=o, densite=.8); met(s(p_), o + "_PAVES", "Pavés de la bande de roulement %s %s" % (m, f), "[M] pas et largeurs, planches A et B" + (" ; dimension [O] planche B" if t else ""), (16 * c, 0, 0), os_=o, densite=.8, ouvert=1)
            met(s(j_), o + "_JANTE", "Jante creuse noire %s %s à liseré clair" % (m, f), "[M] planche B ; profil [P] planche A", (22 * c, 0, 0), os_=o); met(s(e_), o + "_ECROUS", "Cinq écrous de la roue %s %s" % (m, f), "[M] planche B", (27 * c, 0, 0), os_=o, niv=1, ouvert=1); met(s(k_), o + "_CHAPEAU", "Chapeau de moyeu %s %s" % (m, f), "[M] planche B", (29 * c, 0, 0), os_=o, densite=1.3)
    return apercu(L)


def apercu(L):
    """construction « brut » : normales pondérées dès maintenant, comme dans la construction finale, pour juger les pans pliés sur les images de contrôle"""
    if "brut" not in sys.argv: return L
    import atlas as AT
    for d in L:
        if not hasattr(d["p"], "data"): d["p"] = objet(d["p"], d["nom"], angle=getattr(d["p"], "angle", 35.0)); AT.normales_ponderees(d["p"])
    return L


def _feux():
    u = (PLAN_AV.L[I_FE] + PLAN_AV.L[I_FS]) / 2; l, s = PLAN_AV.place(u, 6); F = []
    for c, n in ((1, "g"), (-1, "d")):
        F.append(dict(nom="phare_" + n, genre="phare", p=tuple(H(s, FA["h"], c * l)), dir=(.42 * c, -.08, .90), piece="CHASSIS_DIODES_AV_" + n.upper())); F.append(dict(nom="arriere_" + n, genre="arriere", p=tuple(H(SR1 + 24, sum(FR["h"]) / 2, c * sum(FR["lat"]) / 2)), dir=(0, 0, -1.0), piece="CHASSIS_DIODES_AR_" + n.upper()))
    return F


FEUX = _feux()
