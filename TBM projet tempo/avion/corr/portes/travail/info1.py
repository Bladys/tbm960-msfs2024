import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/portes/src/fuselage")
import numpy as np, math
import cotes_fuselage as F, surface_fuselage as S
import pieces_fus_porte_pilote as PP
print("S_RECEPT",PP.S_RECEPT,"DEMI_REC",PP.DEMI_REC,"DEMI_BANDE",PP.DEMI_BANDE,"RANG",PP.RANG_BANDE,"TOUR",PP.TOUR,"S0",PP.S0,"s_ar",PP.s_y(PP.Y_CLAIR_AR,True),"s_av",PP.s_y(PP.Y_CLAIR_AV,False))
for s in np.arange(44,82,1.0):
    p=PP.K.point(PP.au(s)[0])[0]; h=PP.habit(np.array([s]))[0]; print("s %.1f  x %.2f y %.2f a %.2f   e0 %.3f d0 %.3f  e3 %.3f d3 %.3f e6 %.3f d6 %.3f"%(s,*p,*h[0],*h[3],*h[6]))
s=PP.pas_s(PP.s_y(PP.Y_CLAIR_AR,True), PP.s_y(PP.Y_CLAIR_AV,False), pas=2.6, tol=.02, fin=.55); print("pas",np.round(s,2))
import pieces_fus_porte_cabine as PC
K=PC.K
for y,a in PC.VOY_EXT:
    M=PC.sur_peau(y,a,0,(0,0,-1.0)); print("voy",y,a,np.round(M[:3,2],3),np.round(M[:3,3],3))
D=PC.MV.LEV_INT; q=K.flanc(np.array([[-219.1,10.2]]),1); print("lev", D["p"], K.point(q,-F.GARNI), K.normale(q))
# point de la garniture a y voulu
for yv in (10.2,10.55):
    ys=yv
    for _ in range(20):
        q=K.flanc(np.array([[-219.1+da if False else -219.1, ys]]),1); p=K.point(q,-F.GARNI)[0]; ys+=yv-p[1]
    print("garni", yv, p, K.normale(q)[0])
