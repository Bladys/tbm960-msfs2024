p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
def bloc_(debut,fin,neuf):
    global s
    i=s.index(debut); j=s.index(fin,i+1); s=s[:i]+neuf+s[j:]
bloc_("def feston(","def joint_lace():",'''def feston(r=.062):
    """Une maille du lacage : bande en V arrondi, pointe vers -v ; les bandes s'emboitent comme une tresse. Peinte comme les matelas [V]."""
    return balaye([(-.280, .21, -.03), (-.195, -.02, .050), (0, -.29, .088), (.195, -.02, .050), (.280, .21, -.03)], r, 4, KAKI, aplat=(1.95, .85, (0, 0, 1)))


''')
r("pas = .67; n = int","pas = .60; n = int")
# passe-fils du pan coupe : ovales, dans le plan de la tole
r('''    b = lambda r: revolution([(-.09, r - .02), (-.09, r + .13), (0, r + .17), (.09, r + .13), (.09, r - .02)], 12, CAOUT, ferme=True)
    for x, r, y, rr, d in ((xd, .30, -10.62, .345, d0), (xg, .41, -10.66, .43, d1)): p = p + b(r).T(repere((x, y, A_PAN - .02), (0, .30, -1))) + b(rr).T(repere((x, Y(-90.2, d) + .27, -91.08), (0, .55, -1)))
    return p
''','''    for x, r, y, rr, d in ((xd, .30, -10.62, .345, d0), (xg, .41, -10.66, .43, d1)):
        p = p + revolution([(-.09, r - .02), (-.09, r + .13), (0, r + .17), (.09, r + .13), (.09, r - .02)], 12, CAOUT, ferme=True).T(repere((x, y, A_PAN - .02), (0, .30, -1)))
        a, b = v_(x, Y(-90.2, d), -90.0), v_(x, Y(-90.2, d) + .30, -91.20); q, m = v_(x, *PLAFOND[6]), norme((0, -.746, .666)); q[0] = x; k = ((q - a) @ m) / ((b - a) @ m); c = a + (b - a) * k; e = 1 / abs(norme(b - a) @ m)
        p = p + anneaux([rond(c + m * h, m, (rr + g, rr * e + g), 14) for h, g in ((-.04, .17), (.03, .17), (.09, .11), (.10, .02))], CAOUT)
    return p
''')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
