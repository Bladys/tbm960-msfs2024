import sys
from visr import *
DX=float(sys.argv[1]) if len(sys.argv)>1 else 8
EXT=[(251,154),(243,212),(228,271),(217,336),(210,402),(200,537),(198,605),(195,675)]; INT=[(385,184),(310,214),(272,281),(262,350),(255,418),(250,488),(246,621),(243,752)]
for t,L in (("rangee exterieure arriere",EXT),("rangee interieure arriere",INT)):
    R=R_("zpg_vd",1.97368,0,60,L,DX,0); print(t); k,c=F.contour("vitre_droite"); c=T.serre(T.direct(c),.1,.1); X=k.point(c)
    for r in R: q=k.de_points(r[None])[0]; print("   H (%.2f %.2f %.2f)  carte (%.2f %.2f)  au verre %.2f"%(*r,*q,np.linalg.norm(X-r,axis=1).min()))
