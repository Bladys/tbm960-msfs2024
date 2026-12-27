F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
i=s.index("U_BANDE, U_VOLET, FOND = "); j=s.index("\n",i)
s=s[:i]+"U_BANDE, U_VOLET, FOND = 1.03, 1.22, .22                                       # fente du bout arriere, dehors : bord de la bande droite et bord du panneau plie ; son milieu passe a 0,96 (video d'un 960) et 0,99 (F-HAHF) sous les jours du bout de la charniere, a 0,84 sous ceux des noeuds (K.FENTE_PORTE dit 1,80, mesure prise depuis la ligne du ventre) ; profondeur au droit du pli [V] [P]"+s[j:]
ech("def passage(a1, a2, fin):  ","def passage(a1, a2, fin, p=0.0):  ")
ech("(a1 - .055, .795, a1, 1, 0), (a1 - .18, .975, None, 1, 0), (a2 + .18, .975, None, 1, 0), (a2 + .055, .795, a2, 1, 0)","(a1 - .055, .795 - p, a1, 1, 0), (a1 - .18, .975 - p, None, 1, 0), (a2 + .18, .975 - p, None, 1, 0), (a2 + .055, .795 - p, a2, 1, 0)")
ech("L += [q for q in passage(q1, q2, 0)[:5]] + [(a, .975, None, 1, 1) for a in (-82.66, -83.0, -83.45, -84.1, -84.72)] + passage(q1, q2, 0)[5:]","L += passage(q1, q2, 0, .04)[:5] + [(a, .935, None, 1, 1) for a in (-82.66, -83.0, -83.45, -84.1, -84.72)] + passage(q1, q2, 0, .04)[5:]")
ech("S_ = max(.55, u0 + .055) if a > -79 else 1.08;","S_ = max(.55, u0 + .055) if a > -79 else .99;")
ech("We[j, 0] = 1.15, U_BANDE, u5; Ve[j[0]] = pt(c, 1.15, 0.0, a_)","We[j, 0] = 1.0, U_BANDE, u5; Ve[j[0]] = pt(c, 1.0, 0.0, a_)")
ech("        a, l, r = CH[k][0], CH[k][0] - CH[k][1], R_NOEUD[k]\n        q = [(.40, .02)","        a, l, r, p = CH[k][0], CH[k][0] - CH[k][1], R_NOEUD[k], .04 * (k == 2)          # p : derriere, la lame s'arrete avant la fente\n        q = [(.40, .02)")
ech("extrusion([(.36, .005), (.79, .005), (.955, -.16), (.955, .16 - l), (.79, -l - .005), (.36, -l - .005)], .012, .15, fin=BLANC)","extrusion([(.36, .005), (.79 - p, .005), (.955 - p, -.16), (.955 - p, .16 - l), (.79 - p, -l - .005), (.36, -l - .005)], .012, .15, fin=BLANC)")
ech("A(revolution([(.03, 0), (.03, .16), (-.002, .15), (.010, 0)], 9, NOIR), a, at=(.77, -x, 0))","A(revolution([(.03, 0), (.03, .16 - p / 3), (-.002, .15 - p / 3), (.010, 0)], 9, NOIR), a, at=(.77 - p / 2, -x, 0))")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
