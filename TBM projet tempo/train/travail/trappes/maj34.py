F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
ech("for a0, a1 in ((-47.33, CH[1][0] + .12), (CH[1][1] - .09, CH[2][0] + .28)):","for a0, a1 in ((-47.33, CH[1][0] + .22), (CH[1][1] - .20, CH[2][0] + .28)):")
ech("z0, z1 = le_long(c, a0) + (.04 if i else 0), le_long(c, a1) - .04; S_ = lambda um, z:","z0, z1 = le_long(c, a0) + (0, -.06, .04)[i], le_long(c, a1) + (.06, -.04, .06)[i]; S_ = lambda um, z:")
ech("[S_(.80, z0), S_(.86, z0 - .05), S_(.875, z0 - .16), S_(.875, (z0 + z1) / 2), S_(.875, z1 + .24), S_(.82, z1 + .08), S_(.68, z1)], ROUGE, dec=300), c, A0, \"UVD\"))","[S_(.80, z0), S_(.86, z0 - .05), S_(.875, z0 - .16), S_(.875, (z0 + z1) / 2), S_(.875, z1 + .24), S_(.82, z1 + .08), S_(.68, z1)], ROUGE, dec=300), c, A0, \"UVD\"))          # la semelle depasse des lattes devant et a leur coupure [P] [V], pas contre les charnieres, ou l'on voit le jour")
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
