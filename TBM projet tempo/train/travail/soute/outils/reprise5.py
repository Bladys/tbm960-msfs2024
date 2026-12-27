p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:110]))
    s=s.replace(a,b)
r("G_BOUT = 2.70, -71.80, 1.93, -13.42, 2.05, 70.0, .15","G_BOUT = 2.56, -71.80, 1.92, -13.42, 2.05, 70.0, .15")
# bas du tuyau d'angle : plus mince et plus pres du coin, pour passer derriere le bout de la poutre de charniere
r("p = p + tuyau([(-6.95, -22.9, -91.52), (-7.09, -23.55, -91.58), (-7.13, -24.2, -91.60), (-7.13, -25.02, -91.60)], .19, 1.0, 10, FLEX) + V([(-25.05, 0), (-25.05, .25), (-24.86, .25), (-24.80, .215), (-24.80, 0)], 12, CAOUT, -7.13, -91.60)",
  "p = p + balaye(coude([(-6.95, -22.9, -91.52), (-6.98, -23.35, -91.54), (-7.19, -23.95, -91.665), (-7.19, -25.02, -91.665)], .8, 24), .235, 10, FLEX)")
r("for a in (-78.2, -80.4, -82.7, -85.0, -87.4, -89.7): pose","for a in (-79.4, -83.3, -86.9, -90.0): pose")
r("for x in (8.6, 11.0, 13.4): pose(c * x, A0V - .45)","for x in (9.0, 12.6): pose(c * x, A0V - .45)")
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
