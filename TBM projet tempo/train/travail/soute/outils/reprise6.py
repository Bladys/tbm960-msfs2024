p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
r("G_BOUT = 2.47, -71.80, 1.91, -13.42, 2.05, 70.0, .15","G_BOUT = 2.47, -71.72, 1.91, -13.40, 2.05, 80.0, .20")
r("n = 34; L = G_L; ri = G_R - .20;","n = 34; L = G_L; ri = G_R - .27;")
r("for s, r in ((L - .02, G_R - .03), (L, G_R - .10), (L - .02, ri + .03), (L - .12, ri), (L - .60, ri - .02))","for s, r in ((L - .025, G_R - .035), (L, G_R - .10), (L - .02, ri + .05), (L - .12, ri), (L - .60, ri - .02))")
r("(-.10, .13), (.36, .13), (.375, .115), (.375, .095), (.36, .085)], 12","(-.10, .13), (.155, .13), (.17, .115), (.17, .095), (.155, .085)], 12"); r("revolution([(.03, 0), (.03, .10), (.05, .10), (.05, 0)], 12, NOIR).T(M @ rot(\"X\", -14))","revolution([(.03, 0), (.03, .10), (.07, .10), (.07, 0)], 12, NOIR).T(M @ rot(\"X\", -14))")
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
