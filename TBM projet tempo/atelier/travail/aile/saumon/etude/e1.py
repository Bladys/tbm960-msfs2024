import sys; sys.path.insert(0, sys.argv[1])
import numpy as np, math
import surface_aile as S, cotes_aile as G
np.set_printoptions(precision=2, suppress=True, linewidth=200)
print("q      LE(x,y,a)            TE(x,y,a)           ep max   su     sl   | hauteur a 1,2,3,4,5 in derriere BA")
for q in list(np.arange(228,262,1.0))+[262,265,270,275,float(S.Q_SOMMET)]:
    t=np.linspace(-1,1,1201); P=S.brut(q,t); i=P[:,2].argmax(); A=P[:,2].max(); su,sl=S._long(q)
    up=P[:600][::-1]; lo=P[600:]
    ep=[]
    for d in (1,2,3,4,5):
        def at(Q):
            k=np.argsort(-Q[:,2]); 
            return np.array([np.interp(-(A-d), -Q[k][:,2], Q[k][:,j]) for j in range(3)])
        ep.append(np.linalg.norm(at(up)-at(lo)))
    print("%.1f"%q, P[i], P[0], "%.2f"%max(np.linalg.norm(P[k]-P[1200-k]) for k in range(0,600,10)), "%.2f %.2f"%(su,sl), np.array(ep))
print("Q_SOMMET", S.Q_SOMMET, "Q_BA0", S.Q_BA0)
print("LIMITE", G.LIMITE_SAUMON[[0,1,33,34,37,38,58,78,79,82,83,-1]])
print(S.PEAU.point(G.LIMITE_SAUMON[[0,1,33,34,37,38,58,78,79,82,83,-1]]))
