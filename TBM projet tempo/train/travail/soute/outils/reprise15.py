p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
i=s.index("def _ouverture():"); j=s.index("OUV_G, OUV_D = _ouverture()")
s=s[:i]+'''def _ouverture():
    """Bord de l'ouverture, a gauche (du haut vers le bas) puis a droite (du bas vers le haut) : K.DECOUPE_CLOISON et 0,02 de jeu. En bas il s'elargit de 0,2 pour les cornieres de charniere ;
    le cran de droite est releve de 0,28 et ecarte de 0,14 : le corps du verin rentre y passe. A gauche, tout contour de K convient ; a droite, six points."""
    g, d = ([(x, y) for x, y in K.DECOUPE_CLOISON if c * x > 0] for c in (1, -1)); xb = g[-1][0] + .02; G = []
    for x, y in g[:-1]:
        q = (x + .02, min(y + .02, Y_HAUT)); G += [] if G and G[-1] == q else [q]
    _, b, c, e, f, h = d; D = [(b[0] - .02, b[1] + .02), (c[0] - .14, c[1] + .02), (e[0] - .14, e[1] + .28), (f[0] - .02, f[1] + .28), (h[0] - .02, Y_HAUT)]
    return G + [(xb, -23.55), (xb + .20, -23.55), (xb + .20, None)], [(-xb - .20, None), (-xb - .20, -23.55), (-xb, -23.55)] + D


'''+s[j:]
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
