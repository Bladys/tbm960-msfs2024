# meme cadre, niveaux 2 3 4, ancien export (revue2) en haut, nouveau en bas, puis a la taille reelle d'affichage
import sys, gl
from faces import *
IN=.0254
N='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/';A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
L=[]
for M in (A,N):
    gl.M=M;li=[]
    for l in (2,3,4):
        pr=[]
        for nom in('FUSELAGE','CAPOT'):
            g=gl.G(nom,l,M)
            pr+=g.prims(dict(F0),lambda n:not n.startswith('GPU_CABLE'))
        c=np.array([15,2,-105.]);d=np.array([.8,.12,.45]);d/=np.linalg.norm(d);la=95;f=2.5*la
        C=cam((c+d*f)*IN,c*IN,np.degrees(2*np.arctan(.5*.62*la/f)),760,471);li.append(rendre(pr,C,tt=2048,near=.05,amb=.6)[0])
    L.append(np.concatenate(li,1))
sauver(np.concatenate(L,0),'avap.png')
