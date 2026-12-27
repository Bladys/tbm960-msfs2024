import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from mes import *
def coupe_u(vue,p,c,u,deg=0.0):
    """(v, b) du point de la surface u = cst"""
    O,D=rayon(vue,p); M=np.linalg.inv(K.m_porte(c,deg)); o,d=K._pt(M,O),M[:3,:3]@D; f=lambda t:c*(o+t*d)[0]-K.x_charniere((o+t*d)[2])+u
    ts=np.linspace(1,400,6000); F=np.array([f(x) if -200<(o+x*d)[2]<-30 else np.nan for x in ts]); k=np.where(np.sign(F[:-1])*np.sign(F[1:])<0)[0]
    if not len(k): return None
    P=o+ts[k[0]]*d; return P[1]-K.y_ventre(P[2]), -45.05-P[2]
D={-1:np.array([-.2,-18.5]),1:np.array([19.9,-3.7])}
print("--- cote droit, bord droit de la zone claire")
for p in ((94,262),(95,275),(96,290),(98,300),(100,305),(107,320),(113,335),(117,352),(122,372),(127,385)):
    print(p," | ".join("u%.2f: v %.2f b %.2f"%(u,*q) if (q:=coupe_u("3l95vt",np.array(p,float)+D[-1],-1,u)) else "u%.2f -"%u for u in (-.10,-.04,0.0,.10,.17)))
print("--- cote gauche, bord gauche de la zone claire")
for p in ((902,237),(905,255),(909,268),(911,277),(911,285),(909,293),(907,305),(906,320),(904,335),(900,350),(914,245),(912,270)):
    print(p," | ".join("u%.2f: v %.2f b %.2f"%(u,*q) if (q:=coupe_u("3l95vt",np.array(p,float)+D[1],1,u)) else "u%.2f -"%u for u in (-.10,-.04,0.0,.10,.17)))
# contour de la lame de porte, dans le plan v = .17 de la porte ouverte
print("--- lame de porte (v .17)")
for c,deg,L in ((-1,77.4,((75,262),(80,300),(87,328),(100,350),(115,380),(94,262),(97,300),(107,320),(113,335),(117,352),(122,372))),(1,87.0,((919,240),(920,262),(921,290),(921,305),(920,325),(917,340),(914,350),(910,357),(916,255),(914,270),(911,285),(909,295),(907,308),(906,320)))):
    for p in L:
        r=coupe_v("3l95vt",np.array(p,float)+D[c],c,.17,deg); print("  c %+d %s u %s"%(c,p,None if r is None else "%.2f b %.2f"%(r[0],-45.05-r[1])))
