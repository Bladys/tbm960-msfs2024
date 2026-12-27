import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/capot_dehors")
from commun import *
from collections import Counter
def ouvertes(p,nom):
    r=np.round(np.array(p.v),4); u,inv=np.unique(r,axis=0,return_inverse=True); inv=np.asarray(inv).ravel(); C=Counter()
    for f in p.f:
        g=[int(inv[k]) for k in f]; g=[x for n,x in enumerate(g) if x!=g[n-1]]
        for a,b in zip(g,g[1:]+g[:1]): C[(min(a,b),max(a,b))]+=1
    m=[k for k,n in C.items() if n!=2]; print("  ",nom,len(p.f),"faces ; aretes non partagees par deux faces :",len(m),"" if not m else [np.round(u[list(k)],2).tolist() for k in m[:3]])
for v in ((-4.85,0,0),(-5.3,.0524,.0175)):
    K.BORD_A0,K.BORD_KX,K.BORD_KY=v; print(v); ouvertes(PC.exterieur(),"exterieur")
    for i,q in enumerate(PC.interieurs()): ouvertes(q,"creux%d"%i)
K.BORD_A0,K.BORD_KX,K.BORD_KY=-4.85,0,0
q=PC.platine_naca(); V=np.array(q.v); print("platine",len(q.f),"x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f"%(V[:,0].min(),V[:,0].max(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max()))
n=len(V)//8; O,I=V[n:2*n],V[6*n:7*n]; print("largeur du plat entre bord et bouche : min %.2f max %.2f"%(np.linalg.norm(O-I,axis=1).min(),np.linalg.norm(O-I,axis=1).max()))
