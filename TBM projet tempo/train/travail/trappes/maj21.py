# -*- coding: utf-8 -*-
"""maj21 : le cordon suit les facettes de la porte ; la vignette suit la pente du ventre."""
F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("def cordon(c):"); j=s.index("    Q, N = np.array(P).reshape(-1, 3), len(A)",i)
s=s[:i]+'''def cordon(c):
    """Cordon de mastic creme etale a la main au pied de la rampe basse : large et irregulier a l'avant de la porte gauche, simple filet a droite [P]."""
    A = [46.32, 46.65, 47.3, 48.2, 49.4, 51.0, 53.0, 55.4, 58.2, 61.6, 65.6, 70.5, 75.6, 80.2]; l = [.05, .17, .22, .24, .17, .21, .16, .19, .13, .15, .11, .12, .09, .03] if c > 0 else [.03, .08, .10, .08, .11, .08, .10, .07, .09, .07, .08, .06, .07, .03]; P = []
    R = [46.25, 46.92] + ([52.4, 56.5, 60.2, 62.6] if c > 0 else [51.0, 57.0]) + [66.44, 71.8, 78.4, 80.7]; g = [(xch(-a) - q[4], (q[2] - LEVRE) / (q[5] - q[4])) for a in R for q in (profil_porte(c, -a),)]          # files de la porte : le cordon se pose sur ses facettes
    for n, (a, w) in enumerate(zip(A, l)):
        u0, r = (float(np.interp(a, R, [q[k] for q in g])) for k in (0, 1)); m, w1 = .012 * (-1) ** n * (w > .1), w * .45; P += [[pt(c, u, v, -a) for u, v in ((u0 - w1, LEVRE + r * w1 + .008), (u0 + .05 * w + m, LEVRE + .10 * w + .024), (u0 + w * .8 + m, LEVRE + .005), (u0, LEVRE - .03))]]
'''+s[j:]
i=s.index("def _decor():"); j=s.index("DECORS = [_decor()]")
s=s[:i]+'''def _decor():
    a, u = -48.50, 3.07; O = ouvre(-1); p = (K.y_ventre(a + .5) - K.y_ventre(a - .5)); o = K._pt(O, pt(-1, u, profil_porte(-1, a)[2], a)); n, x = O[:3, :3] @ norme(np.array([0, 1.0, -p])), O[:3, :3] @ norme(np.array([0, -p, -1.0]))
    return dict(nom="placard_remorquage", sur="TRAPPE_PORTE_D", o=tuple(float(q) for q in o), n=tuple(float(q) for q in n), x=tuple(float(q) for q in x), l=2.75, h=2.05, forme="rect", libelle="Consigne de remorquage : ne pas braquer la roue de plus de 28 degrés", ref="[O] [P]")


'''+s[j:]
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
