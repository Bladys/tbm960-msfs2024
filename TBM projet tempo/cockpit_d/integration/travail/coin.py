import sys,numpy as np; sys.path[:0]=['outils','../socle']; import croquis as C, vues, lieux
from PIL import Image
L=C.charge(['FUSELAGE','COCKPIT'],set(),0,True)
L=[tuple([*q[:4],None,np.array((.5,.7,.9,1),np.float32),False,False,True]) if any(k in q[1] for k in('HUBLOTS','PARE_BRISE','GLACE')) else q for q in L]
o=np.array(vues.OEIL,float); v=np.array((20.3,17.2,-112.)); Q,Z,(d,h,a,f)=C.tire(L,o,v,.14,420,420,None); C.tire(L,o,v,.14,560,560,'bis_coin_casquette.jpg')
y,x=np.mgrid[0:420,0:420]; X=o+Z[...,None]*(a+((x+.5-210)/f)[...,None]*d+((210-y-.5)/f)[...,None]*h)
for i,k in sorted(zip(*np.unique(Q,return_counts=True)),key=lambda e:-e[1])[:14]:
    m=Q==i; print(L[i][0] if i>=0 else 'CIEL',L[i][1] if i>=0 else '',k,X[m].min(0).round(1) if i>=0 else '',X[m].max(0).round(1) if i>=0 else '')
