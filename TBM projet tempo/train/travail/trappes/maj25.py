F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("dos = lambda u: min(FOND, float(np.interp(u, Q[j, 0], Q[j, 2] - np.array([0, 0, e_]))) - .05)      # dos du voile, a 0,05 sous sa face blanche","dos = lambda u, e: min(FOND, float(np.interp(u, Q[j, 0], Q[j, 2] - np.array([0, 0, e_]))) - e)      # dos du voile, sous sa face blanche")
ech("(U_BANDE, a, dos(U_BANDE)), (u5, a, dos(u5))","(U_BANDE, a, dos(U_BANDE, .05)), (u5, a, dos(u5, .05 + .11 * min(1.0, e_ / .3)))")
# platine fixe arriere : plus basse et decalee vers l'arriere, vis alignee sur la premiere fenetre (video du 960, images 1872 et 1899)
ech("else: q = adouci([(.22, .215), (.22, ht), (-l - .23, ht), (-l - .23, .215)], [.43] * 4)","else: q = adouci([(-.22, .20), (-.22, ht), (-l - .60, ht), (-l - .60, .20)], [.375] * 4)          # decalee vers l'arriere de la lame [V]")
ech("ht = (1.25, 1.05 if c > 0 else .78, 1.10)[k]","ht = (1.25, 1.05 if c > 0 else .78, .95)[k]")
ech("(-.33, .36 - l))[k]:","(-.64, -l - .05))[k]:")
ech("a, at=(x, .66, e1))","a, at=(x, .565, e1))")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
