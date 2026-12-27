# face de dos dans la cuvette de la poignee exterieure de la porte pilote ; plancher du coffre vu de dessous ; ancien et nouvel export, couleur reelle des faces cachees a droite
import gl
from faces import *
IN=.0254
N='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/';A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
L=[]
for (c,d,la,am) in (((44.0,2.2,-103.2),(.35,.1,.95),9,.8),((8,7,-81),(.75,-.55,.1),30,1.6)):
    for M in (A,N):
        g=gl.G('FUSELAGE',0,M);P=g.prims(dict(O1),lambda n:not n.startswith('GPU_CABLE'))
        c_=np.array(c,float);d_=np.array(d,float);d_/=np.linalg.norm(d_);f=2.2*la
        C=cam((c_+d_*f)*IN,c_*IN,np.degrees(2*np.arctan(.5*.7*la/f)),800,560);a=rendre(P,C,tt=2048,near=.02,amb=am);b=rendre(P,C,tt=2048,near=.02,amb=am,cull=False)
        L.append(np.concatenate([a[0],b[0]],1))
        m=b[2]<a[2]-.0008;of=np.cumsum([0]+[len(p['I']) for p in P]);t=b[1][m];pi=np.searchsorted(of,t,side='right')-1
        print(M[-20:],int(m.sum()),[(P[q]['noeud'],P[q]['mat'],int((pi==q).sum())) for q in np.unique(pi)])
sauver(np.concatenate(L,0),'poignee.png')
