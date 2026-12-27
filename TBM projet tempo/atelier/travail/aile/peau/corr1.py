import re
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:80]); s = s.replace(a, b)
# 1. bords d'aileron : pas fin pres du bout d'aile, ou la longueur de section varie vite
rem('def contour_extrados():\n', '''def bord_bout(f, face, xq, x1):
    """bord d'aileron depuis le bout d'aile (xq) : pas fin la ou la longueur des sections varie vite, sinon une corde dans la carte s'ecarte de .7 in du trait"""
    return np.concatenate([bord_ligne(f, face, xq, 230.0, .6), bord_ligne(f, face, 230.0, x1, 4.0)[1:]])


def contour_extrados():
''')
rem('bord_ligne(G.AILERON_H, "h", xq, x1, 4.0)[1:]', 'bord_bout(G.AILERON_H, "h", xq, x1)[1:]')
rem('bord_ligne(G.AILERON_B0, "b", xq, float(x_dans(FIXE_E, a0)), 4.0)[1:]', 'bord_bout(G.AILERON_B0, "b", xq, float(x_dans(FIXE_E, a0)))[1:]')
# 2. bout du boudin devant et derriere la nacelle du radar
rem('RADAR_G = (170.1, 185.0); ENTAILLE', 'RADAR_G = (float(G.RADAR["collier"][0]) - 1.1, max(183.77, float(G.RADAR["collier"][1]) + (.82 if G.RADAR["collier"][1] < 183.5 else .20))); ENTAILLE')
rem('ENTAILLE = (G.PALETTE_D["x"] - 1.45, G.PALETTE_D["x"] + 1.45)\n', 'ENTAILLE = (G.PALETTE_D["x"] - 1.45, G.PALETTE_D["x"] + 1.45)      # RADAR_G [M] F-HEGM : bout du boudin exterieur droit, a coins vifs, .82 in devant le pied du collier ; il suit la cote commune du collier\n')
rem('X = np.r_[x0, x0 + .05, x0 + .3, lin(x0 + 1.0, x1 - 1.0, max(3, int((x1 - x0) / pas) + 1)), x1 - .3, x1 - .05, x1]', 'X = np.r_[x0, x0 + .05, x0 + .70, x0 + .84, lin(x0 + 2.0, x1 - 2.0, max(3, int((x1 - x0) / pas) + 1)), x1 - .84, x1 - .70, x1 - .05, x1]')
rem('[0, .05, .3], [.010, .024, .038])[:, None])', '[0, .05, .70, .84], [.010, .019, .019, .038])[:, None])')
rem('boudin(b2[0] + j, RADAR_G[0], None, (.35, .35))', 'boudin(b2[0] + j, RADAR_G[0])'); rem('boudin(RADAR_G[1], b3[1] - j, (.35, .35), None)', 'boudin(RADAR_G[1], b3[1] - j)')
# 3. vis du bord bas : phase mesuree par troncon
rem('H, B = np.asarray(G.VIS_BOUDIN_H, float), np.asarray(G.VIS_BOUDIN_B, float); ', 'H = np.asarray(G.VIS_BOUDIN_H, float); B0 = np.asarray(G.VIS_BOUDIN_B, float); p = float(B0[1] - B0[0]); B = np.r_[B0[B0 < 110.2], PHASE_B[0] + p * np.arange(-8, 9), PHASE_B[1] + p * np.arange(-3, 13)]; ')
rem('np.r_[g(B, 110.2, 169.6), g(B, 185.5, 230.3)]', 'np.r_[g(B, 110.2, 169.6), g(B, 185.4, 230.3)]')
rem('def vis_boudin():\n', 'PHASE_B = (139.97, 185.72)                             # une vis du bord bas des troncons 2 et 3 [M] F-HEGM (camera calee sur 13 vis hautes, ecart .06 in) ; pas commun VIS_BOUDIN_B\n\n\ndef vis_boudin():\n')
# 5. marche : quadrilatere a coins vifs, colle au bord du boudin et au karman
i = s.index('def marche():\n'); k = s.index('def joints():\n'); s = s[:i] + '''def marche():
    """quadrilatere a coins presque vifs, colle au bord du boudin (.15 in) et au karman [M] F-WWRR, DGA 1372, F-HAHF"""
    m = G.MARCHE; x0, x1 = m["x"][0] - .3, m["x"][1]; x = lin(x0, x1, 6); av = uv(x, G.BOUDIN_H(np.maximum(x, G.BOUDINS[0][0])) - .15, "h"); ar = uv(x[::-1], np.full(6, float(m["a"][1])), "h"); p = np.concatenate([av, ar]); r = np.zeros(12); r[[0, 5, 6, 11]] = .12
    return [dict(p=T.tole("AILE_MARCHE", PEAU, T.arrondi(p, r, .08), d0=-.004, d1=.028, biseau=.010, maille=(2.4, 2.1), bord=(2.4, 2.1), fin="antiderapant", dos=False), nom="AILE_MARCHE", libelle="Bande antidérapante de l'emplanture gauche", ref="[M] F-WWRR, DGA 1372, TBM 960 Essential Guide", eclate=(0, 14, 0), atlas="W", cote="g", ouvert=1, niv=3)]


''' + s[k:]
# 4. cloison : nez lisse
rem('def cloison():\n', '''def lisse(P, k=2):
    """ligne passant par les points P, k segments par intervalle (Hermite, tangentes par differences)"""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; d = np.gradient(P, s, axis=0); R = [P[0]]
    for i in range(len(P) - 1):
        h = s[i + 1] - s[i]
        for t in np.arange(1, k + 1) / k: R.append((2 * t ** 3 - 3 * t ** 2 + 1) * P[i] + (t ** 3 - 2 * t ** 2 + t) * h * d[i] + (3 * t ** 2 - 2 * t ** 3) * P[i + 1] + (t ** 3 - t ** 2) * h * d[i + 1])
    return np.array(R)


def cloison():
''')
rem('(c["avant"][0][0] + .04, 2.5)] + list(c["avant"]); e =', '(c["avant"][0][0] + .04, 2.5)] + [(a, 25.4 * h) for a, h in lisse([(a, h / 25.4) for a, h in c["avant"]])]; e =')
# 6. filet du panneau arriere d'extrados
rem('LIGNES = [', '''def _filet():
    """filet clair de l'extrados, dans le prolongement du bord avant du spoiler jusqu'au plan de bout du volet, puis le long de ce plan jusqu'au joint de l'aileron [M] DGA 1372"""
    x, a = G.ouverture_spoiler()[5]; a1 = float(a) + .33; xp = float(x_dans(FIXE_E, a1, "h")); a2 = plan_a(FIXE_E, G.AILERON_H, "h") + .06; return [dict(genre="joint", largeur=.02, P=_seg(y_haut, float(x) + .1, a1, xp, a1)), dict(genre="joint", largeur=.02, P=_seg(y_haut, xp, a1, float(x_dans(FIXE_E, a2, "h")), a2))]


LIGNES = _filet() + [''')
open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
