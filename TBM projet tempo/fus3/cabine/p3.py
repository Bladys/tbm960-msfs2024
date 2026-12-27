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
# nez du coussin : plus lisse ; flanc sans pincement
r("(9.62, -1.5, 0, .23, .983), (9.80, -2.7, 0, .20, .975), (9.80, -4.1, 0, .16, .965), (9.52, -5.4, 0, .10, .95), (8.85, -6.45, 0, .05, .93), (7.85, -7.10, 0, .02, .90)]",
  "(9.62, -1.5, 0, .23, .983), (9.80, -2.7, 0, .20, .975), (9.84, -3.9, 0, .17, .965), (9.70, -5.0, 0, .12, .955), (9.30, -5.95, 0, .08, .945), (8.68, -6.68, 0, .05, .93), (7.92, -7.14, 0, .03, .915), (7.10, -7.16, 0, .01, .89)]")
r("nez descendu a 7,1 in sous le panneau","nez descendu a 7,2 in sous le panneau")
r("(-9.4, -6.05), (-8.4, -6.66), (-7.4, -7.0), (-6.3, -7.03), (-3.85, -6.66), (-.2, -6.10), (2.2, -5.68), (4.5, -5.32), (5.4, -5.30)]","(-9.4, -6.02), (-8.4, -6.68), (-7.4, -7.02), (-6.3, -7.10), (-3.85, -6.72), (-.2, -6.13), (2.2, -5.72), (4.5, -5.36), (5.4, -5.33)]")
r("L.append(S_[0] + [(0.0, *(c - d * l))] + S_[1][:0:-1])","""if j_ and flanc: S_ = [[(x + sg * (1 - rond) * float(doux(min(q, 9.0), tb)) * (-(np.array([y_, z_]) - c) @ d / l), y_, z_) if i > 15 else (x, y_, z_) for i, (x, y_, z_) in enumerate(s_)] for s_, sg, tb in zip(S_, (1, -1), (ext, int_))]          # sous le nez, le bas du flanc reste d'aplomb : pas de pli en eventail
        L.append(S_[0] + [(0.0, *(c - d * l))] + S_[1][:0:-1])""")
# flasque : creux plus ouvert, tole grise
r("[.9, 0, 2.6, .45, .45, .6, .6, .15], 16)","[.9, 0, 3.4, .45, .45, .6, .6, .15], 16)")
r('p += X.bloc(c if f > 0 else s, xe, xe + .15, .045, "alu_brosse").T(MQ) + X.bloc(c if f < 0 else s, xi - .15, xi, .02, "alu_brosse", bas=.045).T(MQ)','p += X.bloc(c if f > 0 else s, xe, xe + .15, .045, "plaque_grise").T(MQ) + X.bloc(c if f < 0 else s, xi - .15, xi, .02, "plaque_grise", bas=.045).T(MQ)')
# hublots : trou de la garniture donne par le voisin
r('trous=[ouverture(k, h) for h in (("F1", "F2") if c > 0 else ("R1", "R3", "R4"))]','trous=[th(k, h) if th else ouverture(k, h) for h in (("F1", "F2") if c > 0 else ("R1", "R3", "R4"))]')
r('ci = _voisin("pieces_fus_vitrage", "coupe_garniture_issue")\n','ci = _voisin("pieces_fus_vitrage", "coupe_garniture_issue"); th = _voisin("pieces_fus_vitrage", "trou_garniture")\n')
# casquette : joues ramenees vers la planche
r('''def _levre():
''','''RETRAIT_J = [(12.9, 4.58), (15, 3.58), (17, 2.5), (18.4, 1.2), (19.2, 0)]          # joues de la casquette : en descendant, l'arete se rapproche de la planche, a a = -115,5 a y 15 et -114,5 a y 13 ; la colonne BACKUP, BARO, CB LIGHT se voit par la porte pilote (N330KT, N961PG) [M]


def _levre():
''')
r('''        S_ = []
        for f in (0.0, .12, .3, .52, .76): g =''','''        z = float(ipl(y, RETRAIT_J)) if i > 11 else 0.0; x, y = .41 + (x - .41) * (1 + z / 37.14), 22.07 + (y - 22.07) * (1 + z / 37.14); S_ = []          # z : recul de l'arete ; meme silhouette vue du poste (camera de hls_vyb : x = ,41, y = 22,07, 37,14 in derriere l'arete)
        for f in (0.0, .12, .3, .52, .76): g =''')
r("Q[2] + (-117.2 - Q[2]) * f))\n        for a, h in ((-117.2, .02), (-118.3, 0), (-118.8, -.13), (-119.08, -.40), (-119.08, .34 - l), (-118.8, .10 - l)): S_.append((x + h * nx, y + h * ny, a))",
  "Q[2] + (-117.2 + z - Q[2]) * f))\n        for a, h in ((-117.2, .02), (-118.3, 0), (-118.8, -.13), (-119.08, -.40), (-119.08, .34 - l), (-118.8, .10 - l)): S_.append((x + h * nx, y + h * ny, a + z))")
r("if i in PIED_J: c = P[i] - (l - .45 * w) * N[i]; b = np.array(PIED_J[i]); m = .55 * c + .45 * b + [.10 * w, 0]; S_ += [(*c, -118.2), (*m, -116.2), (*b, -113.42)]",
  "if i in PIED_J: c = np.array([x, y]) - (l - .45 * w) * N[i]; b = np.array(PIED_J[i]); m = .55 * c + .45 * b + [.10 * w, 0]; S_ += [(*c, -118.2 + z), (*m, min(-116.2 + .6 * z, -113.52)), (*b, -113.42)]")
r('M = X.repere((s * 19.78, 16.45, -119.07), (0, 0, -1), (-1, 0, 0)) @ rot("Z", 25 * s)','M = X.repere((s * 21.45, 16.0, -116.29), (0, -.475, -.88), (-1, 0, 0)) @ rot("Z", 25 * s)')
open(A,"w",encoding="utf-8",newline="").write(t); print("ok",n0,len(t))
