import sys, numpy as np; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute/outils"); sys.dont_write_bytecode=True
from pnp import *
np.set_printoptions(precision=2,suppress=True)
gch=lambda a:(K.paroi_puits(a),YV(a),a)
# 187,2 s
P2=[(408,287),(385,438),(905,570),(1235,516)]; P3=[porte(1,0,-87.3),porte(1,1.8,-87.3),porte(-1,0,-87.3),D_AR]
L=[((600,246),gch(-88),gch(-91.5)),((800,200),gch(-88),gch(-91.5)),((1050,298),G_AR,D_AR),((1100,360),G_AR,D_AR),((1180,455),G_AR,D_AR)]
s,k=pose(P2,P3,L,depart=[(x,y,a) for x in (10,18,26) for y in (-30,-36,-45) for a in (-80,-90,-100)])
print("1872 cout",round(s.cost,2),"camera",s.x.round(2)); print(np.c_[P2,k.px(P3).round(0)])
print("coin AR gauche virtuel",k.px([G_AR]).round(0),"charniere ar D",k.px([porte(-1,0,-81.4),porte(-1,0,-85.2)]).round(0))
for n,(u,v) in dict(joint_lace_h=(862,205),joint_lace_m=(872,330),joint_lace_b=(880,520),couture_h=(488,270),couture_b=(495,560),fente_h=(455,315),fente_b=(455,430),boulon=(892,402),mastic_av=(830,560),mastic_ar=(1130,470),bas_paroi=(900,570)).items(): print("%-14s"%n,"paroi x=-7.4 :",k.pl(u,v,0,-7.4),"  x=-4.4:",k.pl(u,v,0,-4.4),"  paroi a=-92:",k.pl(u,v,2,-92.))
np.save(SP+"/train/travail/soute/outils/cam1872.npy",s.x)
