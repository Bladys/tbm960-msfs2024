p="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_soute.py"; s=open(p,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    if s.count(a)!=n: raise SystemExit("introuvable ou multiple (%d) : %s"%(s.count(a),a[:130]))
    s=s.replace(a,b)
# talon du bourrelet : la toile descend jusque dans le rouleau, sans jour entre les deux
r('''    # talon : bande de toile qui remonte du rouleau et se visse sur le panneau
    q = lambda x: [(x, y, A_PAN + d) for y, d in ((-12.55, .02), (-12.55, -.10), (-12.10, -.075), (-11.05, -.065), (-11.00, -.04), (-11.00, .02))]
''','''    # talon : bande de toile qui sort du rouleau, remonte et se visse sur le panneau
    q = lambda x: [(x, y, A_PAN + d) for yb in (f(x, 1) + .3 * f(x, 3),) for y, d in ((yb, .02), (yb, -.13), (yb + .75, -.075), (-11.05, -.065), (-11.00, -.04), (-11.00, .02))]
''')
# lacage : une bande de fond relie les mailles au fond du joint
r('''    pl = bloc(rect(1.80, 5.30, .22, 86.84, -16.05)''','''    h = lambda a, b: boite((-A_LACE - .27, -A_LACE + .27), (a, b), (-.02, .012), KAKI); P += [h(-13.45, -10.0).T(MPD), h(-24.45, -18.65).T(MPD), h(-24.45, -10.0).T(SYM @ MPD), h(-6.25, 6.35).T(MPL)]      # bande de fond
    pl = bloc(rect(1.80, 5.30, .22, 86.84, -16.05)''')
# colliers : la patte rejoint la bande
r('boite((-.27, .27), (-.12, .12), (-.03, .03), "inox").T(repere(c + (-s * (r + .30), d - .115, 0), (0, -1, 0), (1, 0, 0)))','boite((-.5 * r - .185, .5 * r + .185), (-.12, .12), (-.03, .03), "inox").T(repere(c + (-s * (.5 * r + .385), d - .115, 0), (0, -1, 0), (1, 0, 0)))')
# raccord du tuyau droit : la bague cachee dans l'ecrou est otee, l'ecrou allonge d'autant
r('six_pans(.74, .26, fin="inox", z0=.82) + tige(.70, 1.16, .32, 12, "inox"))','six_pans(.74, .33, fin="inox", z0=.82))')
open(p,"w",encoding="utf-8",newline="\n").write(s); print("ok")
