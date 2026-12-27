# remplace ce texte ou s'arrete : points c et d (fond du spoiler prolonge vers l'arriere, retours de la doublure basse de l'aileron)
import sys, os
f=sys.argv[1]+"/pieces_aile_peau.py"
R=[("q = np.concatenate([K[i:, 8:], C[i:, -1:]], 1)", "q = np.concatenate([K[i:, 5:], C[i:, -1:]], 1)"),
   ("""    return [dict(p=ouverte(somme(Q)), nom="AILE_DOUBLURE_BASSE",""", """    q = Q[2].v.reshape(-1, 4, 3)      # petits retours de la troisieme bande, au bout cote saumon et le long de la fente de l'aileron : on voyait son dos par la, vers (238, .5, -161.2)
    for b, vers, dec in ((q[-1], (1, 0, 0), 700), (q[:, -1], (0, 0, -1), 720)): c = b.copy(); c[:, 1] = y_bas(b[:, 0], b[:, 2]) + .015; Q.append(nappe(np.stack([b, c]), BLANC, dec, vers=vers))
    return [dict(p=ouverte(somme(Q)), nom="AILE_DOUBLURE_BASSE",""")]
s=open(f,encoding="utf8").read()
for a,b in R:
    if s.count(a)!=1: raise SystemExit("texte absent ou en double : %d fois : %s"%(s.count(a),a[:80]))
    s=s.replace(a,b)
t=f+".volets2.tmp"; open(t,"w",encoding="utf8",newline="\n").write(s); os.replace(t,f); print("ok")
