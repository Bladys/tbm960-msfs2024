import sys, numpy as np; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute/outils"); sys.dont_write_bytecode=True
from pnp import *; from m1872b import fit,bord
np.set_printoptions(precision=2,suppress=True)
G=lambda w:bord(1,w[7],0); D=lambda w:bord(-1,w[7],0); Lg=lambda w:(bord(1,-87.5,0),bord(1,-91.,0)); Lr=lambda w:(G(w),D(w))
P2=[(1037,403),(1040,545),(1410,645),(1800,575),(1052,690),(1262,662)]
F3=[lambda w:porte(1,0,-87.3),lambda w:porte(1,w[8],-87.3),lambda w:porte(-1,0,-87.3),D,lambda w:porte(-1,0,-81.4),lambda w:porte(-1,0,-85.2)]
L2=[((1200,352),Lg),((1500,296),Lg),((1735,350),Lr),((1760,455),Lr),((1785,530),Lr)]
s,k=fit(P2,F3,L2,(1700,400),[(x,y,a) for x in (10,18) for y in (-30,-38) for a in (-82,-92,-100)])
w=s.x; print("cout",round(s.cost,2),"camera",w[:7].round(2),"a arriere %.2f  u bande %.2f"%(w[7],w[8])); print(np.c_[P2,k.px([g(w) for g in F3]).round(0)].tolist())
for n,(u,v) in dict(joint_lace_h=(1335,340),joint_lace_m=(1345,430),joint_lace_b=(1370,590),boulon=(1415,470),mastic_av=(1370,640),mastic_ar=(1790,560),mastic_haut=(1600,590),forme_creme_hg=(1610,270),forme_creme_bg=(1625,335),forme_creme_bd=(1710,350),forme_noire_b=(1660,400),tube_h=(1200,480),tube_b=(1200,560),tube_h2=(1600,425),tube_b2=(1600,505),fin_tube=(1690,480)).items(): print("  %-14s"%n,"paroi x=-7.4 :",k.pl(u,v,0,-7.4),"  x=-3.8:",k.pl(u,v,0,-3.8),"  a=-92:",k.pl(u,v,2,-92.))
np.save(SP+"/train/travail/soute/outils/cam1899.npy",s.x)
