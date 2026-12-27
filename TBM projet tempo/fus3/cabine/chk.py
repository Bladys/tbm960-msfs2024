import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente
import numpy as np
import pieces_fus_cabine as K, surface_fuselage as S, cotes_fuselage as F, tolerie as T
np.set_printoptions(precision=2,suppress=True,linewidth=200)
A=np.array([-262.5,-255,-248,-240,-230,-215,-200,-190,-180,-170,-158])
for x in (0.0,6.0,8.4,9.0,9.5): 
    print("x",x); print("  garniture -2.6",K.y_toit(np.full(len(A),x),A,-2.6)); print("  panneau actuel  ",K.y_plaf(np.full(len(A),min(x,8.99)),A)); print("  + .9            ",K.y_plaf(np.full(len(A),min(x,8.99)),A)+.9)
print("arche -3.6 a -240", K.y_toit(np.array([0,6,9,9.5]),np.full(4,-240.),-3.6), "-2.34", K.y_toit(np.array([0,6,9,9.5]),np.full(4,-240.),-2.34))
Y=np.array([-18.,-16.5,-15.])
A2=np.arange(-276,-92,8.)
for y in Y:
    try: q=np.asarray(S.flanc(np.full(len(A2),y),A2,1,-1.7)); print(y,np.round(q[:,0],1),"y",np.round(q[:,1],1))
    except Exception as e: print(y,"ERR",e)
k,C=F.contour("vitre_droite"); P=k.point(C); print("vitre droite contour y",P[:,1].min(),P[:,1].max(),"a",P[:,2].min(),P[:,2].max()); 
o=F.dans(k,"vitre_droite",F.BORD_GARNI); Q=k.point(o); print("BORD_GARNI",F.BORD_GARNI,"garni y",Q[:,1].min(),Q[:,1].max(),"a",Q[:,2].min(),Q[:,2].max()); print(np.round(Q[::max(1,len(Q)//40)],2))
