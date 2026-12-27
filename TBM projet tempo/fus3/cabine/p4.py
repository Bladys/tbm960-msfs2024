# -*- coding: utf-8 -*-
import sys
S_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src/"
A=S_+"pieces_fus_cabine.py"
t=open(A,encoding="utf-8",newline="").read(); n0=len(t)
def r(a,b,k=1):
    global t
    c=t.count(a)
    if c!=k: print("ECHEC",c,repr(a[:110])); sys.exit(1)
    t=t.replace(a,b)
# coussin : une section de plus au creux, nez moins fuyant, bas du flanc le long du bord de la flasque
r("(-8.0, -3.62, 0, 2.0, 1), (-4.6, -2.85, 0, 1.88, 1), (-1.6, -2.08, 0, 1.72, 1)","(-8.0, -3.62, 0, 2.0, 1), (-6.4, -3.26, 0, 1.95, 1), (-4.6, -2.85, 0, 1.88, 1), (-1.6, -2.08, 0, 1.72, 1)")
r("(9.62, -1.5, 0, .23, .983), (9.80, -2.7, 0, .20, .975), (9.84, -3.9, 0, .17, .965), (9.70, -5.0, 0, .12, .955), (9.30, -5.95, 0, .08, .945), (8.68, -6.68, 0, .05, .93), (7.92, -7.14, 0, .03, .915), (7.10, -7.16, 0, .01, .89)]",
  "(9.62, -1.5, 0, .23, .986), (9.80, -2.7, 0, .20, .982), (9.84, -3.9, 0, .17, .978), (9.70, -5.0, 0, .12, .974), (9.30, -5.95, 0, .08, .97), (8.68, -6.68, 0, .05, .965), (7.92, -7.14, 0, .03, .958), (7.10, -7.16, 0, .01, .945)]")
r("DESSOUS_P = [(-11.4, -5.6), (-9.4, -6.02), (-8.4, -6.68), (-7.4, -7.02), (-6.3, -7.10), (-3.85, -6.72), (-.2, -6.13), (2.2, -5.72), (4.5, -5.36), (5.4, -5.33)]",
  "DESSOUS_P = [(-11.4, -5.6), (-9.4, -6.03), (-8.0, -7.0), (-7.4, -7.18), (-6.3, -7.18), (-3.85, -6.78), (-.2, -6.18), (2.2, -5.78), (4.5, -5.40), (5.4, -5.38)]")
r("    L = []\n    for k, (q, y, g, b, rond) in enumerate(ch or CH_ASSISE):\n        q = q * long; j_ = max(0, k - 10); I = np.array([min(q, 5.4 * long) - .04 * j_, (yb if np.isscalar(yb) else float(ipl(min(q, 5.4 * long), yb))) + .03 * j_]);",
  "    L = []; j0 = next(k for k, s in enumerate(ch or CH_ASSISE) if s[0] > 5.4) - 1; dI = (.1, -.082) if flanc else (-.04, .03)          # dI : pas du bas des sections sous le nez\n    for k, (q, y, g, b, rond) in enumerate(ch or CH_ASSISE):\n        q = q * long; j_ = max(0, k - j0); I = np.array([min(q, 5.4 * long) + dI[0] * j_, (yb if np.isscalar(yb) else float(ipl(min(q, 5.4 * long), yb))) + dI[1] * j_]);")
r("s = _devant(.45 * A[17] + .55 * A[18])","s = _devant(.45 * A[18] + .55 * A[19])")
# arche : la levre arriere garde sa place contre la paroi de soute
r("p.v[:, 1] += np.where(p.v[:, 1] > 20, .45 * t * t * (3 - 2 * t), 0); return lisse(p, 40)          # le haut de l'arche monte de ,45 avec le panneau qu'elle borde",
  "p.v[:, 1] += np.where(p.v[:, 1] > 20, .45 * t * t * (3 - 2 * t) * np.clip((p.v[:, 2] + 242.3) / 2.0, 0, 1), 0); return lisse(p, 40)          # le haut de l'arche monte de ,45 avec le panneau qu'elle borde ; sa levre arriere garde sa place contre la paroi de soute")
# soute : plus de points en haut ; bas a la hauteur voulue a la profondeur de la paroi ; bord avant derriere le retour des murs bas
r("T_SOUTE = np.array([1, .905, .81, .715, .62, .525, .435, .35, .22, .11]);","T_SOUTE = np.array([1, .905, .81, .715, .62, .525, .435, .35, .22, .165, .11, .055]);")
r("F_SOUTE = [(1, -241.1), (6.5, -239.8),","F_SOUTE = [(-1, -243.95), (1, -241.1), (6.5, -239.8),")
r("n = len(T_SOUTE); b = np.full(n, a); d = np.full(n, -2.3); th = float(S.theta_y(Y_SOUTE, a, 1)) * T_SOUTE",
  "n = len(T_SOUTE); b = np.full(n, a); d = np.full(n, -2.3); ys = np.linspace(-13.0, -6.0, 15); tb = np.asarray(S.theta_y(ys, np.full(15, a), 1)); th = float(np.interp(Y_SOUTE, np.asarray(S.point(tb, np.full(15, a), -2.3))[:, 1], tb)) * T_SOUTE          # Y_SOUTE est atteint au nu de la paroi, pas sur la peau")
r("np.where(P[:, 1] > 9.5, -242.3, a)) if a > -242 else a,","np.where(P[:, 1] > 9.5, -242.3, ipl(P[:, 1], [(-1, -243.95), (2, a)]))) if a > -242 else a,")
r("w = lambda a: _peau_x(YP + 6.8, a, 1, -2.0); A = [244.0,","w = lambda a: _peau_x(YP + 5.8, a, 1, -2.0); A = [244.0,")
open(A,"w",encoding="utf-8",newline="").write(t); print("ok",n0,len(t))
