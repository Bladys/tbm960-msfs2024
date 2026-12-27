# -*- coding: utf-8 -*-
"""maj20 : section reprise sur l'ajustement commun camera + portes + vignette de rapport connu (m_tout) ; cordon de mastic au pied de la rampe basse ; vignette a sa place."""
import shutil
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/"; F=S+"pieces_train_trappes.py"; shutil.copy(F,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes/anciens/pieces_v12.py"); shutil.copy(S+"dessins_train_trappes.py","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes/anciens/dessins_v1.py")
s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i,j=s.index("def profil_porte(c, a):"),s.index("def porte(c):")
s=s[:i]+'''def profil_porte(c, a):
    """Section de l'interieur a l'abscisse a : pied et arete de la rampe cote charniere (u), hauteur du plateau, hauteur pres de la ferrure, puis distance AU MILIEU de l'avion du pied et de l'arete de la rampe du bord libre.
    Releve d'un seul ajustement sur les deux portes du 960, angles d'ouverture inconnus et vignette de remorquage pour mire : plateau a 0,72, levre large de 1,0 devant, arete qui s'ecarte du bord vers l'arriere [P] ; derriere le pli, l'arete revient a 1,1 du bord [V]."""
    t = min(max((-a - 66.68) / .82, 0.0), max((71.8 + a) / .82, 0.0), 1.0); s = t * t * (3 - 2 * t); r0 = 1.76 if a > -69 else 1.95; f1, r1 = 1.15 - .18 * s, r0 - (r0 - 1.16) * s          # le plateau avance vers la charniere au droit de la ferrure, par un bord en S [V]
    i = lambda X, Y: float(np.interp(-a, X, Y)); h = i(*CREUX_PHARE) if c > 0 else .72; hf = h + (max(h, K.BIELLE_PORTE[c]["v"] - .72) - h) * s      # le relief sous la ferrure depend de la hauteur de l'accroche dans les cotes communes
    return f1, r1, h, float(hf), i([46.1, 53.0, 63.0, 71.0], [1.06, .93, .86, .69]), i([46.9, 51.0, 57.0, 63.0, -PLI, 82.45], [1.47, 1.45, 1.57, 1.70, 1.74, 1.10])


'''+s[j:]
ech("CREUX = .088 ","CREUX = .115 ")
i=s.index("CREUX_PHARE = "); j=s.index("\n",i)
s=s[:i]+"CREUX_PHARE = [52.4, 56.5, 60.2, 62.6, 66.4], [.72, .585, .585, .645, .72]      # trappe gauche : le phare rentre passe a 0,63 de la peau (module phare), le plateau s'y abaisse en pente douce ; la photo ne montre pas ce creux"+s[j:]
ech('(b(.92), .21, None, 0, 1), (b(1.03), .21, None, .055, 1), (b(1.62), .21, None, .968, 1), (b(1.68), .21, None, 1, 1)','(b(1.08), .21, None, 0, 1), (b(1.20), .21, None, .055, 1), (b(1.80), .21, None, .968, 1), (b(1.87), .21, None, 1, 1)')
ech('((-48.85, -51.6, -56.4, -60.3, -62.6) if c > 0 else (-51.0, -57.0))','((-52.4, -56.5, -60.2, -62.6) if c > 0 else (-51.0, -57.0))')
ech('[51.65, 62.65, 71.85, 80.75] if c > 0','[52.45, 62.65, 71.85, 80.75] if c > 0')
ech('q(.59, z) * lim(1.62 - (A0 - a), .59)','q(.60, z) * lim(1.80 - (A0 - a), .60)')
# cordon de mastic
ech('''# ------------------------------------------------------------------ quincaillerie
def vis(''','''def cordon(c):
    """Cordon de mastic creme etale a la main au pied de la rampe basse : large et irregulier a l'avant de la porte gauche, simple filet a droite [P]."""
    A = [46.2, 46.6, 47.3, 48.2, 49.4, 51.0, 53.0, 55.4, 58.2, 61.6, 65.6, 70.5, 75.6, 80.2]; l = [.05, .17, .22, .24, .17, .21, .16, .19, .13, .15, .11, .12, .09, .03] if c > 0 else [.03, .08, .10, .08, .11, .08, .10, .07, .09, .07, .08, .06, .07, .03]; P = []
    for n, (a, w) in enumerate(zip(A, l)):
        q = profil_porte(c, -a); u0 = xch(-a) - q[4]; r = (q[2] - LEVRE) / (q[5] - q[4]); m, w1 = .012 * (-1) ** n * (w > .1), w * .45; P += [[pt(c, u, v, -a) for u, v in ((u0 - w1, LEVRE + r * w1 + .006), (u0 + .05 * w + m, LEVRE + .10 * w + .022), (u0 + w * .8 + m, LEVRE + .004), (u0, LEVRE - .03))]]
    Q, N = np.array(P).reshape(-1, 3), len(A); F = [(4 * i + k, 4 * i + (k + 1) % 4, 4 * i + 4 + (k + 1) % 4, 4 * i + 4 + k) for i in range(N - 1) for k in range(4)] + [(3, 2, 1, 0), tuple(4 * N - 4 + k for k in range(4))]
    vol = sum(np.dot(Q[f[0]], np.cross(Q[f[i]], Q[f[i + 1]])) for f in F for i in range(1, len(f) - 1)); F = F if vol > 0 else [f[::-1] for f in F]; s = np.cumsum([0] + [math.dist(P[i][1], P[i + 1][1]) for i in range(N - 1)]); y = [0, .1, .25, .4, .55]
    UV = [[(9000 + s[i], y[k]), (9000 + s[i], y[k + 1]), (9000 + s[i + 1], y[k + 1]), (9000 + s[i + 1], y[k])] for i in range(N - 1) for k in range(4)] + [[(9050, 0), (9050.1, 0), (9050.1, .1), (9050, .1)], [(9051, 0), (9051.1, 0), (9051.1, .1), (9051, .1)]]
    return lisse(Piece().ajoute(Q, F, UV if vol > 0 else [q[::-1] for q in UV], "mastic_creme").T(ouvre(c)), 60)


# ------------------------------------------------------------------ quincaillerie
def vis(''')
ech('''        met(lames(c), "LAMES_" + n,''','''        met(cordon(c), "MASTIC_" + n, "PORTE_" + n, "Cordon de mastic crème au pied de la rampe de la trappe %s" % cote, "[P]", (6 * c, -4, 0), 5)
        met(lames(c), "LAMES_" + n,''')
ech('a, u = -48.575, 3.37;','a, u = -48.62, 3.07;'); ech('l=2.55, h=1.90','l=2.75, h=2.05')
open(F,"w",encoding="utf-8").write(s)
d=open(S+"dessins_train_trappes.py",encoding="utf-8").read()
def ed(a,b):
    global d
    assert d.count(a)==1,(d.count(a),a[:80]); d=d.replace(a,b)
ed("L, H, PPP = 2.55, 1.90, 300","L, H, PPP = 2.75, 2.05, 300")
ed('f = police("arial.ttf", 68)','f = police("arial.ttf", 65)                                            # texte cale a gauche sur la vignette posee, centre sur le dessin du manuel [P]')
ed('d.text(p(920, y), t, font=f, fill=NOIR, anchor="mm", stroke_width=e(2.2))','d.text(p(612, y), t, font=f, fill=NOIR, anchor="lm", stroke_width=e(2.2))')
open(S+"dessins_train_trappes.py","w",encoding="utf-8").write(d); print("ecrit",len(s),len(d))
