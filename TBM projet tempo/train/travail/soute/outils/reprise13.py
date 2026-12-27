p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
# tige a rotule : le bossage ne traverse plus le panneau avant
r("    return p + bloc(rect(1.1, 1.1, .2), -.01, .10, .03, f).T(B) + tige(.05, .42, .30, 10, f).T(repere(B[:3, 3], d)) + aux(",
  "    q = tige(.05, .42, .30, 10, f).T(repere(B[:3, 3], d)); q.v[:, 2] = np.maximum(q.v[:, 2], A_PAN + .11)\n    return p + bloc(rect(1.1, 1.1, .2), -.01, .10, .03, f).T(B) + q + aux(")
r("p = balaye([a - d * .02, b - d * .30], .155, 10, f)","p = balaye([a + d * .10, b - d * .30], .155, 10, f)")
# boulons du bandeau avant : tetes six pans, toutes sur le bandeau (la derniere passait sous le passe-fil gauche)
r('for x in np.arange(-5.2, 6.8, 1.7): P.append(revolution([(-.02, 0), (-.02, .15), (.04, .15), (.075, .10), (.075, 0)], 8, VISS).T(MAV @ tra(-x, -11.40, .068)))',
  'for x in np.linspace(-5.3, 5.3, 7): P.append(six_pans(.26, .12, fin=VISS).T(MAV @ tra(-x, -11.40, .06) @ rot("Z", 23 * x)))')
# gaine : 42 cotes, un rang noir de moins ; passe-fils a 16 cotes ; tuyau gauche a 16
r("    n = 34; L = G_L;","    n = 42; L = G_L;")
r("    for s in (1.7, .8, -.25): c, t = _axe_gaine(s); S.append(rond(c, t, ri - .02, n)); F.append(NOIR)\n    p = anneaux(S, F[1:-3] + [NOIR] * 3, lg=11.0)",
  "    for s in (1.55, -.10): c, t = _axe_gaine(s); S.append(rond(c, t, ri - .02, n)); F.append(NOIR)\n    p = anneaux(S, F[1:-2] + [NOIR] * 2, lg=11.0)")
r("(.09, r + .13), (.09, r - .02)], 12, CAOUT, ferme=True).T(repere((x, y, A_PAN - .02), (0, 0, -1)))","(.09, r + .13), (.09, r - .02)], 16, CAOUT, ferme=True).T(repere((x, y, A_PAN - .02), (0, 0, -1)))")
i=s.index("def tuyau_gauche():"); j=s.index("def tige_rotule():"); t=s[i:j]; print(t.count(", 14)"), t.count(", 14,")); t=t.replace(", 14)",", 16)").replace(", 14,",", 16,"); s=s[:i]+t+s[j:]
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
