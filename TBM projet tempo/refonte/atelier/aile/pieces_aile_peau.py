# -*- coding: utf-8 -*-
"""Ailes du TBM 960, module « peau » : peaux d'extrados et d'intrados, boudins de degivrage et leurs vis, plaques de visite, cloison de decrochage, marche, talon d'emplanture,
logement du volet, longeron arriere, nervures, doublures la ou l'interieur se voit. Tout est decrit pour l'aile GAUCHE (x > 0), au repos ; groupe AILE (fixe).

LOGEMENT DU VOLET [M] ailes demontees de N101NX vues de dessous (images 2066681, 2066624 a 2066635), N940ZA et N960SA volets sortis : le panneau blanc est colle sous l'extrados, de la levre au longeron arriere ; il porte un long raidisseur
« en chapeau » (flanc arriere en pente, crete, flanc avant raide) interrompu en pyramide a chaque ferrure. Son bord bas est OUVERT : entre le bord de la peau d'intrados et le panneau on voit l'interieur, les bielles et le longeron.
La crete suit G.logement_volet : le volet y tourne sans toucher. VIS DU BOUDIN [M] F-HEGM, N101NX, F-HAHF, N961PG : les coupelles sont DANS la bande noire, tangentes a son bord (axe .30 in DEVANT le bord)."""
import math
import numpy as np
import cotes_aile as G, tolerie as T, rubans as RB
from cotes_aile import PEAU, uv, ligne, bord_ligne, bord_plan, mm, y_haut, y_bas
from geo import Piece, somme, cercle, six_pans
from formes import repere

X0 = 29.62                                             # bord de la peau contre le karman (x 29,60)
JEU_S = .03                                            # retrait devant la limite aile / bout d'aile
SOUS_BOUDIN = .25                                      # la peau glisse sous le boudin
AXE_VIS = .30                                          # axe des vis du boudin : devant le bord noir / blanc [M]
EPL = float(G.EP_LEVRE); U = G.U_VOLET; DB = EPL - .002      # DB : doublures des levres, juste au-dessus du chant de 3 mm
LS = np.asarray(G.LIMITE_SAUMON); _k = int(np.argmin(np.abs(LS[:, 1]))); LIM_H, LIM_B = LS[:_k + 1] + [JEU_S, 0], LS[_k:] + [JEU_S, 0]      # limite avec le bout d'aile, decalee de .03 vers le fuselage (u = -x) : moitie extrados (du bord de fuite au bord d'attaque), moitie intrados
PEINT, BLANC, NID, JAUNE = "fuselage_ext", "aile_int_blanc", "nid_blanc", "primaire_jaune"; GRIS_SP, FOND_SP = "soute_gris", "soute_gris"      # logement du spoiler : appret gris, le meme que COMMANDE_FOND (module gauchissement) qui le double [P] N2PD spoiler leve, N101NX


# ================================================================== outils
def unite(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def lin(a, b, n): return np.linspace(a, b, n)
def ouverte(p): p.sens = True; return p
def rond(x, a, face, r, n=40): return uv(np.full(n, x), np.full(n, a), face) + r * np.array(cercle(0, 0, 1, n))


def retourne(p):
    q = Piece(); q.v, q.f, q.uv, q.m = p.v, [tuple(f[::-1]) for f in p.f], [u[::-1] for u in p.uv], list(p.m); q.sens = True; return q


def nappe(P, fin, dec=0.0, fins=None, vers=None):
    """grille (n, m, 3) -> Piece ouverte ; face vers dP/dj x dP/di, ou du cote du vecteur vers. UV en pouces (i -> v, j -> u). fins : finition par colonne j."""
    P = np.asarray(P, float); n, m = P.shape[:2]; Li = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]; Lj = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); F, UV, M = [], [], []
    for i in range(n - 1):
        for j in range(m - 1): F.append((i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j)); UV.append([(dec + Lj[i, j], Li[i]), (dec + Lj[i, j + 1], Li[i]), (dec + Lj[i + 1, j + 1], Li[i + 1]), (dec + Lj[i + 1, j], Li[i + 1])]); M.append(fins[j] if fins else fin)
    p = ouverte(Piece().ajoute(P.reshape(-1, 3), F, UV, M))
    if vers is not None:
        i, j = (n - 1) // 2, (m - 1) // 2; c = np.cross(P[i, j + 1] - P[i, j], P[i + 1, j] - P[i, j])
        if c @ np.asarray(vers, float) < 0: p = retourne(p)
    return p
def exacte(nom, p, N, seuil=6.0, doux=None):
    """Piece -> objet dont chaque sommet porte la normale N (n, 3) de la surface lisse ; une face qui s'en ecarte de plus de seuil degres (chant, biseau) garde la sienne. C'est ce qui donne des reflets continus, quelle que soit la maille. doux = (axe, degres) : une face basculee surtout le long de cet axe garde la normale lisse jusqu'a ces degres (petit biseau du bout d'un boudin : a plat, chaque facette renvoyait son propre morceau de ciel)"""
    V = np.asarray(p.v, float); NC = []; lim = math.cos(math.radians(seuil))
    def adoucie(m, c):
        if doux is None: return False
        c = c / max(np.linalg.norm(c), 1e-12); e = m - c; return m @ c > math.cos(math.radians(doux[1])) and abs(e @ np.asarray(doux[0], float)) > .7 * np.linalg.norm(e)
    for f in p.f:
        f = list(f); q = V[f]; m = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(f) - 1)); m = m / max(np.linalg.norm(m), 1e-12); n = N[f]; c = n.sum(0); NC += list(n if np.isfinite(n).all() and (m @ c > lim * np.linalg.norm(c) or adoucie(m, c)) else np.repeat(m[None], len(f), 0))
    o = T._objet(nom, V, p.f, np.array(NC), np.array([c for u in p.uv for c in u], float), p.m); o["ouvert"] = 1; return o


def nappe_peau(nom, C, h, fin, vers, dec=0.0):
    """grille posee sur la peau, a la hauteur h : C (n, m, 2) dans la carte, normales de la surface"""
    P = np.asarray(C, float).reshape(-1, 2); return exacte(nom, nappe(PEAU.point(P, h).reshape(*np.shape(C)[:2], 3), fin, dec, vers=vers), PEAU.normale(P), 8.0)


def faces_carte(o, j):
    """triangles de la face visible d'une peau, dans la carte et dans H (RB.faces_carte) ; j : abscisse ou coupe_uv a decale l'ilot"""
    def tri(U): U[U[..., 0].mean(1) < -j - 200, :, 0] += 400.0; return U, np.abs(U).max((1, 2)) < 1000
    return RB.faces_carte(o, tri)









def plein(C, D, fin, fin_dos=None, fin_chant=None, dec=0.0, fins=None):
    """solide entre deux grilles de meme taille (n, m, 3) : C face visible (normale dP/dj x dP/di), D dos ; chants tout autour"""
    n, m = C.shape[:2]; a = nappe(C, fin, dec, fins); b = retourne(nappe(D, fin_dos or fin, dec + 700)); o = n * m; p = Piece(); p.v = np.vstack([a.v, b.v]); p.f = a.f + [tuple(i + o for i in f) for f in b.f]; p.uv = a.uv + b.uv; p.m = a.m + b.m
    tour = [(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, 0, -1)]; idx = [i * m + j for i, j in tour]; L = 0.0; F, UV = [], []
    for k in range(len(idx)):
        i, j = idx[k], idx[(k + 1) % len(idx)]; l = float(np.linalg.norm(p.v[i] - p.v[j])); h = float(np.linalg.norm(p.v[i] - p.v[i + o])); q = dec + 3000 + math.floor(L / 90) * 500.0 + L; F.append((i, i + o, j + o, j)); UV.append([(q, 0), (q, h), (q + l, h), (q + l, 0)]); L += l
    p.f += F; p.uv += UV; p.m += [fin_chant or fin] * len(F); return p


def coque(C, D, g, fin, dec=0.0):
    """tole collee : face C dont seules les cases g (n-1, m-1) existent, et chants jusqu'a D sur chaque bord libre ; pas de dos (il touche la peau, jamais visible)"""
    n, m = C.shape[:2]; V = np.concatenate([C.reshape(-1, 3), D.reshape(-1, 3)]); o = n * m; a = nappe(C, fin, dec); F, UV = [], []; k = lambda i, j: i * m + j
    for i in range(n - 1):
        for j in range(m - 1):
            if not g[i, j]: continue
            q = i * (m - 1) + j; F.append(a.f[q]); UV.append(a.uv[q])
            for (di, dj), (p, r) in (((-1, 0), (k(i, j), k(i, j + 1))), ((0, 1), (k(i, j + 1), k(i + 1, j + 1))), ((1, 0), (k(i + 1, j + 1), k(i + 1, j))), ((0, -1), (k(i + 1, j), k(i, j)))):
                x, y = i + di, j + dj
                if 0 <= x < n - 1 and 0 <= y < m - 1 and g[x, y]: continue
                l = float(np.linalg.norm(V[p] - V[r])); h = float(np.linalg.norm(V[p] - V[p + o])); s = 9000 + 40 * i + 20 * (dj != 0); F.append((p, p + o, r + o, r)); UV.append([(s, 9 * j), (s, 9 * j + h), (s + l, 9 * j + h), (s + l, 9 * j)])
    u = np.unique(np.concatenate([np.array(f) for f in F])); re = -np.ones(2 * o, int); re[u] = np.arange(len(u)); p = ouverte(Piece().ajoute(V[u], [tuple(int(re[i]) for i in f) for f in F], UV, fin)); p.places = u; return p


def boucle(P, fin, fins=None):
    """tube de section fermee (n sections, m points, 3) -> solide avec ses deux bouts, oriente vers l'exterieur ; fins : une finition par cote de la section"""
    n, m = P.shape[:2]; Q = np.concatenate([P, P[:, :1]], 1); L = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2), 1)], 1); Z = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P.mean(1), axis=0), axis=1))]; F, UV = [], []
    for i in range(n - 1):
        d = math.floor(Z[i] / 90) * 60.0
        for j in range(m): k = (j + 1) % m; F.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j)); UV.append([(d + L[i, j], Z[i]), (d + L[i, j + 1], Z[i]), (d + L[i + 1, j + 1], Z[i + 1]), (d + L[i + 1, j], Z[i + 1])])
    c = P[0].mean(0); e = unite(P[0, 1] - P[0, 0]); f = unite(np.cross(P[1].mean(0) - c, e)); pl = lambda S, u0: [tuple(z) for z in np.stack([(S - S[0]) @ e + u0, (S - S[0]) @ f], 1)]; F += [tuple(range(m))[::-1], tuple(range((n - 1) * m, n * m))]; UV += [pl(P[0], 500)[::-1], pl(P[-1], 510)]; vol = 0.0; V = P.reshape(-1, 3)
    for t in F:
        for i in range(1, len(t) - 1): vol += float((V[t[0]] - c) @ np.cross(V[t[i]] - c, V[t[i + 1]] - c))
    p = ouverte(Piece().ajoute(V, F, UV, list(fins) * (n - 1) + [fin, fin] if fins else fin)); return p if vol > 0 else retourne(p)


def sans_rainure(o, large=.05):
    """bord d'attaque de l'emplanture : supprime le petit arrondi du bord v = 0, pour que les deux peaux se rejoignent d'un seul tenant (peinture continue sur le joint)"""
    me = o.data; IN = .0254; V = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); X = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / IN; x = np.array([X0 + .02, X_LANG - .02]); L = PEAU.point(np.stack([-lin(X0, X_LANG, 60), np.zeros(60)], 1)); D = np.linalg.norm(X[:, None] - L[None], axis=2); d = D.min(1); k = np.nonzero((d < large) & (X[:, 0] > X0 - .005) & (X[:, 0] < X_LANG + .005))[0]
    if not len(k): return o
    u = -X[k, 0]; N0 = PEAU.normale(np.stack([u, np.zeros(len(k))], 1)); P0 = PEAU.point(np.stack([u, np.zeros(len(k))], 1)); h = ((X[k] - P0) * N0).sum(1); g = (h > -.03) & (h < -.01); k, P0 = k[g], P0[g]; X[k] = P0; V[k] = np.stack([X[k, 0], -X[k, 2], X[k, 1]], 1) * IN; nl = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", nl); nl = nl.reshape(-1, 3); me.vertices.foreach_set("co", V.ravel()); me.update(); lv = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); haut = {int(i): n for i, n in zip(k, N0[g])}
    for f in me.polygons:
        li = range(f.loop_start, f.loop_start + f.loop_total); c = [int(lv[i]) for i in li]
        if any(i in haut for i in c) and abs(np.array([X[i] for i in c]).std(0)).max() > 0 and max(np.min(np.linalg.norm(X[i] - L, axis=1)) for i in c) < 4.0:
            n = np.cross(X[c[1]] - X[c[0]], X[c[-1]] - X[c[0]]); m = np.mean([haut[i] for i in c if i in haut], axis=0)
            if n @ m > .5 * np.linalg.norm(n):
                for i in li:
                    if int(lv[i]) in haut: w = haut[int(lv[i])]; nl[i] = (w[0], -w[2], w[1])
    me.normals_split_custom_set(nl.tolist()); me.update(); return o


def chant_noir(o, f, fin="fond_vis"):
    """chant de la peau en face de l'aileron (bord a = f(x), tourne vers l'arriere) : gris tres fonce comme le fond du joint, qui se lit ainsi comme un seul trait [M] DGA 1372, XO"""
    me = o.data; me.materials.append(T.matiere(fin)); k = len(me.materials) - 1; n = 0
    for p in me.polygons:
        q = [me.vertices[i].co / .0254 for i in p.vertices]
        if p.normal[1] > .9 and p.center[0] > 199 * .0254 and max(abs(-c.y - float(f(c.x))) for c in q) < .12: p.material_index = k; n += 1
    if not n: raise SystemExit("chant_noir : aucun chant trouve")
    return o
def chant_fixe(o, face, fin="fond_vis"):
    """chant de la peau le long du plan FIXE_E, en face du bout interieur de l'aileron : le meme gris tres fonce [M] DGA 1372"""
    me = o.data; me.materials.append(T.matiere(fin)); k = len(me.materials) - 1; n = 0
    for p in me.polygons:
        c = p.center / .0254
        if abs(p.normal[0]) < .8 or not (197 < c.x < 204 and c.y > 164): continue
        q = np.array([me.vertices[i].co for i in p.vertices]) / .0254
        if np.abs(q[:, 0] - x_dans(FIXE_E, -q[:, 1], face)).max() < .06: p.material_index = k; n += 1
    print("   chant_fixe", o.name, n, "faces"); return o


def coupe_uv(o, x, dec=400.0):
    """separe l'ilot d'UV d'une tole posee sur PEAU a l'abscisse x (une arete du maillage y passe) : pas d'ilot de plus de 125 in"""
    me = o.data; l = me.uv_layers["UVMap"].data; w = np.zeros(len(l) * 2, np.float32); l.foreach_get("uv", w); w = w.reshape(-1, 2)
    for f in me.polygons:
        i = np.arange(f.loop_start, f.loop_start + f.loop_total); c = w[i]
        if c[:, 0].min() > -260 and c[:, 0].max() < 0 and c[:, 0].mean() < -x: w[i, 0] -= dec
    l.foreach_set("uv", w.ravel()); me.update(); return o


# ------------------------------------------------------------------ plans perpendiculaires a l'axe du volet (rail, t en mm)
def x_dans(plan, a, face="b", d=0.0):
    """abscisse x ou un plan (rail, t mm) coupe la peau (ou la surface a la hauteur d hors d'elle) en a"""
    a = np.asarray(a, float); x = np.full(a.shape, plan[0].x + plan[1] / 25.4 - 1.5); s = d if face == "h" else -d; f = y_haut if face == "h" else y_bas
    for _ in range(12): x = G.x_plan(plan, np.asarray(f(np.atleast_1d(x), np.atleast_1d(a))).reshape(a.shape) + s, a)
    return x


def plan_a(plan, f, face="b"):
    a = float(f(plan[0].x))
    for _ in range(6): a = float(f(x_dans(plan, a, face)))
    return a


def plan_x(plan, f=None, face="b"): return float(x_dans(plan, plan_a(plan, f or G.LEVRE_B, face), face))
def bord_plan_t(plan, a0, a1, face="b", pas=1.0): a = lin(a0, a1, max(2, int(abs(a1 - a0) / pas) + 1)); return uv(x_dans(plan, a, face), a, face)
def section_plan(plan, a, face, d): a = np.asarray(a, float); x = x_dans(plan, a, face, d); return np.stack([x, (y_haut(x, a) + d) if face == "h" else (y_bas(x, a) - d), a], -1)
def t_de(P): return (np.asarray(P, float) - G.AXE_I) @ U
FIXE_I, FIXE_E = G.PLANS["fixe_i"], G.PLANS["fixe_e"]; LOG_I, LOG_E = (G.RAIL_I, G.LOGEMENT_T["i"]), (G.RAIL_E, G.LOGEMENT_T["e"]); COUPE_I, COUPE_E = (G.RAIL_I, float(G.DECOUPE_RAIL_I["t"][1])), (G.RAIL_E, float(G.DECOUPE_RAIL_E["t"][0]))
T_I, T_E = (float(t_de(p[0].pt(0, 0, p[1]))) for p in (LOG_I, LOG_E)); A_CI, A_CE = float(G.RAIL_I.pt(G.DECOUPE_RAIL_I["s"] - 6, 400)[2]), float(G.RAIL_E.pt(G.DECOUPE_RAIL_E["s"] - 6, 230)[2])      # bord avant des deux decoupes de la peau d'intrados


def bord_carenage(k, a0, a1, t_lim, n=7, marge=4.0):
    """bord interieur (cote fuselage) de la decoupe d'un rail : 4 mm SOUS la base du carenage fixe, dont le plan s'affine vers l'avant, sans depasser la cote commune t_lim (mm) ; aucune fente visible a cote du carenage [M] XO125 au RIAT 2019, aile droite vue du fuselage"""
    R = G.RAILS[k]; D = G.CARENAGES[k]; s0, t0 = D["fixe"][0][0], D["t"][0]; bout = dict(I=20.0, C=3.0, E=8.0)[k]; O = np.asarray(R.pt(0, 0, 0), float); a = lin(a0, a1, n); t = np.full(n, float(t_lim)); x = np.full(n, O[0])
    for _ in range(12):
        y = y_bas(x, a); x = O[0] + (t / 25.4 - (y - O[1]) * U[1] - (a - O[2]) * U[2]) / U[0]; q = (np.stack([x, y, a], 1) - O) @ G.R_VOLET * 25.4; t = np.maximum(t_lim, bout + (t0 - bout) * np.clip((q - s0) / (-10.0 - s0), 0, 1) ** .34 + marge)
    return uv(x, a, "b")


# ================================================================== 1-2. PEAUX
def av_h(x): return G.BOUDIN_H(x) + SOUS_BOUDIN
def av_b(x): return G.BOUDIN_B(x) + SOUS_BOUDIN
BANDE = .72; X_LANG = 30.95      # BANDE : largeur de la bandelette des vis ; X_LANG : a l'emplanture, avant le bout du boudin, la peau fait le tour du bord d'attaque jusque la (cache sous le boudin)
def v_de(f, x, face): return float(uv(float(x), float(f(x)), face)[0, 1])


_NEZ = {}
def nez(x, face):
    """rangs autour du bord d'attaque, du bord de la bandelette des vis au nez (sans lui), communs a la peau et au boudin : a angle tourne egal, 5 degres au plus entre deux rangs, et jamais loin l'un de l'autre la ou c'est plat"""
    k = (round(float(x), 4), face)
    if k not in _NEZ:
        v = lin(0, v_de(G.BOUDIN_H, x, "h") + BANDE if face == "h" else v_de(G.BOUDIN_B, x, "b") - BANDE, 301); N = PEAU.normale(np.stack([np.full(301, -float(x)), v], 1)); c = np.r_[0, np.cumsum(np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(1), -1, 1))))] + 2.0 * np.abs(v); n = 21 if face == "h" else 10; _NEZ[k] = np.interp(lin(c[-1], 0, n + 1)[:-1], c, v)
    return _NEZ[k]

def autour(x, f, face, sens=1): return np.array([[-x, v] for v in np.r_[0, nez(x, face)[::-1], v_de(f, x, face)]])[::sens]


def bord_bout(f, face, xq, x1):
    """bord d'aileron depuis le bout d'aile (xq) : pas fin la ou la longueur des sections varie vite, sinon une corde dans la carte s'ecarte de .7 in du trait"""
    return np.concatenate([bord_ligne(f, face, xq, 235.6, .6), bord_ligne(f, face, 235.6, 234.4, .15)[1:], bord_ligne(f, face, 234.4, 230.0, .6)[1:], bord_ligne(f, face, 230.0, x1, 4.0)[1:]])


def contour_extrados():
    """bord d'attaque a l'emplanture -> bord avant sous le boudin -> limite du bout d'aile -> joint de l'aileron -> decrochement au plan fixe_e -> levre du volet -> emplanture"""
    av = np.concatenate([autour(X_LANG, av_h, "h"), bord_ligne(av_h, "h", X_LANG, G.X_BOUDIN_FIN - JEU_S, 4.0)[1:]]); L = LIM_H; X = PEAU.point(L); d = X[:, 2] - G.AILERON_H(X[:, 0]); i = int(np.nonzero(d > 0)[0][0]); t = d[i - 1] / (d[i - 1] - d[i]); q = L[i - 1] + t * (L[i] - L[i - 1])
    k = int(np.nonzero(L[:, 0] >= -G.X_BOUDIN_FIN + JEU_S - 1e-6)[0][0]); bout = np.concatenate([[q], L[i:k + 1], L[k + 1:][L[k + 1:, 1] < v_de(av_h, G.X_BOUDIN_FIN - JEU_S, "h") - .25]])[::-1]; xq = float(PEAU.point(q[None])[0, 0]); a1, a2 = plan_a(FIXE_E, G.AILERON_H, "h"), plan_a(FIXE_E, G.LEVRE, "h"); x1, x2 = float(x_dans(FIXE_E, a1, "h")), float(x_dans(FIXE_E, a2, "h"))
    kar = np.concatenate([uv(np.full(16, X0), lin(float(G.LEVRE(X0)), float(av_h(X0)), 16), "h"), autour(X0, av_h, "h", -1)[1:]]); return np.concatenate([av, bout, bord_bout(G.AILERON_H, "h", xq, x1)[1:], bord_plan("fixe_e", "h", a1, a2, 2.0)[1:], bord_ligne(G.LEVRE, "h", x2, X0, 5.0)[1:], kar[1:]])


def contour_intrados():
    """bord d'attaque a l'emplanture -> bord avant sous le boudin -> limite du bout d'aile -> bord de la fente d'aileron -> decoupe du rail externe -> bord devant le volet -> decoupe du rail interne -> emplanture"""
    av = np.concatenate([autour(X_LANG, av_b, "b"), bord_ligne(av_b, "b", X_LANG, G.X_BOUDIN_FIN - JEU_S, 4.0)[1:]]); L = LIM_B; X = PEAU.point(L); d = X[:, 2] - G.AILERON_B0(X[:, 0]); i = int(np.nonzero(d > 0)[0][-1]); t = d[i] / (d[i] - d[i + 1]); q = L[i] + t * (L[i + 1] - L[i])
    k = int(np.nonzero(L[:, 0] >= -G.X_BOUDIN_FIN + JEU_S - 1e-6)[0][-1]) + 1; bout = np.concatenate([L[:k - 1][L[:k - 1, 1] > v_de(av_b, G.X_BOUDIN_FIN - JEU_S, "b") + .25], L[k - 1:i + 1], [q]]); xq = float(PEAU.point(q[None])[0, 0]); a0 = plan_a(FIXE_E, G.AILERON_B0)
    R = [bord_bout(G.AILERON_B0, "b", xq, float(x_dans(FIXE_E, a0)))[1:], uv(float(x_dans(FIXE_E, A_CE)), A_CE, "b"), bord_plan_t(COUPE_E, A_CE, plan_a(COUPE_E, G.LEVRE_B), pas=2.0), bord_ligne(G.LEVRE_B, "b", plan_x(COUPE_E), plan_x(COUPE_I), 5.0)[1:], bord_plan_t(COUPE_I, plan_a(COUPE_I, G.LEVRE_B), A_CI, pas=2.0)[1:]]
    R += [bord_carenage("I", A_CI, plan_a(FIXE_I, G.LEVRE_B), FIXE_I[1]), uv(X0, float(G.LEVRE_B(X0)), "b")]
    kar = np.concatenate([uv(np.full(14, X0), lin(float(R[-1] is None or PEAU.point(R[-1])[-1, 2]), float(av_b(X0)), 14), "b"), autour(X0, av_b, "b", -1)[1:]]); return np.concatenate([av, bout] + R + [kar[1:]])


R_LEVRE = .13                                          # rayon de la levre avant roulee du logement du spoiler : le trou de la peau recule d'autant vers l'avant
def trou_spoiler(): O = G.ouverture_spoiler(); return [(x, a + R_LEVRE) if i < 6 else (x, a) for i, (x, a) in enumerate(O)]


# ------------------------------------------------------------------ maille des peaux : rangs a fraction de corde constante, colonnes a x constant
COLS_H = (31.7, 34.0, 36.7, 39.9, 43.6, 48.0, 53.0, 58.5, 64.5, 71.0, 78.0, 85.5, 93.5, 102.0, G.X_JOINT_PEAU, 119.5, 129.0, 138.0, 146.0, 154.5, 163.0, 171.5, 180.0, 188.5, 198.2, 206.2, 214.0, 222.0, 229.2, 231.7, 233.4, 235.0, 236.4)
COLS_B = (31.7, 34.0, 36.7, 39.9, 43.4, 47.0, 51.0, 55.0, 59.0, 63.0, 67.0, 71.0, 75.5, 80.7, 86.0, 91.5, 97.0, 103.0, 109.0, 118.5, 128.0, 137.0, 146.0, 154.5, 163.0, 171.5, 180.0, 188.5, 198.2, 206.2, 214.0, 222.0, 229.2, 231.7, 233.4, 235.0, 236.4)
def _rangs(face, loin, x=90.0):
    """fractions de la corde visible (0 : bord cache sous le boudin, 1 : levre) : un rang tous les 32 mm au plus et 3,2 degres dans le quart avant, tous les 64 mm derriere, ou la peau est presque plate ; aucun rang ne longe de pres une decoupe (loin)"""
    f0, f1 = (av_h, G.LEVRE) if face == "h" else (av_b, G.LEVRE_B); P = uv(np.full(1500, x), lin(float(f0(x)), float(f1(x)), 1500), face); N = PEAU.normale(P); s, t = (np.r_[0, np.cumsum(q)] for q in (np.linalg.norm(np.diff(P, axis=0), axis=1), np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(1), -1, 1))))); R, k = [], 0
    while True:
        l = 1.25 if s[k] < .24 * s[-1] else 2.5; j = min(int(np.searchsorted(s, s[k] + l)), int(np.searchsorted(t, t[k] + 3.2)), 1499)
        if s[-1] - s[j] < .6 * l: return np.array([r for r in R if min([9.0] + [abs(r - q) for q in loin]) > .022])
        R.append(j / 1499.0); k = j


RANGS_H, RANGS_B = _rangs("h", (.741, .815, .824)), _rangs("b", (.8745,))      # decoupes : aerofrein (devant, derriere), aileron
def a_rang(r, x, face): f0, f1 = (av_h, G.LEVRE) if face == "h" else (av_b, G.LEVRE_B); return f0(x) + r * (f1(x) - f0(x))


def allege(C, tol=.004, carte=PEAU):
    """contour ferme dont on retire les points inutiles : la ligne brisee reste a moins de tol (dans l'espace) du contour d'origine"""
    C = T.propre(np.asarray(C, float)); X = carte.point(C); n = len(C); j = int(np.linalg.norm(X - X[0], axis=1).argmax()); g = {0, j}; pile = [(0, j), (j, n)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        i = np.arange(a + 1, b); A, B = X[a], X[b % n]; d = B - A; t = np.clip(((X[i] - A) @ d) / max(d @ d, 1e-12), 0, 1); e = np.linalg.norm(X[i] - A - t[:, None] * d, axis=1); k = int(e.argmax())
        if e[k] > tol: g.add(int(i[k])); pile += [(a, int(i[k])), (int(i[k]), b)]
    return C[sorted(g)]


def _croise(Q, B):
    """abscisses le long de la ligne Q ou elle coupe le contour ferme B"""
    s = T.longueur(Q, False); A, D = Q[:-1], np.diff(Q, axis=0); E, G_ = B, np.roll(B, -1, 0) - B; d = D[:, None, 0] * G_[None, :, 1] - D[:, None, 1] * G_[None, :, 0]; d = np.where(np.abs(d) < 1e-14, 1e-14, d); w = E[None] - A[:, None]; t = (w[..., 0] * G_[None, :, 1] - w[..., 1] * G_[None, :, 0]) / d; r = (w[..., 0] * D[:, None, 1] - w[..., 1] * D[:, None, 0]) / d; i, j = np.nonzero((t >= 0) & (t < 1) & (r >= 0) & (r < 1)); return s[i] + t[i, j] * (s[i + 1] - s[i])


def _troncons(Q, C, trous, marge=.42):
    """morceaux de la ligne Q dans la tole : [(points, bout pose sur un bord ?, idem a la fin)]. Une ligne qui coupe franchement un bord va jusqu'a lui ; une ligne qui le longe s'arrete avant"""
    B = [C] + list(trous); s = T.longueur(Q, False); L = s[-1]; pt_ = lambda z: np.stack([np.interp(z, s, Q[:, i]) for i in (0, 1)], 1); X = np.unique(np.round(np.concatenate([[0, L]] + [_croise(Q, b) for b in B]), 6)); R = []
    for a, b in zip(X[:-1], X[1:]):
        if b - a < .3: continue
        m = pt_(np.array([.5 * (a + b)]))
        if not T.dedans(m, C)[0] or any(T.dedans(m, t)[0] for t in trous): continue
        z = lin(a, b, max(12, int((b - a) / .08)) + 1); d = np.min([T.distance(pt_(z), t) for t in B], 0); e = np.minimum(z - a if a > 0 else 99.0, b - z if b < L else 99.0); ok = d >= np.minimum(marge, .42 * e) - 1e-6
        for q in np.split(np.arange(len(z)), np.nonzero(np.diff(ok.astype(int)))[0] + 1):
            if not ok[q[0]] or z[q[-1]] - z[q[0]] < .9: continue
            z0, z1 = z[q[0]], z[q[-1]]; R.append((pt_(np.r_[z0, s[(s > z0 + .28) & (s < z1 - .28)], z1]), z0 == a and a > 0, z1 == b and b < L))
    return R


def _pose_bouts(B, q, ferme, dedans, tol=.45, fleche=.008):
    """insere dans le contour B les bouts de lignes q. Un bout arrive pres d'un coin ou d'un autre bout le rejoint ; un point presque aligne tout pres d'un bout s'efface. Rend le contour et la place finale de chaque bout ; ferme : bouts qu'on ne deplace pas ; dedans : cote de la matiere (+1 : a l'interieur de B). Les bouts poses sur un cote droit y dessinent un creux de quelques microns : trois points alignes feraient un triangle nul"""
    B = np.asarray(B, float); n = len(B); s = T.longueur(B); L = s[-1]; D = np.roll(B, -1, 0) - B; nl = np.stack([-D[:, 1], D[:, 0]], 1) / np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9) * dedans * np.sign(T.aire(B)); e = np.roll(D, 1, 0); an = np.abs(np.arctan2(e[:, 0] * D[:, 1] - e[:, 1] * D[:, 0], (e * D).sum(1))); mort = np.zeros(n, bool); P = []; out = np.array(q, float).reshape(-1, 2); ec = lambda a, b: np.minimum(np.abs(a - b), L - np.abs(a - b))
    for i in sorted(range(len(out)), key=lambda i: not ferme[i]):
        w = out[i] - B; t = np.clip((w * D).sum(1) / np.maximum((D * D).sum(1), 1e-12), 0, 1); X = B + t[:, None] * D + np.minimum(.004, 2e-4 * np.linalg.norm(D, axis=1))[:, None] * (4 * t * (1 - t))[:, None] * nl; k = int(np.linalg.norm(X - out[i], axis=1).argmin()); si = s[k] + t[k] * (s[k + 1] - s[k])
        if P and not ferme[i]:
            d = np.array([ec(si, p[0]) for p in P]); j = int(d.argmin())
            if d[j] < tol: out[i] = P[j][1]; continue
        d = ec(s[:-1], si); pres = np.nonzero((d < tol) & ~mort)[0]; dur = [j for j in pres if an[j] * d[j] > fleche]
        if dur and not ferme[i]: j = min(dur, key=lambda j: d[j]); out[i] = B[j]; P.append((s[j], B[j])); continue
        mort[[j for j in pres if j not in dur]] = True; out[i] = X[k]; P.append((si, X[k]))
    N = [(s[j], B[j]) for j in range(n) if not mort[j]] + [p for p in P if min([9.0] + [ec(p[0], s[j]) for j in range(n) if not mort[j]]) > 1e-6]; N.sort(key=lambda p: p[0]); return np.array([p[1] for p in N]), out


def grille(C, trous, rangs, cols, face, cadres=(), coupe=None):
    """reseau du maillage d'une peau : rangs d'un bout a l'autre, colonnes du boudin a la levre ; leurs croisements sont des noeuds communs, leurs bouts sont des points du bord. cadres : {numero du trou: ligne fermee autour} ou les lignes s'arretent ; coupe : abscisse de la colonne ou l'image est coupee, droite d'un bord a l'autre. Rend contour, trous, aretes. Au-dela du boudin (x > 231) le bord avant de la tole recule"""
    f = lambda x, a: uv(float(x), float(a), face)[0]; av = lambda x: 99.0 if x < 231 else -139.7 - .53 * (x - 230.7); Z = {(i, j): f(x, a_rang(r, x, face)) for i, r in enumerate(rangs) for j, x in enumerate(cols) if a_rang(r, x, face) < av(x)}; C = allege(C); trous = [allege(t, .012) if k not in dict(cadres) else np.asarray(t, float) for k, t in enumerate(trous)]; cad = dict(cadres); bords = [C] + [np.asarray(cad.get(k, t), float) for k, t in enumerate(trous)]; L = []
    for i in range(len(rangs)):
        Q = np.array([Z[i, j] for j in range(len(cols)) if (i, j) in Z]); d0, d1 = Q[0] - Q[1], Q[-1] - Q[-2]; L += [(q, a, b, False) for q, a, b in _troncons(np.vstack([Q[0] + d0 / np.linalg.norm(d0) * 3.0, Q, Q[-1] + d1 / np.linalg.norm(d1) * 6.0]), bords[0], bords[1:])]
    for j, x in enumerate(cols):
        Q = np.array([f(x, min(a_rang(-.02, x, face), av(x) + .8))] + [Z[i, j] for i in range(len(rangs)) if (i, j) in Z] + [f(x, a_rang(1.02, x, face))]); L += [(q, a, b, x == coupe) for q, a, b in _troncons(Q, bords[0], bords[1:])]
    qui = [[] for b in bords]
    for n, (q, a, b, d) in enumerate(L):
        for k, pose in ((0, a), (-1, b)):
            if pose: qui[int(np.argmin([T.distance(q[k][None], t)[0] for t in bords]))].append((n, k))
    for m, Q in enumerate(qui):
        if not Q: continue
        bords[m], X = _pose_bouts(bords[m], [L[n][0][k] for n, k in Q], [L[n][3] for n, k in Q], 1 if m == 0 else -1)
        for (n, k), x in zip(Q, X): L[n][0][k] = x
    ar = [l[0] for l in L]; tr = []
    for k, t in enumerate(trous):
        if k in cad: tr.append(t); ar.append(np.vstack([bords[k + 1], bords[k + 1][:1]]))
        else: tr.append(bords[k + 1])
    return bords[0], tr, ar





def peaux():
    m = dict(d0=-EPL, maille=(2000.0, 2000.0), bord=(1e4, 1e4), dos=False); B = G.BOUCHON
    C, tr, ar = grille(contour_extrados(), [ligne(trou_spoiler() + trou_spoiler()[:1], "h", 4.0)[:-1], rond(B["x"], B["a"], "h", B["trou"], 48)], RANGS_H, COLS_H, "h", {1: rond(B["x"], B["a"], "h", B["trou"] + .62, 24)}, G.X_JOINT_PEAU); h = coupe_uv(T.tole("AILE_EXTRADOS", PEAU, C, tr, aretes=ar, **m), G.X_JOINT_PEAU)
    C, tr, ar = grille(contour_intrados(), [ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1]], RANGS_B, COLS_B, "b", {}, 109.0); b = coupe_uv(T.tole("AILE_INTRADOS", PEAU, C, tr, aretes=ar, **m), 109.0)
    sans_rainure(h); sans_rainure(b); chant_noir(h, G.AILERON_H); chant_noir(b, G.AILERON_B0); chant_fixe(h, "h"); chant_fixe(b, "b")
    return [dict(p=h, nom="AILE_EXTRADOS", libelle="Peau d'extrados, mastiquée et peinte, avec le logement du spoiler et le trou du bouchon de carburant", ref="[M] plan d'usine, photos 900 à 980", eclate=(0, 12, 0), atlas="W", niv=5, ouvert=1),
            dict(p=b, nom="AILE_INTRADOS", libelle="Peau d'intrados, avec l'ouverture du train et les découpes des rails de volet ; les plaques de visite, à fleur, sont en bandes", ref="[M] RIAT 2019, D-FBNV", eclate=(0, -12, 0), atlas="W", niv=5, ouvert=1)]









def bord_train():
    """bord plie de l'ouverture du train : anneau noir en retrait (le jour autour des portes fermees se lit comme un trait sombre et fin [M] N961PG, N850BN), un demi-millimetre vers l'interieur, replie aussi au-dessus de la peau (sans cela on en voyait le dos depuis le puits). Il suit point par point la decoupe, qui est deja le tour lisse des portes decale de JEU_PORTE : le trait autour des portes garde la meme largeur"""
    p = T.moulure(PEAU, allege(ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1], .006), [(.18, -.014), (-.025, -.014), (-.025, -.13), (-.005, -.13), (-.005, -.014)], "joint_noir", boucle=False, bord=(9., 9.)); return [dict(p=p, nom="AILE_BORD_TRAIN", libelle="Bord plié de l'ouverture du train", ref="[M] D-FBNV", eclate=(0, -10, 0), atlas="W", ouvert=1)]


def levre_spoiler():
    """bord avant du logement du spoiler, roule vers le bas, avec ses petits trous ovales. Il s'interrompt a l'encoche de la ferrure commandee, coupee franche [M] N101NX : sous son bord avant et son bord exterieur, une rigole noire fait le trait en L [M] DGA 1372, N694PB ; et devant les griffes de la charniere simple, fente de 27 mm [M] 910, 930"""
    O = G.ouverture_spoiler(); x0, x1, g, d = O[0][0], O[5][0], O[1][0], O[4][0]; r = R_LEVRE; pr = [(r * math.cos(t), r * math.sin(t) - r) for t in np.radians([90, 62, 35, 10])] + [(r, -.46), (r - .05, -.46), (r - .05, -r), (.03, -.06)]; q = []      # (vers l'arriere depuis le bord de la peau, hauteur)
    for a, b in ((x0 + .01, g - .01), (d + .01, G.X_SPOILER_APPUI - .46), (G.X_SPOILER_APPUI + .60, x1 - .01)): X = lin(a, b, max(2, int((b - a) / 7) + 2)); A = G.SPOILER_AV(X) + r; q.append(boucle(np.stack([PEAU.point(uv(X, A - e - .004, "h"), z - .003) for e, z in pr], 1), GRIS_SP, [PEINT] * 3 + [GRIS_SP] * 5))
    av = float(G.ENCOCHE_SPOILER["avant"]) + r; rigole = lambda L, vers: nappe(np.array([PEAU.point(uv([p[0] for p in l], [p[1] for p in l], "h"), np.array([-.012, -.14, -.14])) for l in L]), "fond_vis", 960, vers=vers)      # posee .004 in devant la tranche de la peau, qu'elle noircit : sur les photos le trait est noir sur toute sa largeur
    X = lin(g, d, 3); q.append(rigole([[(x, a), (x, a), (x, a - .26)] for x, a in zip(X, G.SPOILER_AV(X) + av - .004)], (0, 1, -1))); q.append(rigole([[(d - .004, a), (d - .004, a), (d - .17, a)] for a in float(G.SPOILER_AV(d)) + np.array([av - .004, .4, -.02])], (-1, 1, 0)))
    for k, x in enumerate((151.9, 167.0, 178.6, 190.8)): t = lin(0, 2 * np.pi, 13)[:-1]; o = uv(x, float(G.SPOILER_AV(x)) + .62 * r, "h"); C = np.stack([.17 * np.cos(t), .035 * np.sin(t)], 1); q.append(Piece().ajoute(PEAU.point(o + C, -.012), [tuple(range(12))], [[(900 + 2 * k + u, v) for u, v in C]], "fond_vis"))
    return [dict(p=ouverte(somme(q)), nom="AILE_LEVRE_SPOILER", libelle="Bord avant du logement du spoiler, roulé vers le bas", ref="[C] N101NX", eclate=(0, 9, 0), atlas="W", niv=1, ouvert=1)]


# ================================================================== 3. PLAQUES DE VISITE
def tete(r, n, h, fin, croix="fond_vis", l=.62, w=.17, bord=None):
    """petite tete cruciforme : biseau, dessus, croix a fleur ; base ouverte sur la tole"""
    t = lin(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); r1 = r - .02; V = [(x * r, y * r, 0) for x, y in c] + [(x * r1, y * r1, h) for x, y in c]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n))]; UV = [[(V[i][0], V[i][1]) for i in f] for f in F]; M = [bord or fin] * n + [fin]
    for k, (a, b) in enumerate(((l * r, w * r), (w * r, l * r))): o = len(V); z = h + .0012 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; F.append((o, o + 1, o + 2, o + 3)); UV.append([(3 + q[0], q[1]) for q in V[-4:]]); M.append(croix)
    return ouverte(Piece().ajoute(V, F, UV, M))





PLAQUE_RADAR = int(np.argmin([math.hypot(x - 177.2, a + 153.0) for x, a, d, nv in G.TRAPPES_RONDES]))      # la plaque sous la queue du radar : aucun anneau a cet endroit sur l'aile gauche de N850BN, ou les autres se voient ; elle n'existe que sur l'aile droite


def _corde(x0, a0, x1, a1, face):
    """ligne d'avant en arriere, un point a chaque rang du maillage : la bande suit la peau sans s'en ecarter"""
    R = RANGS_H if face == "h" else RANGS_B; x = lambda a: x0 + (x1 - x0) * (a - a0) / (a1 - a0); A = [a0] + [a for r in R for a in [float(a_rang(r, x0, face))] if a1 + .35 < a < a0 - .35] + [a1]; return uv(np.array([x(a) for a in A]), np.array(A), face)


def _envergure(x0, a0, x1, a1, face):
    """ligne d'un bout a l'autre de l'aile ; plus serree pres du fuselage, ou la peau se tord"""
    X = np.unique(np.r_[x0, [x for x in (COLS_H if face == "h" else COLS_B) if min(x0, x1) + 1 < x < max(x0, x1) - 1], x1]); return uv(X, a0 + (X - x0) * (a1 - a0) / (x1 - x0), face)


# joints et rivets releves sur l'aile demontee de N101NX (700C2, peinture usee, photos redressees a .1 - .6 in pres) ; la voilure du 960 est la meme, mastiquee et peinte : a peine marques [M]
JOINTS_H = [("c", 110.3, -134.22, 110.3, -168.48), ("e", 29.75, -171.9, 110.3, -168.6)]
JOINTS_B = [("c", 108.1, -131.85, 109.83, -166.4), ("c", 81.4, -165.0, 81.4, -172.75), ("e", 33.4, -167.9, 50.35, -166.55), ("e", 29.8, -145.8, 37.2, -145.4)]
RIVETS_H = [("e", 31.0, -169.55, 109.6, -166.3), ("e", 74.0, None, 109.9, None), ("c", 80.55, -135.2, 80.55, -139.2), ("c", 81.45, -135.2, 81.45, -139.2), ("c", 81.0, -155.0, 81.0, -166.2), ("c", 73.0, -135.2, 73.0, -141.0)]
RIVETS_B = [("e", 30.4, -142.8, 78.0, -142.8), ("e", 62.0, -145.1, 80.0, -145.1)]


def tole_peinte():
    """joints de tole, plaques de visite et rangs de rivets, en relief seul : leur couleur est celle de la peinture dessous"""
    f = lambda s, x0, a0, x1, a1, face: _corde(x0, a0, x1, a1, face) if s == "c" else _envergure(x0, a0, x1, a1, face); r1 = float(RANGS_H[int(np.argmin(np.abs(RANGS_H * (float(av_h(90.0)) - float(G.LEVRE(90.0))) - 1.1)))]); L = []      # r1 : le rang du maillage le plus proche de 1,1 in derriere le boudin
    def rg(q, face): s, x0, a0, x1, a1 = q; return f(s, x0, a0 if a0 is not None else float(a_rang(r1, x0, face)), x1, a1 if a1 is not None else float(a_rang(r1, x1, face)), face)
    def plaque(K):
        t = lin(0, 2 * np.pi, 57)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); B, S = [], []
        for k in K: x, a, d, nv = G.TRAPPES_RONDES[k]; o = uv(x, a, "b"); B.append((o + c * d / 50.8, "joint_tole", True)); q = lin(0, 2 * np.pi, nv + 1)[:-1] + .13; S.append((o + .87 * d / 50.8 * np.stack([np.cos(q), np.sin(q)], 1), "vis_peinte_8"))
        return B, S
    k = dict(os_="AILE", atlas="H", niv=2, ouvert=1); r = "[M] N101NX, photos redressées ; places à .1 - .6 in près, pas des rivets [E] 28 mm"
    pe = {"h": faces_carte(T.bpy.data.objects["AILE_EXTRADOS"], G.X_JOINT_PEAU), "b": faces_carte(T.bpy.data.objects["AILE_INTRADOS"], 109.0)}
    def add(nom, lig, vis, l, e, **o): L.append(dict(p=RB.pose(nom, pe["h" if e > 0 else "b"], PEAU, lig, vis), nom=nom, libelle=l, ref=r, eclate=(0, e, 0), **k, **o))
    add("TOLE_EXTRADOS", [(rg(q, "h"), "joint_tole", False) for q in JOINTS_H] + [(rg(q, "h"), "rivets_peau_28", False) for q in RIVETS_H], [], "Joints de tôle et rangs de rivets de l'extrados, sous la peinture", 12)
    B, S = plaque([k_ for k_ in range(len(G.TRAPPES_RONDES)) if k_ != PLAQUE_RADAR]); add("TOLE_INTRADOS", B + [(rg(q, "b"), "joint_tole", False) for q in JOINTS_B] + [(rg(q, "b"), "rivets_peau_28", False) for q in RIVETS_B], S, "Bords et vis des plaques de visite, joints de tôle et rivets de l'intrados", -12)
    fin = float(G.LEVRE_B(171.0)) + .12; add("TOLE_INTRADOS_G", [(_corde(171.0, -147.0, 171.0, fin, "b"), "joint_tole", False)], [], "Joint de tôle de l'intrados, derrière la nacelle du radar", -12, cote="g")
    B, S = plaque([PLAQUE_RADAR]); add("TOLE_INTRADOS_D", B + [(_corde(171.0, float(G.BOUDIN_B(171.0)) - .2, 171.0, fin, "b"), "joint_tole", False)], S, "Joint de tôle et plaque de visite de l'intrados droit, là où l'aile gauche porte le radar", -12, cote="d"); return L











# ================================================================== 4. BOUDINS DE DEGIVRAGE
_S = np.array([0, .035, .60, BANDE]); _HB = np.r_[.010, .016, .016, .034]      # bandelette mince sous les coupelles, puis la marche du caoutchouc epais : distance au bord, hauteur
RADAR_G = (170.35, 184.42); BIAIS_G = .40; ENTAILLE = (G.PALETTE_D["x"] - 1.45, G.PALETTE_D["x"] + 1.45)      # RADAR_G : bouts des boudins a coins vifs de part et d'autre du radar. Bout exterieur [M] F-HEGM 184,42 au nez, deux calages de camera a .03 in pres ; N694PB 184,3 a 184,8. Bout interieur [M] TBM 980 en vol 170,3 a 170,5 (+-.3). BIAIS_G : le coin d'extrados se rapproche du radar [M] F-HEGM .3 a .8, TBM 980 .5


def rangs(x):
    """rangs (v) autour du bord d'attaque a l'abscisse x, du bord d'extrados du boudin (v < 0) a son bord d'intrados (v > 0)"""
    a, b = v_de(G.BOUDIN_H, x, "h") + _S, v_de(G.BOUDIN_B, x, "b") - _S; return np.r_[a, nez(x, "h")[1:], 0.0, nez(x, "b")[::-1][:-1], b[::-1]]


def boudin(nom, x0, x1, coin0=None, coin1=None, pas=12.0, entaille=None, biais=(0.0, 0.0)):
    """caoutchouc colle autour du bord d'attaque entre x0 et x1, lisse et tendu : normales exactes de la surface, 5 degres au plus entre deux faces. coin0, coin1 : (rayon haut, rayon bas) des coins arrondis aux deux bouts. entaille : (xa, xb, va, vb) fenetre de la palette. biais : decalage en x du coin d'extrados de chaque bout"""
    X = np.r_[x0, x0 + .05, x0 + .70, x0 + .84, lin(x0 + 2.0, x1 - 2.0, max(3, int((x1 - x0) / pas) + 1)), x1 - .84, x1 - .70, x1 - .05, x1]
    if entaille: X = np.unique(np.round(np.r_[X[(X < entaille[0] - .5) | (X > entaille[1] + .5)], entaille[0] - .3, entaille[0], entaille[1], entaille[1] + .3], 4))
    n = len(X); Vv = np.array([rangs(x) for x in X]); m = Vv.shape[1]; Xg = np.repeat(X[:, None], m, 1); hr = np.r_[_HB, np.full(m - 8, .038), _HB[::-1]]
    for coin, xb, sens in ((coin0, x0, 1), (coin1, x1, -1)):
        if coin is None: continue
        s = Vv[0 if sens > 0 else -1]; s = s - s[0]; L = s[-1]; rr = np.where(s < L / 2, coin[0], coin[1]); d = np.minimum(s, L - s); e = np.where(d < rr, rr - np.sqrt(np.maximum(rr * rr - (rr - d) ** 2, 0)), 0); k = np.clip(1 - np.abs(X - xb) / (max(coin) * 1.4), 0, 1); Xg = Xg + sens * k[:, None] * e[None]
    for dx, xb in zip(biais, (x0, x1)):
        if dx: Xg = Xg + dx * np.interp(np.abs(X - xb), [.84, 2.0], [1, 0])[:, None] * np.clip((-Vv - 2.2) / (-Vv[:, :1] - 2.2), 0, 1) ** 1.4
    H = np.minimum(np.repeat(hr[None], n, 0), np.interp(np.minimum(np.abs(X - x0), np.abs(X - x1)), [0, .05, .70, .84], [.010, .019, .019, .038])[:, None])
    P = np.stack([-Xg.ravel(), Vv.ravel()], 1); C = PEAU.point(P, H.ravel()).reshape(n, m, 3); D = PEAU.point(P, -.05).reshape(n, m, 3)
    g = np.ones((n - 1, m - 1), bool)
    if entaille: xa, xb, va, vb = entaille; i0, i1 = int(np.argmin(np.abs(X - xa))), int(np.argmin(np.abs(X - xb))); j0, j1 = int(np.argmin(np.abs(Vv[i0] - va))), int(np.argmin(np.abs(Vv[i0] - vb))); g[i0:i1, j0:j1] = False
    p = coque(C, D, g, "degivreur"); N = PEAU.normale(P); return exacte(nom, p, np.concatenate([N, N])[p.places], 3.2, ((1.0, 0, 0), 14.0))


def tour_c(xs):
    """la meme grille dans la carte"""
    return np.array([np.concatenate([autour(x, av_h, "h", -1), autour(x, av_b, "b")[1:]]) for x in xs])


def tour_ba(xs, d):
    """grille autour du bord d'attaque, du bord cache de la peau d'extrados a celui d'intrados, a la hauteur d"""
    C = tour_c(xs); return PEAU.point(C.reshape(-1, 2), d).reshape(*C.shape[:2], 3)


def fond_joint(x):
    """fond noir d'un joint entre deux troncons : sous la peau autour du bord d'attaque, et posee sur la peau dans le dernier quart de pouce sous le bord du boudin (sinon un trait blanc se voit au bout de la fente)"""
    p = [nappe(tour_ba((x - .3, x + .3), -.035), "joint_noir", vers=(0, 0, 1))]
    for k, (f, face, s) in enumerate(((G.BOUDIN_H, "h", 1), (G.BOUDIN_B, "b", -1))): v = v_de(f, x, face) + s * np.array([.012, .15, .32]); p.append(nappe(np.array([PEAU.point(np.stack([np.full(3, -q), v], 1), .004) for q in (x - .12, x + .12)]), "joint_noir", 30 + 5 * k, vers=(0, 1 if face == "h" else -1, .2)))
    return ouverte(somme(p))


def boudins():
    b1, b2, b3 = G.BOUDINS; j = .03; V = rangs(174.0); va, vz = float(V[np.argmin(np.abs(V + 1.15))]), float(V[np.argmin(np.abs(V - 1.75))])
    L = [("AILE_BOUDIN_1", (b1[0], b1[1] - j, (.25, .25), None, 6.6), {}, "", "Boudin de dégivrage intérieur"), ("AILE_BOUDIN_2G", (b2[0] + j, RADAR_G[0]), dict(biais=(0, BIAIS_G)), "g", "Boudin de dégivrage médian gauche, arrêté devant la nacelle du radar"), ("AILE_BOUDIN_3G", (RADAR_G[1], b3[1] - j), dict(biais=(-BIAIS_G, 0)), "g", "Boudin de dégivrage extérieur gauche, après la nacelle du radar"),
         ("AILE_BOUDIN_2D", (b2[0] + j, b2[1] - j), {}, "d", "Boudin de dégivrage médian droit"), ("AILE_BOUDIN_3D", (b3[0] + j, b3[1] - j), dict(entaille=(*ENTAILLE, va, vz)), "d", "Boudin de dégivrage extérieur droit, entaillé pour le détecteur de décrochage")]
    r = [dict(p=boudin(n, *a, **o), nom=n, libelle=l, ref="[M] AOPA 980, N694PB, F-HAHF", eclate=(0, 0, 14), atlas="W", densite=.8, niv=5, ouvert=1, **({"cote": c} if c else {})) for n, a, o, c, l in L]
    r += [dict(p=nappe_peau("AILE_BA_RADAR", tour_c(lin(RADAR_G[0] - .4, RADAR_G[1] + .4, 4)), 0.0, PEINT, (0, 0, 1)), nom="AILE_BA_RADAR", libelle="Bord d'attaque peint sous la nacelle du radar", ref="[P] AOPA 980", eclate=(0, 0, 10), atlas="W", cote="g", ouvert=1),
          dict(p=nappe_peau("AILE_BA_PALETTE", tour_c(lin(ENTAILLE[0] - .3, ENTAILLE[1] + .3, 2)), -.01, PEINT, (0, 0, 1)), nom="AILE_BA_PALETTE", libelle="Bord d'attaque peint sous la platine du détecteur de décrochage", ref="[P] F-HAHF", eclate=(0, 0, 10), atlas="W", cote="d", ouvert=1),
          dict(p=fond_joint(b1[1]), nom="AILE_BOUDIN_FOND", libelle="Fond noir du joint entre les tronçons intérieur et médian du boudin", ref="[M] N694PB", eclate=(0, 0, 11), atlas="W", densite=.4, ouvert=1, niv=1),
          dict(p=fond_joint(b2[1]), nom="AILE_BOUDIN_FOND_D", libelle="Fond noir du joint entre les tronçons médian et extérieur du boudin droit", ref="[M] N694PB", eclate=(0, 0, 11), atlas="W", densite=.4, ouvert=1, niv=1, cote="d")]
    return r + vis_boudin()


def coupelle():
    """vis cruciforme de 8,7 mm, metal un peu dore, au creux d'une coupelle de 15 mm grise, creusee vers la vis ; trait noir entre les deux ; base ouverte, posee sur la bandelette du boudin [M] F-HEGM (tete .53 a .62 de la coupelle, coupelle a .26 du blanc de la peau, tete 1.6 fois plus claire que la coupelle, rouge/bleu 1.2), N101NX (.63 ; .19 ; 1.3 ; 1.13). 56 triangles : le trait noir est un disque pose sous la tete"""
    n, m = 20, 12; V = [(r * math.cos(q), r * math.sin(q), z) for r, z, k in ((.293, .018, n), (.192, .003, m), (.172, .008, m)) for q in lin(0, 2 * np.pi, k + 1)[:-1]]; F, M, i, j = [], [], 0, 0
    while i < n or j < m:      # couronne de 20 points dehors, 12 dedans
        if j == m or (i < n and (i + .5) / n <= (j + .5) / m): F.append((i, (i + 1) % n, n + j % m)); i += 1
        else: F.append((i % n, n + (j + 1) % m, n + j)); j += 1
    M = ["soute_gris"] * len(F); F += [tuple(range(n, n + m)), tuple(range(n + m, n + 2 * m))]; M += ["fond_vis", "acier_aube"]
    for k, (a, b) in enumerate(((.105, .026), (.026, .105))): o = len(V); z = .0092 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; F.append((o, o + 1, o + 2, o + 3)); M.append("fond_vis")
    return ouverte(Piece().ajoute(V, F, [[(V[i][0] + (0 if m != "fond_vis" else 2), V[i][1]) for i in f] for f, m in zip(F, M)], M))


PHASE_B = (140.72, 186.22)                             # une vis du bord bas des troncons 2 et 3 [M] F-HEGM (camera calee a la fois sur 13 vis hautes, 11 vis basses et le radome, ecart .03 in) ; pas commun VIS_BOUDIN_B


def vis_boudin():
    v = coupelle(); R = []; hors = (4.33 / .0254, 4.66 / .0254); g = lambda X, a, b: X[(X > a) & (X < b)]; H = np.asarray(G.VIS_BOUDIN_H, float); B0 = np.asarray(G.VIS_BOUDIN_B, float); p = float(B0[1] - B0[0]); B = np.r_[B0[B0 < 110.2], PHASE_B[0] + p * np.arange(-8, 9), PHASE_B[1] + p * np.arange(-3, 13)]; H = np.array([x + (.36 - abs(x - j)) * (1 if x > j else -1) if abs(x - j) < .36 else x for x in H for j in [min((110.2, 171.3), key=lambda z: abs(z - x))]]); B = np.array([x + (.36 - abs(x - j)) * (1 if x > j else -1) if abs(x - j) < .36 else x for x in B for j in [min((110.2, 171.3), key=lambda z: abs(z - x))]])      # une vis ne tombe jamais sur un joint de troncons

    pl = G.PALETTE_D["x"]; ecart = G.PALETTE_D["l"] / 2 + .40; Bd = np.array([pl + ecart * (1 if x > pl else -1) if abs(x - pl) < ecart else x for x in B])      # aile droite : une vis du bord bas ne passe pas sous la platine de la palette de décrochage

    def pose(xs, f, face): e = uv(xs, f(xs), face); P = uv(xs, f(xs) + AXE_VIS, face); P = e + unite(P - e) * AXE_VIS; return T.seme(v, T.reperes(PEAU, P, .015, np.array([1, .6])))
    for nom, c, xh, xb, l in (("AILE_VIS_BOUDIN_1", "", g(H, 31, 110.2), g(B, 31, 110.2), "Vis à coupelle du boudin intérieur"), ("AILE_VIS_BOUDIN_G", "g", np.r_[g(H, 110.2, hors[0]), g(H, hors[1], 230.3)], np.r_[g(B, 110.2, 169.6), g(B, 185.4, 230.3)], "Vis à coupelle des boudins gauches"), ("AILE_VIS_BOUDIN_D", "d", g(H, 110.2, 230.3), g(Bd, 110.2, 230.3), "Vis à coupelle des boudins droits")):
        R.append(dict(p=ouverte(somme([pose(xh, G.BOUDIN_H, "h"), pose(xb, G.BOUDIN_B, "b")])), nom=nom, libelle=l, ref="[M] F-HEGM, F-HAHF, N694PB", eclate=(0, 0, 17), atlas="W", niv=1, ouvert=1, **({"cote": c} if c else {})))
    return R


# ================================================================== 8. LOGEMENT DU VOLET
_XT = np.r_[29.8, np.arange(33, 200, 8.35), 203.0]; _GL = lin(0, .95, 58)


def _courbe(x):
    """profondeur sous l'extrados de la courbe que le volet ne depasse jamais (G.logement_volet), en fonction de g = (a - levre) / (levre_b - levre)"""
    L = G.logement_volet(x, 97)[::-1]; a0, a1 = float(G.LEVRE(x)), float(G.LEVRE_B(x)); return np.interp(_GL, (L[:, 0] - a0) / (a1 - a0), y_haut(np.full(97, x), L[:, 0]) - L[:, 1])
_TD = np.array([_courbe(x) for x in _XT])


def d_volet(x, g):
    x, g = np.broadcast_arrays(np.asarray(x, float), np.asarray(g, float)); i = np.clip(np.searchsorted(_XT, x) - 1, 0, len(_XT) - 2); u = (x - _XT[i]) / (_XT[i + 1] - _XT[i]); h = np.clip(g, 0, .9499) / .95 * 57; j = h.astype(int); w = h - j; q = lambda i: _TD[i, j] * (1 - w) + _TD[i, j + 1] * w; return q(i) * (1 - u) + q(i + 1) * u


G_PLI, G_C0, G_C1, G_B = .45, .64, .77, .86              # pli (debut du flanc arriere), crete du chapeau, fin du flanc avant : fractions de la distance levre -> bord d'intrados [M] 2066681
JAUNE_L = .70                                            # bande nue jaune-vert sous la levre [M] 18 a 20 mm sur 2066681 et 2066633
def d_base(x): x = np.asarray(x, float); q = x.ravel(); a = np.asarray(G.LEVRE_B(q)); return (.22 * (y_haut(q, a) - y_bas(q, a))).reshape(x.shape)      # profondeur du panneau devant le chapeau
def releve(x): return .40 * np.clip((42.5 - np.asarray(x, float)) / 5.5, 0, 1)      # le nez du volet (module volet, bosse sur le chariot interieur) depasse la courbe commune de .39 in a x 35, 0 a x 42 : le chapeau s'efface d'autant
FERRURES_SP = ((157.45, 160.35, 1.55), (185.50, 187.05, .66))      # (x, x, recul) : echancrures du bord avant du panneau sous les ferrures du spoiler (module gauchissement), derriere le bord avant de l'ouverture ; la bielle de commande passe dans la premiere, les griffes de la charniere simple dans la seconde
def t_sp(x): a = float(G.SPOILER_AV(x)) - .5; return float((np.array([x, float(y_haut(x, a)) - 1.3, a]) - G.AXE_I) @ U)
T_SP = [(t_sp(a), t_sp(b), h) for a, b, h in FERRURES_SP]
def recul(t): t = np.asarray(t, float); return sum(h * (np.minimum(t - a, b - t) > .01) for a, b, h in T_SP)      # 0 hors des echancrures
def d_plat(x, g): return np.minimum(np.where(np.asarray(g) < .04, EPL + .008, .14), d_volet(x, g) + .008)


def profondeur(x, g, A):
    """profondeur de la face visible du panneau sous l'extrados ; A : hauteur du chapeau (0 : absent, 1 : entier)"""
    x, g, A = np.broadcast_arrays(*(np.asarray(q, float) for q in (x, g, A))); e = lambda k: np.full(x.shape, k); p1, b, c0, c1 = d_plat(x, e(G_PLI)), d_base(x), d_volet(x, e(G_C0)) - .015 - releve(x), d_volet(x, e(G_C1)) - .015 - releve(x); rampe = lambda g0, g1, a, z: a + (z - a) * np.clip((g - g0) / (g1 - g0), 0, 1)
    sans = np.where(g <= G_PLI, d_plat(x, g), rampe(G_PLI, G_B, p1, b)); avec = np.where(g <= G_PLI, d_plat(x, g), np.where(g < G_C0, rampe(G_PLI, G_C0, p1, c0), np.where(g <= G_C1, d_volet(x, g) - .015 - releve(x), rampe(G_C1, G_B, c1, b)))); return sans + A * (avec - sans)


_COL = [.14, .21, .32, G_PLI - .015, G_PLI + .015, G_C0 - .012, G_C0 + .012, G_C1 - .012, G_C1 + .012, G_B - .01, G_B + .02, 1.12]; NC = len(_COL) + 4


def colonnes(x, t=None):
    """abscisses a (n, NC) des colonnes du panneau, de la levre au longeron (sous le spoiler il s'arrete au bord avant de l'ouverture : la commande passe devant), et leurs g"""
    x = np.asarray(x, float); a0, a1, al = G.LEVRE(x), G.LEVRE_B(x), np.where(x < 146.7, G.LONGERON_AR(x) - .01, G.SPOILER_AV(x) + (.35 if t is None else np.where(recul(t) > 0, -recul(t), .35))); c = a1 - a0; a = np.stack([a0 + .026, a0 + JAUNE_L] + [a0 + k * c for k in _COL], -1); a = np.concatenate([a, .5 * (a[..., -1:] + al[..., None]), al[..., None]], -1); return a, (a - a0[..., None]) / c[..., None]


def coupe_logement(t, A):
    """points (n, NC, 3) de la face visible du panneau dans les plans t (in, depuis AXE_I), et leur profondeur"""
    t = np.asarray(t, float); x = np.repeat((G.AXE_I[0] + t * U[0])[:, None], NC, 1); A = np.asarray(A, float)[:, None]
    for _ in range(10):
        a, g = colonnes(x[:, NC // 2], t); a = a + (G.LEVRE(x) - G.LEVRE(x[:, NC // 2])[:, None]) * (np.arange(NC) < 4); D = profondeur(x, g, A); y = y_haut(x.ravel(), a.ravel()).reshape(a.shape) - D; x = G.AXE_I[0] + (t[:, None] - (y - G.AXE_I[1]) * U[1] - (a - G.AXE_I[2]) * U[2]) / U[0]
    return np.stack([x, y, a], -1), D


def t_x(x):
    """t du plan qui passe par la crete a l'abscisse x"""
    x = np.asarray(x, float); a = G.LEVRE(x) + .7 * (G.LEVRE_B(x) - G.LEVRE(x)); return t_de(np.stack([x, y_haut(x, a) - 1.6, a], -1))


def rangs_logement():
    """plans du panneau et hauteur du chapeau : bouts en pyramide de part et d'autre de chaque ferrure, et aux deux extremites"""
    X = [(36.0, 0), (36.85, 1)]
    for x in G.FERRURES_LOGEMENT: X += [(x - 1.95, 1), (x - 1.05, 0), (x + 1.05, 0), (x + 1.95, 1)]
    X = np.array(X + [(195.1, 1), (195.95, 0)]); Z = [X[0]]
    for a, b in zip(X[:-1], X[1:]): k = int((b[0] - a[0]) / 21.0) + 1; Z += [a + (b - a) * i / k for i in range(1, k + 1)]
    Z = np.array(Z); t, A = np.r_[T_I + .04, t_x(Z[:, 0]), T_E - .04], np.r_[0, Z[:, 1], 0]; q = np.array([v for a, b, h in T_SP for v in (a, a + .02, b - .02, b)])
    k = np.array([np.abs(q - v).min() > .5 or i in (0, len(t) - 1) for i, v in enumerate(t)]); T_ = np.r_[t[k], q]; o = np.argsort(T_); return T_[o], np.r_[A[k], np.interp(q, t, A)][o]


FINS_LOG = [JAUNE] + [BLANC] * (NC - 2)      # blanc uni : a 1 pixel par mm les alveoles de 6 mm ne donnaient qu'un moire


def logement():
    t, A = rangs_logement(); C, D = coupe_logement(t, A); K = C.copy(); ep = np.full(D.shape, .079); K[..., 1] += np.maximum(D - np.maximum(D - ep, .045), np.where(np.arange(NC) < 5, .012, -9)); s = np.cross(C[5, 9] - C[5, 8], C[6, 8] - C[5, 8])[1] < 0      # la face visible regarde vers le bas
    p = nappe(C, BLANC, fins=FINS_LOG) if s else retourne(nappe(C, BLANC, fins=FINS_LOG)); R = [dict(p=p, nom="AILE_LOGEMENT", libelle="Panneau blanc du logement du volet, sous l'extrados, avec son long raidisseur en chapeau", ref="[M] N101NX, N940ZA", eclate=(0, 0, 8), atlas="X", densite=.55, ouvert=1)]; Q = []
    i = int(np.argmin(np.abs(C[:, NC // 2, 0] - 147.15))); q = np.concatenate([K[i:, 2:], C[i:, -1:]], 1); z = q[-1].copy(); z[:, 0] = 196.52; z[:, 1] += y_haut(z[:, 0], z[:, 2]) - y_haut(q[-1, :, 0], z[:, 2]); q = np.concatenate([q, z[None]]); f = nappe(q, FOND_SP, vers=(0, 1, 0)); f.f, f.uv = [a[1:] + a[:1] for a in f.f], [a[1:] + a[:1] for a in f.uv]; R.append(dict(p=f, nom="AILE_FOND_SPOILER", libelle="Fond du logement du spoiler : dessus du panneau du logement du volet", ref="[C] N101NX", eclate=(0, 5, 3), atlas="X", densite=.6, ouvert=1))
    for k, t in ((0, np.r_[t_x(X0 + .16), T_I + .04]), (2, np.r_[T_E - .04, T_E + .62, T_E + .66, float(t_de(G.RAIL_E.pt(0, 0, 26.8)))])):      # baies ouvertes des rails interne et externe : le dessous de l'extrados
        P, D = coupe_logement(t, np.zeros(len(t))); P[k:, 5:, 1] = y_haut(P[k:, 5:, 0].ravel(), P[k:, 5:, 2].ravel()).reshape(len(t) - k, -1) - .13
        if k == 0: P[0, :, 0] = X0 + .02; P[0, :, 1] = y_haut(P[0, :, 0], P[0, :, 2]) - np.minimum(D[0], .13)
        else:      # bord du cote de l'aileron : dans le plan du bout de la peau (t = 27), il en sortait de 2,8 mm
            for _ in range(3): P[-1, :, 0] -= np.maximum(G.RAIL_E.sht(P[-1])[:, 2] - 26.5, 0) / 25.4; P[-1, 5:, 1] = y_haut(P[-1, 5:, 0], P[-1, 5:, 2]) - .13
        Q.append(nappe(P, BLANC, 150 * k, fins=[JAUNE] + [BLANC] * (NC - 2), vers=(0, -1, 0)))
    x = np.r_[199.9, 210, 220, 230, 238.6]; a = G.AILERON_H(x)[:, None] + .036 + (G.LONGERON_AR(x) - G.AILERON_H(x))[:, None] * lin(0, 1, 4)[None]; Xg = np.repeat(x[:, None], 4, 1); Xg[0] = x_dans(FIXE_E, a[0], "h") + .01; Xg[-1] = G.x_bout("saumon", a[-1], "h") - .04; Q.append(nappe(np.stack([Xg, y_haut(Xg.ravel(), a.ravel()).reshape(Xg.shape) - DB, a], -1), "fond_vis", 600, vers=(0, -1, 0)))      # baie de l'aileron : fond gris tres fonce, vu par la fente de dessous, noire sur toutes les photos [M] XO, OE-EKZ
    for k, (x0, x1, da) in enumerate(((145.2, G.ENCOCHE_SPOILER["x"] - 1.1, .20), (G.ENCOCHE_SPOILER["x"] - 1.1, G.ENCOCHE_SPOILER["x"] + 1.1, .95), (G.ENCOCHE_SPOILER["x"] + 1.1, 197.3, .20))):      # devant l'ouverture du spoiler, jusqu'au longeron
        x = lin(x0, x1, 2 + int((x1 - x0) / 13)); a = np.stack([G.SPOILER_AV(x) + da, .5 * (G.SPOILER_AV(x) + da + G.LONGERON_AR(x)), G.LONGERON_AR(x)], -1); Xg = np.repeat(x[:, None], 3, 1); Q.append(nappe(np.stack([Xg, y_haut(Xg.ravel(), a.ravel()).reshape(Xg.shape) - DB, a], -1), BLANC, 800 + 20 * k, vers=(0, -1, 0)))
    x = np.array([197.2, 199.70]); a = G.LONGERON_AR(x)[:, None] + (-164.05 - G.LONGERON_AR(x))[:, None] * lin(0, 1, 3)[None]; Xg = np.repeat(x[:, None], 3, 1); Q.append(nappe(np.stack([Xg, y_haut(Xg.ravel(), a.ravel()).reshape(Xg.shape) - DB, a], -1), BLANC, 900, vers=(0, -1, 0)))      # au-dessus de la case des poulies, entre la nervure et la paroi exterieures
    R.append(dict(p=ouverte(somme(Q)), nom="AILE_DOUBLURE_HAUTE", libelle="Dessous de l'extrados dans les baies des rails et de l'aileron", ref="[M] N101NX", eclate=(0, 3, 3), atlas="X", densite=.5, ouvert=1)); return R


def doublures_basses():
    """dessus de la peau d'intrados, vu par le logement ouvert et par la fente de l'aileron"""
    def bande(x, f, p0, p1, dec):
        x = np.asarray(x, float); a1, a0 = f(x), G.LONGERON_AR(x) + .02; a = a0[:, None] + (a1 - a0)[:, None] * lin(0, 1, 4)[None]; Xg = np.repeat(x[:, None], 4, 1)
        if p0: Xg[0] = x_dans(p0, a[0])
        if p1: Xg[-1] = G.x_bout("saumon", a[-1], "b") - .04 if p1 == "saumon" else x_dans(p1, a[-1])
        return nappe(np.stack([Xg, y_bas(Xg.ravel(), a.ravel()).reshape(Xg.shape) + DB, a], -1), BLANC, dec, vers=(0, 1, 0))
    Q = [bande([X0 + .1, plan_x(COUPE_I, lambda x: A_CI + 0 * x)], lambda x: np.full(len(x), A_CI + .003), None, COUPE_I, 0), bande(np.r_[plan_x(COUPE_I), np.arange(41, 192, 10.0), plan_x((G.RAIL_E, -117.0))], lambda x: G.LEVRE_B(x) + .025, COUPE_I, (G.RAIL_E, -117.0), 100), bande(np.r_[plan_x(FIXE_E, G.AILERON_B0), 210, 219, 226, 230, 232.5, 234.5, 236, 237.2, 238.2, 239.0], lambda x: G.AILERON_B0(x) + .025, FIXE_E, "saumon", 400)]      # stations serrees vers le bout, ou la peau se releve : avec moins, la doublure passait au-dessus de la tranche de la peau et montrait son dos par la fente
    q = Q[2].v.reshape(-1, 4, 3)      # petits retours de la troisieme bande, au bout cote saumon et le long de la fente de l'aileron : on voyait son dos par la, vers (238, .5, -161.2)
    for b, vers, dec in ((q[-1], (1, 0, 0), 700), (q[:, -1], (0, 0, -1), 720)): c = b.copy(); c[:, 1] = y_bas(b[:, 0], b[:, 2]) + .015; Q.append(nappe(np.stack([b, c]), BLANC, dec, vers=vers))
    return [dict(p=ouverte(somme(Q)), nom="AILE_DOUBLURE_BASSE", libelle="Face intérieure de la peau d'intrados derrière le longeron", ref="[M] N101NX", eclate=(0, -4, 3), atlas="X", densite=.45, ouvert=1)]


# ------------------------------------------------------------------ nervures et parois, dans les plans des rails
def plan_rail(rail, t, vers_bout):
    """carte plane a t mm du plan du rail, vue du cote du bout d'aile (vers_bout) ou du fuselage ; u = -s ou s, v = h, en pouces"""
    return T.CartePlane(rail.pt(0, 0, t), (-1.0 if vers_bout else 1.0) * G.R_VOLET, G.H_VOLET)


def courbe_plan(plan, g0, recul, n=13, sup=0.0):
    """points de la courbe du volet dans un plan t, de la fraction g0 (haut) jusqu'en bas devant le nez, ecartes du volet de recul ; sup : ecart de plus au nez (volet plus plein que la courbe commune)"""
    x = float(plan[0].x)
    for _ in range(4): L = G.logement_volet(float(np.clip(x, 30, 202)), 97)[::-1]; x = float(np.mean(G.x_plan(plan, L[:, 1], L[:, 0])))
    a0, a1 = float(G.LEVRE(x)), float(G.LEVRE_B(x)); L = L[(L[:, 0] - a0) / (a1 - a0) >= g0]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; L = np.stack([np.interp(lin(0, l[-1], n), l, L[:, i]) for i in (0, 1)], 1); t = unite(np.gradient(L, axis=0)); q = np.stack([-t[:, 1], t[:, 0]], 1); q = q if q[-1, 0] > 0 else -q; L = L + (recul + sup * np.clip(((L[:, 0] - a0) / (a1 - a0) - .36) / .30, 0, 1))[:, None] * q; return np.stack([G.x_plan(plan, L[:, 1], L[:, 0]), L[:, 1], L[:, 0]], 1)


def passe_bielle(plan):
    """point ou la ligne des bielles traverse un plan t"""
    c = G.ligne_bielles(60.0); d = G.ligne_bielles(61.0) - c; return c + d * (float(t_de(plan[0].pt(0, 0, plan[1]))) - float(t_de(c))) / float(d @ U)


def nervures():
    R = []; c1 = np.array(cercle(0, 0, 1, 24))
    for nom, plan, vers, l in (("AILE_NERVURE_I", LOG_I, False, "Nervure qui ferme le logement près du rail intérieur"), ("AILE_NERVURE_E", LOG_E, True, "Nervure qui ferme le logement près du rail extérieur")):
        C = plan_rail(*plan, vers); K = courbe_plan(plan, .36, .06, sup=0.0 if vers else .40); ah = float(G.LONGERON_AR(K[0, 0])) - .01; H = section_plan(plan, lin(ah, K[0, 2] + .05, 7), "h", -.10)
        if vers: Z = coupe_logement([T_E - .04], [0])[0][0, ::-1] - [0, .004, 0]; H = np.concatenate([section_plan(plan, [ah, float(Z[0, 2]) + .02], "h", -.10), Z[Z[:, 2] > K[0, 2] + .05]])      # sous le bout du spoiler : la nervure s'arrete au panneau
        B = C.plat(section_plan(plan, lin(float(K[-1, 2]), ah, 5), "b", -.125)); ce = C.plat(passe_bielle(plan)[None]); tr = [ce + .84 * c1]
        if vers: yb = float(np.interp(ce[0, 0], B[:, 0], B[:, 1])); q = math.asin((yb - ce[0, 1]) / .60); q = lin(math.pi - q, q, 15); B = np.concatenate([B[B[:, 0] < ce[0, 0] - .66], ce + .60 * np.stack([np.cos(q), np.sin(q)], 1), B[B[:, 0] > ce[0, 0] + .66]]); tr = [C.plat((np.asarray(G.pivot(G.RAIL_E), float) + [-2.53, 1.276, .062])[None]) + .74 * c1]      # passage du renvoi du verin exterieur (module mecavolet, bride de 28 mm)
        P = np.concatenate([C.plat(np.concatenate([H, K])), B]); R += [dict(p=T.tole(nom, C, P, tr, d0=-.08, fin=BLANC, fin_dos=BLANC, biseau=.015), nom=nom, libelle=l, ref="[C] N101NX", eclate=(0, 0, 6), atlas="X", densite=.6)]
        if tr: R += [dict(p=T.moulure(C, tr[0], [(.0, .004), (.10, .004), (.10, .02), (.03, .06), (-.02, .06), (-.02, -.09), (.0, -.09)], BLANC), nom=nom.replace("NERVURE", "BORD"), libelle="Bord rabattu du passage du renvoi" if vers else "Bord rabattu du passage de la bielle", ref="[E]", eclate=(0, 0, 6), atlas="X", densite=.6, niv=2)]
    # paroi de bout entre le volet et l'aileron : pleine du longeron a la levre ; devant le nez du volet elle descend jusqu'a la peau d'intrados
    plan = (G.RAIL_E, 26.6); C = plan_rail(*plan, True); al = float(G.LONGERON_AR(199.7)) - .01; H = section_plan(plan, lin(al, plan_a(plan, G.LEVRE, "h") + .02, 9), "h", -.122); K = courbe_plan(plan, .02, .05, 9)[1:]; pb = float(G.RAIL_E.pt(58.0, 200)[2]); K = K[K[:, 2] < pb - .3]; B = section_plan(plan, lin(pb, al, 5), "b", -.06); ax = C.plat(G.RAIL_E.pt(-78, 252, 26.6)[None]) + .38 * c1
    R.append(dict(p=T.tole("AILE_PAROI_E", C, C.plat(np.concatenate([H, K, B])), [ax], d0=-.075, fin=BLANC, fin_dos=BLANC, biseau=.015), nom="AILE_PAROI_E", libelle="Paroi de bout entre le volet et l'aileron", ref="[C] N101NX", eclate=(3, 0, 3), atlas="X", densite=.7)); return R


# ================================================================== 9. LONGERON ARRIERE
C_LAR = T.CartePlane((0, 0, float(G.LONGERON_AR(0.0))), (-1, 0, -.03995), (0, 1, 0))      # face arriere de l'ame, vue de derriere
_K = G.RAIL_E.pt(-236.9, 291.2, -101.5); TROUS_LONGERON = [(233.5, 2.0, .36), (float(_K[0]), float(_K[1]), .374)]      # arbre du tambour exterieur de l'aileron ; cable du verin externe : trou de 19 mm au milieu de sa course de 4,5 mm, son passe-fil et son manchon sont dans MVOLET_SUPPORT_E


def lar(x, y, d=0.0): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return C_LAR.point(C_LAR.plat(np.stack([x, y, G.LONGERON_AR(x)], -1)), d)


def longeron():
    x = np.r_[X0 + .15, np.arange(36, 238, 11.2), 238.5]; a = G.LONGERON_AR(x); h, b = y_haut(x, a) - .10, y_bas(x, a) + .10; H, B = (C_LAR.plat(np.stack([x, y, a], 1)) for y in (h, b)); tr = [np.concatenate([C_LAR.plat(np.array([[x_, y_, float(G.LONGERON_AR(x_))]]))[0] + r_ * np.array(cercle(0, 0, 1, 16))]) for x_, y_, r_ in TROUS_LONGERON]; o = T.tole("AILE_LONGERON_AR", C_LAR, np.concatenate([H, B[::-1]]), tr, d0=-.12, fin=BLANC, fin_dos=BLANC, maille=(90., 90.), bord=(90., 90.), biseau=.01); Q = []
    for f, s in ((y_haut, -1), (y_bas, 1)): Q.append(boucle(np.stack([np.stack([x, f(x, a - (d if e < .2 else 0.0)) + s * (.10 + e), a - d], 1) for e, d in ((.035, .004), (.035, .95), (.115, .95), (.115, .10), (.80, .10), (.80, .004))], 1), BLANC))      # semelles : cornieres paralleles aux peaux, l'aile arriere est visible
    S = np.array([(0, .004), (.62, .004), (.62, .07), (.07, .07), (.07, .60), (0, .60)])
    for x_ in (45.5, 58.3, 66.5, 84.3, 93.7, 103.1, 124.8, 136.8, 164.6, 180.6, 208.0, 219.5, 231.0): a_ = float(G.LONGERON_AR(x_)); Q.append(boucle(np.stack([lar(x_ + S[:, 0], np.full(6, y), S[:, 1]) for y in (float(y_bas(x_, a_)) + .95, float(y_haut(x_, a_)) - .95)]), BLANC))      # raidisseurs verticaux en corniere
    return [dict(p=o, nom="AILE_LONGERON_AR", libelle="Longeron arrière : âme peinte en blanc", ref="[M] ferrures d'attache [E] détail", eclate=(0, 0, 4), atlas="X", densite=.45), dict(p=ouverte(somme(Q)), nom="AILE_LONGERON_SEMELLES", libelle="Semelles et raidisseurs du longeron arrière", ref="[E]", eclate=(0, 0, 3), atlas="X", densite=.45, niv=3)]


# ================================================================== logement du spoiler : ses deux bouts (le fond est le dos du panneau du logement du volet ; raidisseur rivete, nervure du milieu et chapes : module gauchissement)
def joues_spoiler():
    R = []
    for nom, x_, d, l in (("AILE_JOUE_SPOILER_I", 148.52, 1, "Bout intérieur du logement du spoiler"), ("AILE_JOUE_SPOILER_E", 196.46, -1, "Bout extérieur du logement du spoiler")):
        a = lin(float(G.SPOILER_AV(x_)) + .30, float(G.SPOILER_AR(x_)) - .75, 8); C = T.CartePlane((x_, 0, 0), (0, 0, -d), (0, 1, 0)); g = (a - float(G.LEVRE(x_))) / float(G.LEVRE_B(x_) - G.LEVRE(x_)); X = np.full(8, x_); h = y_haut(X, a); bas = h - (profondeur(X, g, 1.0 if d < 0 else 0.0) - .079) - .03
        R.append(dict(p=T.tole(nom, C, C.plat(np.concatenate([np.stack([X, h - .06, a], 1), np.stack([X, bas, a], 1)[::-1]])), d0=-.06, fin=GRIS_SP, fin_dos=GRIS_SP, biseau=.012), nom=nom, libelle=l, ref="[C] N101NX", eclate=(0, 5, 3), atlas="X", densite=.6, niv=2))
    return R


# ================================================================== 7. TALON ET PAROI D'EMPLANTURE
def levre_talon():
    """levre mince qui prolonge la peau d'intrados sous la base du carenage interieur, devant le nez du volet rentre : pas de fente le long du carenage"""
    a1 = plan_a(FIXE_I, G.LEVRE_B); a0 = a1 - 2.8; c = np.concatenate([bord_carenage("I", a1 - .02, a0, FIXE_I[1], 6), bord_plan_t((FIXE_I[0], FIXE_I[1] - 1.0), a0, a1 - .02)])
    return dict(p=T.tole("AILE_TALON_LEVRE", PEAU, c, d0=-EPL, maille=(6.0, 2.4), bord=(6.0, 2.4), fin_dos=BLANC), nom="AILE_TALON_LEVRE", libelle="Lèvre du talon, sous le carénage du rail intérieur", ref="[M] XO125 au RIAT 2019 : aucune fente ; [E] forme", eclate=(-3, -3, -6), atlas="W")


def talon():
    """coin fixe entre le karman et le plan fixe_i, de la levre au bord de fuite"""
    if FIXE_I[1] < -52: return []      # le volet va jusqu'au karman (constat du module volet sur DGA 1372) : plus de talon
    from mathutils.geometry import tessellate_polygon; from mathutils import Vector
    n = 12; tour = [("h", a) for a in lin(float(G.LEVRE(X0)), float(G.a_bf(30.5)), n)] + [("b", a) for a in lin(float(G.a_bf(30.5)), float(G.LEVRE_B(X0)), n + 4)]; A, B = [], []
    for c, a in tour: f = y_haut if c == "h" else y_bas; x = float(x_dans(FIXE_I, a, c)); A.append((X0, float(f(X0, a)), a)); B.append((x, float(f(x, a)), a))
    A, B = np.array(A), np.array(B); m = len(A); V = np.vstack([A, B]); F, UV, M = [], [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([A, A[:1]]), axis=0), axis=1))]
    for i in range(m): j = (i + 1) % m; F.append((i, j, m + j, m + i)); UV.append([(L[i], 0), (L[i + 1], 0), (L[i + 1], 1.5), (L[i], 1.5)]); M.append(PEINT if i < m - 1 else BLANC)
    for o, s, fi in ((0, 1, BLANC), (m, -1, PEINT)):
        W = V[o:o + m]
        for t in tessellate_polygon([[Vector((q[2], q[1], 0)) for q in W]]):
            q = [W[k] for k in t]
            if abs((q[1][2] - q[0][2]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][2] - q[0][2])) > 1e-9: F.append(tuple(o + k for k in t)); UV.append([(100 * (1 if o else 2) + W[k][2], W[k][1]) for k in t]); M.append(fi)
    return [dict(p=Piece().ajoute(V, F, UV, M), nom="AILE_TALON", libelle="Talon fixe d'emplanture, entre le karman et le bout du volet", ref="[E] raccord au karman", eclate=(-3, 0, -6), atlas="W"), levre_talon()]


def nette(p):
    """retire les sommets qui ne servent a aucune face"""
    u = np.unique(np.concatenate([np.array(f) for f in p.f])); re = -np.ones(len(p.v), int); re[u] = np.arange(len(u)); q = Piece(); q.v, q.f, q.uv, q.m = np.asarray(p.v, float)[u], [tuple(int(re[i]) for i in f) for f in p.f], p.uv, p.m; return q


def joint_karman():
    """mastic peint au fond de la fente de 1 mm entre le bord du karman (x 29,60) et la peau : aucun jour"""
    hb = [autour(X0, av_h, "h", -1)[:-1], autour(X0, av_b, "b")]; ar = [uv(np.full(20, X0), lin(float(G.LEVRE(X0)) + .02, float(av_h(X0)), 20), "h")[:-1], uv(np.full(20, X0), lin(float(av_b(X0)), float(G.LEVRE_B(X0)) + .02, 20), "b")[1:]]; v = np.concatenate([ar[0], hb[0], hb[1], ar[1]])[:, 1]
    return [dict(p=nappe_peau("AILE_JOINT_KARMAN", np.stack([np.stack([np.full(len(v), -x), v], 1) for x in (29.588, 29.66)]), -.047, PEINT, (0, 0, 1)), nom="AILE_JOINT_KARMAN", libelle="Mastic peint entre le karman et la peau de l'aile", ref="[C] DGA 1372", eclate=(-2, 0, 0), atlas="W", densite=.5, ouvert=1)]


def rondelle(r, h, n=12):
    t = lin(0, 2 * np.pi, n + 1)[:-1]; V = [(r * math.cos(q), r * math.sin(q), z) for z in (-.002, h) for q in t]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(range(n))[::-1]]; return Piece().ajoute(V, F, [[(V[i][0], V[i][1] + V[i][2]) for i in f] for f in F], "visserie")


def paroi_racine():
    x = X0 + .13; a = np.r_[float(G.LONGERON_AR(x)) - .02, lin(-170, float(G.LEVRE(x)) + .3, 10)]; X = np.full(len(a), x); ab = lin(a[-1], a[0], 8); C = T.CartePlane((x, 0, 0), (0, 0, -1), (0, 1, 0)); q = C.plat(np.concatenate([np.stack([X, y_haut(X, a) - .06, a], 1), np.stack([np.full(8, x), y_bas(np.full(8, x), ab) + .06, ab], 1)])); tr = C.plat(np.array([[x, *G.SORTIE_FUSELAGE[1:]]])) + 1.1 * np.array(cercle(0, 0, 1, 28))
    R = [dict(p=T.tole("AILE_PAROI_RACINE", C, q, [tr], d0=-.06, fin=BLANC, fin_dos=BLANC), nom="AILE_PAROI_RACINE", libelle="Paroi d'emplanture qui ferme le logement du volet vers le fuselage", ref="[C] N101NX", eclate=(-4, 0, 0), atlas="X", densite=.7),
         dict(p=T.moulure(C, tr, [(.0, .004), (.16, .004), (.16, .02), (.04, .06), (-.03, .06), (-.03, -.07), (.0, -.07)], BLANC), nom="AILE_PAROI_RACINE_BORD", libelle="Bord du passage de la bielle dans la paroi d'emplanture", ref="[E]", eclate=(-4, 0, 0), atlas="X", densite=.7, niv=2)]
    # ferrure en L boulonnee au bout interieur du logement, le long du nez du volet : trois vis six pans [C] LH_2066635
    cp = plan_rail(G.RAIL_I, 76.0, False); base = cp.plat(courbe_plan(LOG_I, .5, .16, 9, sup=.40))[2:7]; t = unite(np.gradient(base, axis=0)); q = np.stack([-t[:, 1], t[:, 0]], 1); q = q if q[-1, 0] < 0 else -q; ext = base + q * 1.0; m = .5 * (base + ext); b = nette(six_pans(.42, .19, fin="visserie") + rondelle(.30, .03))
    return R + [dict(p=T.tole("AILE_EQUERRE", cp, np.concatenate([base, ext[::-1]]), d0=.003, d1=.09, fin=BLANC, fin_dos=BLANC, biseau=.02), nom="AILE_EQUERRE", libelle="Ferrure boulonnée au bout intérieur du logement", ref="[C] N101NX", eclate=(-3, 0, 3), atlas="X", niv=2),
                dict(p=somme([b.T(repere(tuple(cp.point(m[i:i + 1], .09)[0]), tuple(cp.n), tuple(G.H_VOLET))) for i in (0, 2, 4)]), nom="AILE_EQUERRE_VIS", libelle="Trois vis six pans de la ferrure d'emplanture", ref="[C] N101NX", eclate=(-3, 0, 3), atlas="X", niv=1)]


# ================================================================== 5-6. CLOISON DE DECROCHAGE, MARCHE
def lisse(P, k=2):
    """ligne passant par les points P, k segments par intervalle (Hermite, tangentes par differences)"""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d = np.gradient(P, s, axis=0); R = [P[0]]
    for i in range(len(P) - 1):
        h = s[i + 1] - s[i]
        for t in np.arange(1, k + 1) / k: R.append((2 * t ** 3 - 3 * t ** 2 + 1) * P[i] + (t ** 3 - 2 * t ** 2 + t) * h * d[i] + (3 * t ** 2 - 2 * t ** 3) * P[i + 1] + (t ** 3 - t ** 2) * h * d[i + 1])
    return np.array(R)


def pied_cloison(A, s):
    """pied epaissi et cordon de mastic : bande ouverte qui fait le tour de la cloison (contour A, distance s derriere le nez) ; le dessus rentre dans la tole, la hauteur tombe a .07 in au nez, la ou la cloison sort de l'aile"""
    if T.aire(A) < 0: A, s = A[::-1], s[::-1]
    k = np.minimum(np.interp(s, [0, .10, .35, .8, 1.6], [.20, .22, .42, .75, 1.0]), np.interp(s.max() - s, [.05, .12, .9], [.20, .26, 1.0])); W = T._dehors(A, True); q = .5 + .5 * k; V = np.stack([PEAU.point(A + ((e * q) if e > .01 else np.full(len(A), e))[:, None] * W, h * (k if h > .01 else 1.0) * np.ones(len(A))) for e, h in ((.175, -.03), (.165, .012), (.10, .028), (.05, .07), (.028, .20), (.004, .33), (-.088, .318))], 1)
    V = np.concatenate([V, V[:1]]); i = (len(V) - 1) // 2; ext = PEAU.point(A[i:i + 1] + W[i:i + 1], 1.0)[0] - PEAU.point(A[i:i + 1])[0]; p = nappe(V, PEINT, vers=ext); p.angle = 45.0; return p


def cloison():
    c = G.CLOISON; X_ = lambda a: c["x"][0] + (c["x"][1] - c["x"][0]) * (np.asarray(a, float) - c["a"][0]) / (c["a"][1] - c["a"][0]); C = T.CartePlane((c["x"][0], 0, c["a"][0]), (c["x"][1] - c["x"][0], 0, c["a"][1] - c["a"][0]), (0, 1, 0)); p = lambda a, h: (float(X_(a)), float(y_haut(float(X_(a)), a)) + float(mm(h)), a); ar = c["a"][1]; hm = float(c["h"]) * 25.4; av = [(c["avant"][0][0] + .06, -2.0), (c["avant"][0][0] + .04, 2.5)] + [(a, 25.4 * h) for a, h in lisse([(a, h / 25.4) for a, h in c["avant"]])]; e = float(c["ep"]) / 2
    P = [p(a, h) for a, h in av] + [p(a, hm) for a in np.arange(-147.0, ar + 1, -4.4)] + [p(ar + .05, hm), p(ar, hm - 1.3), p(ar, -2.0)] + [p(a, -2.0) for a in np.arange(-174, av[0][0] - 2, 5.0)]; tr = [C.plat(np.array([p(a, h)])) + float(c["d_trou"]) / 2 * np.array(cercle(0, 0, 1, 16)) for a, h in c["trous"]]
    o = T.tole("AILE_CLOISON", C, C.plat(np.array(P)), tr, d0=-e, d1=e, biseau=.05, fin=PEINT, fin_dos=PEINT, bord=(90., 90.)); a0 = av[1][0]; q = np.radians(lin(-90, 90, 7)); f = lambda x_, a_: uv(x_, a_, "h"); a_ = np.r_[a0 - np.array([.35, .8, 1.6, 3.0]), lin(a0 - 5.2, ar + 1.2, 13), ar + .5, ar + .05, ar + .015, ar]; g = np.r_[np.full(19, e), e - .015, e - .05]      # le tour du pied : nez rond, flancs, coins rabattus comme ceux de la tole
    aa = np.r_[a0 - e + e * np.cos(q), a_, a_[::-1]]; pi = pied_cloison(f(np.r_[X_(a0) + e * np.sin(q), X_(a_) + g, X_(a_[::-1]) - g[::-1]], aa), a0 - aa); return [dict(p=o, nom="AILE_CLOISON", libelle="Cloison de décrochage, avec ses deux trous", ref="[M] F-HEGM, DGA 1372, plan d'usine", eclate=(0, 8, 0), atlas="W", densite=1.2), dict(p=pi, nom="AILE_CLOISON_PIED", libelle="Pied épaissi de la cloison et cordon de mastic", ref="[M] F-HEGM ; [E] nez et bout arrière", eclate=(0, 6, 0), atlas="W", ouvert=1)]


def taillee(nom, o, C, d, fin, biseau=.012, pied=-.004):
    """piece mince taillee dans les faces MEMES de la tole o (dont l'UV est la carte de la peau, en pouces), levees de d suivant la normale : la peau ne peut passer devant nulle part. C : contour convexe (u, v) ; biseau et chant tout autour, pas de dos"""
    C = T.direct(np.asarray(C, float)); Ci = T.decale(C, -biseau); me = o.data; w = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", w); w = w.reshape(-1, 2).astype(float); lv = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); X = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", X); X = X.reshape(-1, 3); X = np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1) / .0254; lo, hi = Ci.min(0), Ci.max(0); P, F = np.zeros((0, 5)), []
    for f in me.polygons:
        i = np.arange(f.loop_start, f.loop_start + f.loop_total); q = np.concatenate([w[i], X[lv[i]]], 1)
        if (q[:, :2].max(0) < lo).any() or (q[:, :2].min(0) > hi).any(): continue
        for a, b in zip(Ci, np.roll(Ci, -1, 0)):      # decoupe par chaque cote du contour
            s = (b[0] - a[0]) * (q[:, 1] - a[1]) - (b[1] - a[1]) * (q[:, 0] - a[0]); r = []
            for k in range(len(q)):
                l = (k + 1) % len(q)
                if s[k] >= 0: r.append(q[k])
                if (s[k] >= 0) != (s[l] >= 0): r.append(q[k] + s[k] / (s[k] - s[l]) * (q[l] - q[k]))
            q = np.array(r).reshape(-1, 5)
            if len(q) < 3: break
        if len(q) < 3: continue
        c = []
        for p in q:      # soude les points communs a deux faces
            e = np.abs(P[:, :2] - p[:2]).max(1) if len(P) else np.ones(1); k = int(e.argmin())
            if e[k] > 2e-4: P = np.concatenate([P, p[None]]); k = len(P) - 1
            if not c or (c[-1] != k and c[0] != k): c.append(k)
        if len(c) > 2: F.append(tuple(c))
    D = {}; ar = {(f[k], f[(k + 1) % len(f)]) for f in F for k in range(len(f))}; D = {a: b for a, b in ar if (b, a) not in ar}; L = [min(D)]
    while D[L[-1]] != L[0]: L.append(D[L[-1]])
    if len(L) != len(D): raise ValueError("%s : bord en plusieurs morceaux" % nom)
    N = PEAU.normale(P[:, :2]); n, k = len(P), len(L); c = P[L, :2]; E = c + T._dehors(c) * biseau; B = P[L, 2:] + PEAU.point(E) - PEAU.point(c); NE = PEAU.normale(E); W = PEAU.point(E + T._dehors(c) * .02) - PEAU.point(E); W = unite(W - (W * NE).sum(1, keepdims=True) * NE); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(c, -1, 0) - c, axis=1))]
    NC = [N[i] for f in F for i in f]; UV = [P[i, :2] for f in F for i in f]; F = list(F)
    for A, B0, NA, NB, z0, z1 in ((np.array(L), np.arange(k) + n, N[L], W, 0, biseau), (np.arange(k) + n, np.arange(k) + n + k, W, W, biseau, d - pied)):
        for i in range(k): l = (i + 1) % k; F.append((A[i], B0[i], B0[l], A[l])); NC += [NA[i], NB[i], NB[l], NA[l]]; UV += [(6000 + s[i], -z0), (6000 + s[i], -z1), (6000 + s[i + 1], -z1), (6000 + s[i + 1], -z0)]
    o = T._objet(nom, np.concatenate([P[:, 2:] + d * N, B + (d - biseau) * NE, B + pied * NE]), F, np.array(NC), np.array(UV), [fin] * len(F)); o["ouvert"] = 1; return o


def marche():
    """quadrilatere a coins presque vifs, colle au bord du boudin (.15 in) et au karman [M] F-WWRR, DGA 1372, F-HAHF ; taille dans les faces de l'extrados, .030 in au-dessus d'elles"""
    m = G.MARCHE; x0, x1 = m["x"][0] - .3, m["x"][1]; x = lin(x0, x1, 6); av = uv(x, G.BOUDIN_H(np.maximum(x, G.BOUDINS[0][0])) - .15, "h"); ar = uv(x[::-1], np.full(6, float(m["a"][1])), "h"); p = np.concatenate([av, ar]); r = np.zeros(12); r[[0, 5, 6, 11]] = .12
    return [dict(p=taillee("AILE_MARCHE", T.bpy.data.objects["AILE_EXTRADOS"], T.arrondi(p, r, .08), .030, "antiderapant"), nom="AILE_MARCHE", libelle="Bande antidérapante de l'emplanture gauche", ref="[M] F-WWRR, DGA 1372, TBM 960 Essential Guide", eclate=(0, 14, 0), atlas="W", cote="g", ouvert=1, niv=3)]


A_PF = -163.45                                         # bord avant du panneau fixe, au coin exterieur ; il recule de .15 in par pouce vers l'interieur
def panneau_fixe():
    """marche de 1 mm au bord du panneau fixe qui prolonge le logement du spoiler vers l'aileron : il recouvre la peau devant lui et du cote de l'aileron [M] DGA 1372, coin avant exterieur (199,5 ; -163,45) et bord avant (196,4 ; -163,9) a .3 in pres. La surepaisseur meurt vers l'interieur en 1,3 in avec les normales de la peau : seule la marche se voit"""
    Q = []; w = 1.3; xe = lambda a: float(x_dans(FIXE_E, a, "h")); xb = xe(A_PF)      # (x, a de la crete, hauteur, pied : dx, da, retour vers l'interieur : dx, da)
    for x, h in ((196.5, -.003), (196.85, .020), (197.4, .035), (198.1, .036)): Q.append((x, A_PF + .145 * (x - xb), h, 0, .07, 0, -w))
    Q.append((xb - .03, A_PF, .036, .03, .07, -w, -w))
    for a, h in ((-165.0, .036), (-166.0, .036), (plan_a(FIXE_E, G.AILERON_H, "h"), .036), (-167.7, .020), (-168.4, -.003)): Q.append((xe(a) - .03, a, h, .028, 0, -w, 0))
    Q = np.array(Q); n = len(Q); c = np.stack([uv(Q[:, 0] + Q[:, 3], Q[:, 1] + Q[:, 4], "h"), uv(Q[:, 0], Q[:, 1], "h"), uv(Q[:, 0] + Q[:, 5], Q[:, 1] + Q[:, 6], "h")]); V = np.stack([PEAU.point(q, z) for q, z in zip(c, (np.full(n, -.006), Q[:, 2], np.full(n, -.004)))]); N = np.stack([PEAU.normale(q) for q in c]); F, NC, UV = [], [], []
    for r in range(2):
        for i in range(n - 1):
            f = [(r, i), (r + 1, i), (r + 1, i + 1), (r, i + 1)]; m = np.cross(V[f[1]] - V[f[0]], V[f[3]] - V[f[0]]); f, m = (f, m) if m @ N[r, i] > 0 else (f[::-1], -m); F.append(tuple(a * n + b for a, b in f)); NC += [N[q] if r else m for q in f]; UV += [c[q] if r else (6100 + i + .5 * (q[1] - i), .1 * q[0]) for q in f]
    o = T._objet("AILE_PANNEAU_FIXE", V.reshape(-1, 3), F, np.array(NC), np.array(UV, float), [PEINT] * len(F)); o["ouvert"] = 1; return [dict(p=o, nom="AILE_PANNEAU_FIXE", libelle="Bord du panneau fixe entre le spoiler et l'aileron, qui recouvre la peau", ref="[M] DGA 1372 ; [E] hauteur de la marche", eclate=(0, 13, 0), atlas="W", ouvert=1, niv=2)]


def joints():
    """petit joint noir au ras du bord de la peau d'intrados, devant le nez du volet"""
    x = lin(plan_x(COUPE_I) + .1, plan_x(COUPE_E) - .1, 22); a = G.LEVRE_B(x); t = np.radians(lin(0, 360, 7)[:-1]); P = np.stack([np.stack([x, y_bas(x, a) + EPL + .055 + .06 * math.sin(q), a + .075 + .06 * math.cos(q)], 1) for q in t], 1); return [dict(p=boucle(P, "joint_noir"), nom="AILE_JOINT_LOGEMENT", libelle="Joint noir le long du bord de la peau d'intrados", ref="[P] fente sombre volets rentrés", eclate=(0, -2, 0), atlas="X", densite=.5, niv=2)]









def pieces():
    L = peaux() + bord_train() + levre_spoiler() + tole_peinte() + boudins() + logement() + doublures_basses() + nervures() + longeron() + joues_spoiler() + talon() + joint_karman() + paroi_racine() + cloison() + marche() + panneau_fixe() + joints()
    for d in L: d.setdefault("os_", "AILE")
    return L
