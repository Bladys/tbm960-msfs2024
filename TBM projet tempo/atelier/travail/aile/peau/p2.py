import sys, re
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
r("return (.175 * (y_haut(q, a) - y_bas(q, a))).reshape(x.shape)", "return (.22 * (y_haut(q, a) - y_bas(q, a))).reshape(x.shape)")
r('''    """abscisses a (n, NC) des colonnes du panneau, de la levre au longeron, et leurs g"""
    x = np.asarray(x, float); a0, a1, al = G.LEVRE(x), G.LEVRE_B(x), G.LONGERON_AR(x) - .01;''', '''    """abscisses a (n, NC) des colonnes du panneau, de la levre au longeron (sous le spoiler il s'arrete au bord avant de l'ouverture : la commande passe devant), et leurs g"""
    x = np.asarray(x, float); a0, a1, al = G.LEVRE(x), G.LEVRE_B(x), np.where(x < 146.7, G.LONGERON_AR(x) - .01, G.SPOILER_AV(x) + .35);''')
i = s.index("# ================================================================== logement du spoiler : fond visible"); j = s.index("# ================================================================== 7. TALON ET PAROI")
s = s[:i] + '''# ================================================================== logement du spoiler : ses deux bouts (le fond est le dos du panneau du logement du volet ; raidisseur rivete, nervure du milieu et chapes : module gauchissement)
def joues_spoiler():
    R = []
    for nom, x_, d, l in (("AILE_JOUE_SPOILER_I", 148.52, 1, "Bout intérieur du logement du spoiler"), ("AILE_JOUE_SPOILER_E", 196.46, -1, "Bout extérieur du logement du spoiler")):
        a = lin(float(G.SPOILER_AV(x_)) + .30, float(G.SPOILER_AR(x_)) - .75, 8); C = T.CartePlane((x_, 0, 0), (0, 0, -d), (0, 1, 0)); g = (a - float(G.LEVRE(x_))) / float(G.LEVRE_B(x_) - G.LEVRE(x_)); X = np.full(8, x_); h = y_haut(X, a); bas = h - (profondeur(X, g, 1.0 if d < 0 else 0.0) - .079) - .03
        R.append(dict(p=T.tole(nom, C, C.plat(np.concatenate([np.stack([X, h - .06, a], 1), np.stack([X, bas, a], 1)[::-1]])), d0=-.06, fin=BLANC, fin_dos=BLANC, biseau=.012), nom=nom, libelle=l, ref="[C] N101NX", eclate=(0, 5, 3), atlas="X", densite=.6, niv=2))
    return R


''' + s[j:]
r("fond_spoiler() + ", "joues_spoiler() + ")
r('''    R.append(dict(p=ouverte(somme(Q)), nom="AILE_DOUBLURE_HAUTE"''', '''    for k, (x0, x1, da) in enumerate(((147.0, 158.2, .20), (158.2, 160.4, .95), (160.4, 197.3, .20))):      # devant l'ouverture du spoiler, jusqu'au longeron
        x = lin(x0, x1, 2 + int((x1 - x0) / 13)); a = np.stack([G.SPOILER_AV(x) + da, .5 * (G.SPOILER_AV(x) + da + G.LONGERON_AR(x)), G.LONGERON_AR(x)], -1); Xg = np.repeat(x[:, None], 3, 1); Q.append(nappe(np.stack([Xg, y_haut(Xg.ravel(), a.ravel()).reshape(Xg.shape) - DB, a], -1), BLANC, 800 + 20 * k, vers=(0, -1, 0)))
    R.append(dict(p=ouverte(somme(Q)), nom="AILE_DOUBLURE_HAUTE"''')
open(f, "w", encoding="utf-8", newline="\n").write(s)
