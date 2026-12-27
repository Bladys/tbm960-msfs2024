import sys,collections; sys.path[:0]=['outils','../socle']
import numpy as np, croquis as C, vues, jamais_vu as J
A=C.charge(["COCKPIT"],set()); Y=[np.array(o,float) for o in J.YEUX.values()]+[np.array(o,float) for o,_ in J.DEHORS.values()]+[np.array(x[4],float) for x in vues.VUES]
# tete elargie : boite autour de chaque oeil d'equipage
for k in ("pilote","copilote"):
    o=np.array(J.YEUX[k],float); Y+=[o+np.array(d,float) for d in ((8,0,0),(-8,0,0),(0,6,0),(0,-8,0),(0,0,16),(0,0,-8),(6,-8,14),(-6,-8,14))]
R=collections.defaultdict(lambda:[0,0,0,0,0,0]); P=collections.defaultdict(list)
for q in A:
    v=q[2]; n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); vu=np.zeros(len(v),bool)
    for o in Y: vu|=(n*(v[:,0]-o)).sum(1)<0
    vu|=bool(q[8]); s=np.linalg.norm(n,axis=1)/2*6.4516; l=np.sqrt(np.array([((v[:,(i+1)%3]-v[:,i])**2).sum(1) for i in range(3)])).max(0)*25.4; fixe=q[0].startswith('COCKPIT_') or q[0].endswith('_GRAVURES'); r=R[q[1]]; r[0]+=len(v); r[1]+=int((~vu).sum()); r[2]+=len(v) if fixe else 0; r[3]+=int((~vu).sum()) if fixe else 0; r[4]+=int((l<2).sum()); r[5]+=int((l<3).sum()); P[q[1]].append((int((~vu).sum()),len(v),q[0]))
print(len(Y),'yeux')
for m,r in sorted(R.items(),key=lambda e:-e[1][0]): print('%-16s %6d tri, dos a tous %5d (%2.0f %%) ; fixes %6d dont dos %5d ; plus grande arete < 2 mm %5d, < 3 mm %5d ; %s'%(m,r[0],r[1],100*r[1]/r[0],r[2],r[3],r[4],r[5],', '.join('%s %d/%d'%(c,a,b) for a,b,c in sorted(P[m],reverse=True)[:5])))
