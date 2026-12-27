import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"cockpit_d/socle",T+"refonte/porte6/src"]; import raccord_lumiere as RL, numpy as np
import atelier as A, assemble as AS, ensemble as EN, ensemble_fus as EF, os, collections
from mathutils.bvhtree import BVHTree
L=T+"refonte/retours_copie6/lumiere/"; A.vide(); AS.fichier=lambda z:L+"zones/"+z+"_bas.blend"; Z,_=AS.reunit(["coque","plafond","planche_centre","planche_cotes","console"]); EN.cache_annexes(Z); P,_,_=EF.pieces_fus(L+"fus"); W,F,k,Q=[],[],0,[]
for o in [o for O in Z.values() for o in O if not o.hide_render]+[o for o,l,g,e in P if not g.startswith(EF.FIN_LEVIERS)]: v,t=EF.fus_h(o); W.append(v*.0254); F.append(t+k); k+=len(v); Q+=[o.name]*len(t)
W,F=np.concatenate(W),np.concatenate(F); B=BVHTree.FromPolygons(W.tolist(),F.tolist())
g=np.load(L+"reprise/joint_geo.npz")
for q in ((9.5,29.2,-125.2),(-7,29.5,-124.1),(1.2,28.7,-120.9),(.9,-15.6,-151.7)):
    q=np.array(q)*.0254; w=np.flatnonzero(np.linalg.norm(g["P"]-q,axis=1)<.03)[::7]; print("==",(q/.0254).round(1),len(w))
    for t in RL.TETES:
        c=collections.Counter()
        for p,n in zip(g["P"][w],g["N"][w]):
            v=p-np.array(t); d=np.linalg.norm(v); v/=d
            if -(v@n)<.1: c["de dos"]+=1; continue
            h=B.ray_cast(t,v.tolist(),float(d)+.01); c["rien" if h[0] is None else "VU %s"%Q[h[2]] if h[3]>d-.003 else "cache %s"%Q[h[2]]]+=1
        print(t,c.most_common(6))
