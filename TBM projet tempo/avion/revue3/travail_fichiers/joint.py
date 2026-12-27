# joint capot / fuselage (a = -73) et trous a travers la cabine, aux niveaux qui s'affichent ensemble ; ancien export en haut, nouveau en bas
import sys, gl
from faces import *
IN=.0254
N='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/';A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
def pr(M,l,lc,ouv):
    R=[];po=dict(O1) if ouv else dict(F0)
    for nom,q in(('FUSELAGE',l),('CAPOT',lc)):
        g=gl.G(nom,q,M);R+=g.prims(po,lambda n:not n.startswith('GPU_CABLE'))
    return R
L=[]
for (c,d,la,ouv) in (((0,8,-85),(.45,.5,.75),70,0),((10,8,-190),(1,.12,.1),150,1)):
    for M in (A,N):
        li=[]
        for l,lc in ((0,0),(2,2),(3,3)):
            c_=np.array(c,float);d_=np.array(d,float);d_/=np.linalg.norm(d_);f=2.5*la
            C=cam((c_+d_*f)*IN,c_*IN,np.degrees(2*np.arctan(.5*.55*la/f)),760,418);li.append(rendre(pr(M,l,lc,ouv),C,tt=1024,near=.05,amb=.6)[0])
        L.append(np.concatenate(li,1))
sauver(np.concatenate(L,0),'joint.png')
