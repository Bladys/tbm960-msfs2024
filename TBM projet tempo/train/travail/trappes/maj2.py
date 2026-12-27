# -*- coding: utf-8 -*-
import re, io
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"
s=io.open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def fonction(nom,texte):
    global s
    m=re.search(r"^def %s\(.*?(?=^(?:def |# -----|[A-Z_]+\b.* = ))"%nom,s,re.S|re.M); assert m,nom; s=s[:m.start()]+texte.strip("\n")+"\n\n\n"+s[m.end():]

# voile : sens des faces verifie par le volume
ech('    return Piece().ajoute(Q.reshape(-1, 3), F, UV, [fin] * (len(F) - 2) + [fin_bouts or fin] * 2)',
'''    P = Q.reshape(-1, 3); vol = sum(np.dot(P[f[0]], np.cross(P[f[i]], P[f[i + 1]])) for f in F for i in range(1, len(f) - 1))
    if vol < 0: F, UV = [f[::-1] for f in F], [q[::-1] for q in UV]
    return Piece().ajoute(P, F, UV, [fin] * (len(F) - 2) + [fin_bouts or fin] * 2)''')
fonction("levier",'''
def paroi(ext, inte, libre, socle, fond=None, b=.05, fin=BLANC):
    """Paroi venue de matiere avec une plaque : files de points exterieurs et interieurs (dy, da), abscisse du bord libre a chaque file ; socle : abscisse de la face interieure de la plaque ; fond : dos de la paroi quand elle borde la plaque (sinon elle est posee dessus, avec un conge de chaque cote)."""
    s = 1 if libre[0] > socle else -1; S_ = []
    for o, i, x in zip(np.array(ext, float), np.array(inte, float), libre):
        e = np.linalg.norm(i - o); w = (i - o) / e; h = abs(x - socle); c, g = min(.02, .3 * h), min(b, .45 * h); q = [(o, x - s * c), (o + w * c, x), (i - w * c, x), (i, x - s * c), (i, socle + s * g), (i + w * g, socle - s * .015)]
        q += [(o - w * g, socle - s * .015), (o, socle + s * g)] if fond is None else [(o + w * .6 * e, fond), (o + w * .02, fond), (o, fond + s * .02)]; S_.append([(*p, z) for p, z in q])
    return voile(S_, fin)


def levier():
    """Levier droit : boitier triangulaire, creux ouvert vers la gauche ou l'on voit l'ecrou du manchon, oeil au bout."""
    x0, x1, xw = X_LEV - .06, -.85, X_LEV + .06; sn = (.47 - .31) / RL; cs = math.sqrt(1 - sn * sn); e = .09; t = (-.10, -.50, -1.4, -2.4, -3.25, -RL - .014)
    ext = [(p, (.47 + sn * p) / cs) for p in t]; inte = [(p + sn * e, q - cs * e) for p, q in ext]; a0 = math.degrees(math.acos(-sn)); A = np.linspace(a0, 360 - a0, 9)[1:-1]
    ext += [(-RL + .31 * math.cos(math.radians(a)), .31 * math.sin(math.radians(a))) for a in A]; inte += [(-RL + .22 * math.cos(math.radians(a)), .22 * math.sin(math.radians(a))) for a in A]; ext += [(p, -q) for p, q in ext[5::-1]]; inte += [(p, -q) for p, q in inte[5::-1]]
    libre = [float(np.interp(-p, [.50, 3.25], [x1, xw + .035])) for p, q in ext]
    f = bloc(enveloppe([(0, 0, .44), (-RL, 0, .28)], 14), x0, xw, c=.02, bas=.02, trous=[cercle(-RL, 0, .125, 9)], fin="train_blanc") + paroi(ext, inte, libre, xw, x0 + .012, .06, "train_blanc")
    return lisse((f + revolution([(x0, 0), (x0, .475), (x0 + .025, .50), (x1 - .025, .50), (x1, .475), (x1, 0)], 28, "train_blanc")).T(M_ARBRE), 40)
''')
fonction("came",'''
def came():
    """Bras de came : canal en U ouvert en bas ou entre le galet de la jambe ; sa joue avant suit le lieu du galet, le galet la pousse et ferme les portes. Plaque pleine a gauche, joues echancrees a droite, poche avec son ecrou dore [C]."""
    y, av, ar = piste(); x1, xm = X_CAM + .05, X_CAM - .06; lim = lambda Q, p, b: float(np.interp(-min(max(p, b), -1.35), -y, Q)); e1, e2, e3 = .13, .11, .12
    fa = lambda p: lim(av, p, -4.55) + .004 + max(0.0, -4.55 - p) * .07; fr = lambda p: lim(ar, p, -4.45) - .05                                 # faces interieures des joues avant et arriere
    D = fa(0) + e1; c = np.array([-.60, D - .03]); L = float(np.linalg.norm(c)); u = c / L; b = math.asin(.47 / L); n = np.array([u[1], -u[0]]) * math.cos(b) + u * math.sin(b); h = lambda da, e: (float(((.5 - e) - n[1] * da) / n[0]), da)      # aile superieure tangente au manchon
    # aile superieure echancree, coin, puis joue avant : une seule bande qui borde la plaque
    q = [.12, .93, .97, 1.06, 1.22, 1.42, 1.62, 1.78, 1.87, 1.91, 2.7]; ext, inte = [h(d, 0) for d in q], [h(d, e3) for d in q]; libre = [1.60, 1.60] + [1.44 + math.sqrt(.46 ** 2 - (d - 1.42) ** 2) for d in q[2:9]] + [1.47, 1.47]
    ext += [h(D - .09, 0), (h(D, 0)[0] - .09, D)]; inte += [h(D - e1 - .03, e3), (h(D - e1, e3)[0] - .03, D - e1)]; libre += [1.47, 1.47]
    q = [-1.1, -1.6, -2.1, -2.48, -2.58, -2.70, -2.82, -2.94, -3.25, -3.6, -3.95, -4.25, -4.55, -4.80, -5.15]; ext += [(p, fa(p) + e1) for p in q]; inte += [(p, fa(p)) for p in q]; libre += list(np.interp([-p for p in q], [2.48, 2.58, 2.70, 2.82, 2.94, 4.80, 5.15], [1.47, 1.51, 1.625, 1.74, 1.78, 1.78, 2.13]))
    f = paroi(ext, inte, libre, xm, x1 - .012, .07, BRUNI)
    q = [h(fr(0), e3 - .04)[0], -1.0, -1.93, -1.99, -2.07, -2.18, -3.0, -3.7, -4.2, -4.45]; f = f + paroi([(p, fr(p) - e2) for p in q], [(p, fr(p)) for p in q], [1.50, 1.50, 1.50, 1.60, 1.76, 1.81, 1.81, 1.81, 1.81, 2.06], xm, None, .07, BRUNI)
    a, z = np.array([-.36, .24]), np.array([-3.36, fr(-3.36) - e2 / 2]); w = norme(np.array([z[1] - a[1], a[0] - z[0], 0]))[:2] * .05; f = f + paroi([a + w, z + w], [a - w, z - w], [2.05, 2.05], xm, None, .06, BRUNI)               # nervure entre le manchon et la joue arriere
    bord = [h(.10, .03), h(D - .10, .03), (h(D, 0)[0] - .10, D - .03)] + [(p, fa(p) + e1 - .03) for p in (-1.6, -2.1, -2.5, -2.9, -3.25, -3.6, -3.95, -4.25, -4.55, -5.13)] + [(-5.05, 3.0)] + cercle(-RL, 0, .37, 6, 201, 268) + cercle(0, 0, .5, 9, 268, 360 + math.degrees(math.atan2(n[1], n[0])) - 4)
    f = f + bloc(bord, xm, x1, c=.02, bas=.02, trous=[cercle(-RL, 0, .125, 9)], fin=BRUNI) + revolution([(1.62, 0), (1.62, .475), (1.645, .50), (xm + .03, .50), (xm + .03, 0)], 28, "train_blanc")
    return lisse(f.T(M_ARBRE), 40)
''')
io.open(F,"w",encoding="utf-8",newline="\n").write(s); print("ecrit",len(s))
