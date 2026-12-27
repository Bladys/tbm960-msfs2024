# -*- coding: utf-8 -*-
"""Brouillon 4 : caisson de la batterie, ses bouches, son fil de retenue ; colliers et bagues fermes communs."""
import sys; sys.dont_write_bytecode = True
from atelier import *
import neuf1 as _N1, neuf2 as _N2, neuf3 as _N3
for _m in (_N2, _N3): globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})
_PA = _N1._PA; CONTOUR_CAISSON, _froisse, A_S = _PA.CONTOUR_CAISSON, _PA._froisse, _PA.A_S
S_RELIEF = (58.95, 59.10, 59.25, 59.45, 59.70, 60.20, 60.80, 61.40, 62.00, 62.60, 63.20, 64.00, 65.00, 66.00, 67.00, 68.00, 69.00, 69.60)      # [V] saillie du flanc bombe : decalage des rangs du gaufrage mesure sur six vues (846, 854, 874, 876, 877, 906), ecart moyen 0,006 in ; au-dela de s 66,5, cache par le joint : [E]
B_RELIEF = (0, .11, .18, .32, .38, .52, .71, .86, .98, 1.08, 1.10, 1.12, 1.10, 1.06, .98, .76, .30, 0)
# >>> debut
def _talus_caisson(s):
    """[V] Hauteurs des deux talus du bombe (877, 854, 874, 876, 906, corrigees de la saillie) : bas, debut et fin du plat, haut. La tache claire du haut est ce talus, tourne vers le ciel ; la bande sombre du bas, l'autre, tourne vers le sol."""
    return -4.72, np.interp(s, (58.95, 59.5, 60.5, 61.5, 62.3, 63.0, 64.0, 65.2, 66.3, 67.3, 69.6), (-4.60, -4.22, -4.02, -3.87, -3.77, -3.77, -3.87, -4.00, -4.15, -4.28, -4.50)), np.interp(s, (58.95, 59.3, 59.5, 60.3, 61.3, 62.2, 63.0, 63.8, 64.6, 65.0, 65.5, 66.5, 69.6), (.50, .32, .26, .18, .07, -.05, -.03, .12, .28, .41, .50, .55, .58)), .70


def _relief_caisson(y, s):
    """Flanc bombe [V] : plat devant, pli franc a s = 59,0 (un tiers de pouce en un demi-pouce), montee jusqu'a 1,1 in vers s = 63."""
    b0, b1, h0, h1 = _talus_caisson(s); return np.interp(s, S_RELIEF, B_RELIEF) * np.clip((h1 - y) / (h1 - h0), 0, 1) * np.clip((y - b0) / (b1 - b0), 0, 1)


def _enveloppe_caisson():
    """Feuille d'inox gaufree qui habille le caisson, coque FERMEE, repliee par-dessus les aretes (rayon .2) : pas de baguette ni d'agrafe.
    UV en pouces : u suivant l'axe de l'avion, v le long du contour (v = y sur le flanc) ; les rangs passent sans coupure du flanc au dessus et a la face avant."""
    c = adouci(CONTOUR_CAISSON, [.8, .8, .20, 6.0, .8], 22.5); n = len(c); i0 = next(i for i in range(n) if c[i][0] > 22.5 and c[(i + 1) % n][0] > 22.5 and c[(i + 1) % n][1] - c[i][1] > 4); c = c[i0:] + c[:i0]; a, b = np.array(c[0]), np.array(c[1])
    # contour : flanc de bas en haut (hauteurs qui suivent les plis du bombe), ourlet ecrase, pli du dessus, dessus, face cachee, dessous
    fixes = [a[1], -7.6, -5.9]; haut = [.93, 1.08, 1.17, 1.24, 1.31, 1.37]; nf = len(fixes) + 15 + len(haut); R = []
    for i in range(1, n):
        p, q = np.array(c[i]), np.array(c[(i + 1) % n]); L = float(np.linalg.norm(q - p)); vu = q[1] > 1 and q[0] > 13; k = max(1, math.ceil(L / (1.05 if vu else 5.0))); T = [t / k for t in range(k)]
        if i == 5 or (vu and L > 2 and p[0] > 21.5): T = [0, .10, .22] + [t for t in T if t > .3]                               # points serres pres du pli
        R += [p + (q - p) * t for t in T]
    R = np.array(R); arc = b[1] + np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; fin = arc[-1] + float(np.linalg.norm(a - R[-1])); m = nf + len(R)
    # [V] arete avant : pli arrondi, bande d'ourlet d'un quart de pouce, gorge sombre, puis les rangs (906, 877)
    ST = [(55.80, .24), (55.82, .13), (55.90, .045), (56.02, -.012), (56.09, -.012), (56.125, .030), (56.21, .032), (56.26, 0)] + [(s, 0) for s in (56.6, 57.1, 57.6, 58.15, 58.65, 58.95, 59.08, 59.25, 59.45, 59.70, 60.2, 60.8, 61.4, 62.0, 62.6, 63.2, 64.0, 64.7, 65.3, 66.0, 66.35, 66.7, 67.3, 68.2, 69.0, 69.6, 70.7)]
    V_, W_ = [], []
    for s, e in ST:
        b0, b1, h0, h1 = _talus_caisson(s); ys = np.array(fixes + [b0 - .07, b0 + .02, (b0 + b1) / 2, b1 - .04, b1 + .06] + [b1 + (h0 - b1) * t for t in (.28, .50, .65, .77, .88)] + [h0 - .07, h0 + .01, (h0 + h1) / 2, h1 - .03, h1 + .05] + haut); C = np.vstack([np.c_[a[0] + (b[0] - a[0]) * (ys - a[1]) / (b[1] - a[1]), ys], R]); v = np.r_[ys, arc]
        d = np.roll(C, -1, 0) - np.roll(C, 1, 0); N = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; k = min(1.0, max(0.0, (s - 55.8) / .6)); ar = 1 - .8 * min(1.0, max(0.0, (s - 66.1) / .4)); pres = np.clip(1 - np.abs(v - 1.30) / .55, 0, 1) * (.45 + .55 * k) * ar      # froissement de la feuille : fort pres du pli du dessus, faible ailleurs
        o = np.interp(v, (.93, 1.08, 1.17, 1.24, 1.31, 1.37, 1.44, 1.56, 1.72, 2.0), (0, .015, .025, -.030, -.055, -.012, .030, .030, .010, 0)) * (1 + .6 * _froisse(s / 1.1, v / .5, 5)) * k * ar                        # [V] ourlet ecrase, clair, au-dessus d'un creux sombre
        g = o + pres * (.030 * _froisse(s / .52, v / .24, 2) + .022 * _froisse(s / .31 + 7, v / .17, 4)) + k * .016 * _froisse(s / 1.9, v / 1.7) * (1 - pres); q = C - N * e + N * g[:, None]; q[:nf, 0] += _relief_caisson(ys, s)
        ct = np.zeros(m); ct[:nf] = .47 * np.sqrt(np.clip(1 - ((ys + .35) / 1.02) ** 2, 0, 1)) * np.interp(s, (58.3, 58.95, 59.7, 60.8), (0, 1, 1, 0))      # [V] le pli contourne la bride de la mise a l'air
        bo = .035 if s < 56.12 else 0; z = s + ct + .021 * (1.6 - q[:, 1]) * max(0.0, min(1.0, (58.1 - s) / 2.1)); V_ += [ps(x, y, c_) for (x, y), c_ in zip(q, z)]; W_ += [(c_ + (.11 * w + bo) * _froisse(s / .33, t / .21, 8), t + (.085 * w + bo) * _froisse(s / .29, t / .19, 9)) for c_, t, w in zip(z, v, pres)]      # l'arete avant penche de .021 [F] ; rangs brouilles dans les plis
    V_ = np.array(V_); W_ = np.array(W_); kv = 2.08 / (12 * .168)                                                            # une repetition de l'image fait 12 rangs ; pas des rangs mesure .168 in [V]
    F, UV = [], []
    for i in range(len(ST) - 1):
        for j in range(m):
            f = (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j); w = W_[list(f)].copy()
            if j == m - 1: w[1:3, 1] = fin
            F.append(f); UV.append([(float(x), float(y) * kv) for x, y in w])
    p = Piece().ajoute(V_, F, UV, "gaufre"); q = V_[:m]; z0 = len(V_) - m
    p = p + Piece().ajoute(q, [tuple(range(m))[::-1]], [[(float(x) - 22.72 + 55.75, float(y) * kv) for x, y, _ in q[::-1]]], "gaufre") + Piece().ajoute(V_[z0:], [tuple(range(m))], [[(float(x), float(y) * kv) for x, y, _ in V_[z0:]]], "gaufre")
    if np.cross(V_[1] - V_[0], V_[m + 1] - V_[1])[0] < 0:                                                                     # normales vers l'exterieur
        p.f = [t[::-1] for t in p.f]; p.uv = [t[::-1] for t in p.uv]
    # bord releve de la feuille devant les deux gaines rouges, coque FERMEE : pli incline, puis bande droite coupee net a s = 66.55 [V]
    H, K_ = [], [(22.60, 1.26, 1.24), (22.700, 1.42, 1.41), (22.695, 1.60, 1.61), (22.535, 1.84, 1.90), (22.50, 0, 2.30), (22.465, 0, 2.33), (22.455, 1.40, 2.9)]
    for s, h, d in ((66.33, 1.60, .10), (66.44, 1.72, .03), (66.52, 1.80, .005), (66.575, 1.92, 0), (66.605, 2.07, 0), (66.63, 2.18, 0), (66.72, 2.21, 0), (67.0, 2.20, 0), (67.35, 2.22, 0), (67.75, 2.21, 0), (68.2, 2.23, 0), (68.75, 2.21, 0), (69.4, 2.22, 0), (70.1, 2.21, 0), (70.7, 2.22, 0)):
        e = np.array([0, .25, .15, .15, 1, 1, 0]) * .014 * _froisse(s / .45, np.arange(7) * .8, 7); H += [(ps(x - d + t, min(y, h - .02) if y else h, s), (s + .05 * j * float(_froisse(s / .4, w / .3, 3)), w)) for j, ((x, y, w), t) in enumerate(zip(K_, e))]
    n, m = len(K_), len(H) // len(K_); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]; P_ = np.array([t[0] for t in H])
    p = p + Piece().ajoute(P_, F, [[(H[t][1][0], H[t][1][1] * kv) for t in f] for f in F], "gaufre")
    # [V] liseret pince de l'arete avant, clair et mince, un peu ondule (906 : x 1329)
    Y_ = np.linspace(1.30, -3.70, 11); S_ = [[(x + .02 * float(_froisse(i * .7, 2.2, 13)), y, A_S - (55.80 + .021 * (1.6 - y) + s + .012 * float(_froisse(i * .9, 5.1, 12)))) for x, s in ((22.44, .02), (22.44, -.10), (22.50, -.11), (22.50, .02))] for i, y in enumerate(Y_)]
    return p + loft(S_, "alu_brut", bouts=(True, True))


def caisson():
    """Caisson habille d'une feuille d'inox gaufree, bas arriere gauche de la baie : l'enveloppe, puis ses ferrures."""
    p = Piece()
    # mise a l'air du flanc [V] : bride evasee de 1.72 enfoncee dans la feuille, gradins, bague brillante, tube de 1.10 a levre fine, saillie .85 ; deux gouttes de brasure
    M = repere(V(22.68, -.35, 58.52), (1, 0, 0), (0, 0, -1)); p = p + _anneau([(-.10, .50), (-.10, .855), (.015, .862), (.036, .850), (.060, .785), (.088, .715), (.120, .668), (.140, .655), (.150, .632), (.166, .628), (.180, .640), (.200, .640), (.214, .628), (.226, .590), (.250, .556), (.800, .550), (.835, .546), (.850, .532), (.840, .516), (.800, .508)], 32, "inox_tube", 60).T(M) + tige(.02, .10, .52, 24, "interieur_noir", 0).T(M)
    p = p + somme([_plein([(-.01, .035), (.012, .033), (.028, .020)], 7, "inox_soudure", 60).T(repere((M @ np.array([.60 * math.cos(t), .60 * math.sin(t), z, 1]))[:3], (1, 0, 0))) for t, z in ((3.02, .21), (3.22, .235))])
    # fond sombre ou plongent les deux gaines rouges, derriere le bord releve de la feuille
    M = repere(V(21.72, 1.715, 67.62), norme((.069, 1, 0)), (0, 0, -1)); p = p + bloc(adouci([(-.92, -.70), (.62, -.70), (.62, 1.05), (-.30, 1.05), (-.92, .55)], .3), -.06, .012, .008, "interieur_noir").T(M)
    # les deux bouches de la face avant : bride a quatre vis, bec soude que coiffe la gaine ; la premiere est inclinee vers le bas, dans l'axe de sa gaine [V] (906, 874)
    for x, y, r_, e, D in ((19.70, -3.20, .72, .36, (0, -.25, .45)), (18.25, -4.45, .50, .24, (0, 0, 1))):
        o = V(x, y, 55.8 + .021 * (1.6 - y)); M = repere(o, (0, 0, 1)); p = p + _anneau([(-.05, r_ - .08), (-.05, r_ + e), (.06, r_ + e), (.08, r_ + e - .03), (.09, r_ - .08)], 26, "alu_brut", 25).T(M) + aux(_vis_b(.10, "visserie", 7), [polaire(r_ + e * .60, 90 * i + 45) for i in range(4)], .08).T(M)
        p = p + _anneau([(-.10, r_ - .08), (-.10, r_ + .05), (.14, r_ + .05), (.17, r_), (.62, r_), (.66, r_ + .025), (.72, r_ + .02), (.74, r_ - .08)], 26, "alu_brut").T(repere(o, D))
    # ferrure doree du tirant : patte vissee a l'arete avant du caisson, oeil ou s'attache le fil de retenue [V] (906 : 1333, 1290)
    M = repere(V(22.30, -4.05, 55.92), (0, 0, 1), (1, 0, 0)); p = p + bloc(enveloppe([(-.34, 0, .20), (.20, 0, .20), (.20, -.26, .10)], 14), -.03, .10, .02, "cadmium_clair", bas=.02).T(M) + _vis_b(.13, "cadmium_jaune").T(M @ tra(-.34, 0, .10)) + _plein([(-.10, .13), (.24, .13), (.27, .10)], 12, "cadmium_clair").T(M @ tra(.20, 0, 0)) + tore(0, .085, .022, 10, 5, "inox_poli").T(M @ tra(.22, -.28, .10) @ rot("Y", 90))
    p = p + _vis_b(.12, "bronze").T(repere(V(22.70, -5.59, 56.10), (1, 0, 0)))                                                # [V] vis bronze de l'ourlet
    # patte et fil de retenue : feuillard d'acier replie par-dessus l'arete avant du dessus, vis et oeil [V] (877, 906)
    M = np.array([[0, 0, 1, 21.70], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]]); p = p + bloc([(55.66, 1.36), (55.70, 1.36), (55.71, 1.78), (55.76, 1.83), (56.42, 1.775), (56.42, 1.815), (55.74, 1.875), (55.67, 1.80)][::-1], -.25, .25, .008, "inox_poli", bas=.008).T(M) + _vis_b(.14, "bronze").T(repere(V(21.70, 1.83, 56.12), (.05, 1, 0))) + tore(0, .10, .025, 12, 5, "inox_poli").T(repere(V(21.70, 1.95, 55.92), (1, 0, 0)))
    F_ = souple([V(21.70, 1.98, 55.82), V(21.80, 2.00, 55.45), V(22.2, 1.94, 54.87), V(22.8, 1.42, 54.30), V(23.5, .28, 53.66), V(23.95, -.55, 53.45), V(24.2, -1.45, 53.57), V(24.32, -2.47, 53.88), V(24.35, -3.40, 54.28), V(24.25, -4.55, 54.74), V(24.05, -5.40, 55.10), V(23.75, -5.90, 55.38), V(23.48, -6.03, 55.56), V(23.22, -5.85, 55.68), V(22.92, -5.25, 55.72), V(22.65, -4.60, 55.74), V(22.52, -4.40, 55.80)], .3)
    p = p + balaye(allege(F_, 9.0), .032, 6, "inox_poli", lg=40) + _manche(F_, .02, .50, .032, "nickel", 8, .035, .01) + _manche(F_, float(longueur(F_)[-1]) - .50, float(longueur(F_)[-1]) - .02, .032, "nickel", 8, .035, .01)
    # cornieres vertes qui portent le caisson sur la cloison
    g = "primaire_vert"
    for x in (13.5, 20.6):
        p = p + boite((x - .5, x + .5), (-9.86, -9.72), (A_S - 70.9, A_S - 68.9), g, .03) + boite((x - .5, x + .5), (-11.0, -9.80), (A_S - 70.94, A_S - 70.82), g, .03) + aux(_ecrou_f(.17), [(0, -.30), (0, .22)], 0).T(repere(V(x, -10.45, 70.82), (0, 0, 1), (1, 0, 0)))
    for y in (-7.4, -1.6):
        p = p + boite((22.72, 22.84), (y - .5, y + .5), (A_S - 70.9, A_S - 69.7), g, .03) + boite((22.76, 23.8), (y - .5, y + .5), (A_S - 70.94, A_S - 70.82), g, .03) + aux(_ecrou_f(.17), [(0, 0)], 0).T(repere(V(23.4, y, 70.82), (0, 0, 1)))
    return _enveloppe_caisson(), p
# <<< fin
if __name__ == "__main__":
    a, b = caisson(); print("enveloppe", compte(a), "ferrures", compte(b)); ad = {}
    for q, nom in ((a, "enveloppe"), (b, "ferrures")):
        k = {tuple(np.round(v, 4)) for v in np.asarray(q.v)}; ar = {}
        for f in q.f:
            t = [tuple(np.round(np.asarray(q.v)[i], 4)) for i in f]
            for u, v in zip(t, t[1:] + t[:1]):
                if u != v: ar[(u, v)] = ar.get((u, v), 0) + 1
        print(nom, "aretes ouvertes", sum(1 for (u, v) in ar if (v, u) not in ar))
