import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, trous_fus_porte_pilote as TR, cotes_fuselage as F, tolerie as T
k,C=F.trou("pilote"); k2=T.Carte(85)
def sur(Q,q): return k.de_theta(np.stack([T.tour(q.theta(Q[:,0],Q[:,1])),Q[:,1]],1))
P=[sur(np.array(t["contour"]),k2) for t in TR.TROUS]; H=TR.fusionne([C]+P); from geo import aire
print("avant",[round(aire([tuple(q) for q in h]),3) for h in [C]+P],"apres",len(H),[round(aire([tuple(q) for q in h]),3) for h in H],[len(h) for h in H])
np.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/fusion.npy",H[0])
