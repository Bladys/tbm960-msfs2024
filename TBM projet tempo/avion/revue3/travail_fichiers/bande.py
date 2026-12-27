# bande rouge du flanc gauche au raccord des deux images du fuselage (a = -172), niveaux 0 1 2, ancien et nouvel export ; cadre de 34 pouces
import gl
from faces import *
IN=.0254
N='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/';A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
L=[]
for c,d in (((26,3,-171),(1,.12,.1)),((-22,1.5,-205),(1,.1,.05))):
    for M in (A,N):
        li=[]
        for l in (0,1,2):
            g=gl.G('FUSELAGE',l,M);ou=c[0]<0
            P=g.prims(dict(O1) if ou else dict(F0),lambda n:not n.startswith('GPU_CABLE'))
            la=44;c_=np.array(c,float);d_=np.array(d,float);d_/=np.linalg.norm(d_);f=(2.5 if not ou else 2.2)*la
            C=cam((c_+d_*f)*IN,c_*IN,np.degrees(2*np.arctan(.5*.6*la/f)),640,384);li.append(rendre(P,C,tt=4096,near=.05,amb=.7)[0])
        L.append(np.concatenate(li,1))
sauver(np.concatenate(L,0),'bande.png')
