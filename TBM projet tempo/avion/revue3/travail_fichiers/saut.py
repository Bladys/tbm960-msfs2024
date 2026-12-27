# hauteur du bord bas de la bande rouge le long du flanc gauche et du flanc droit, par niveau : on lit la couleur sur la peau exterieure, colonne par colonne
import gl
from faces import *
IN=.0254
N='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/';A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
for cote in (1,-1):
    for M,t in ((A,'avant'),(N,'apres')):
        for l in (0,1,2,3):
            P=gl.G('FUSELAGE',l,M).prims(dict(F0),lambda n:not n.startswith(('GPU_CABLE','IMMAT')))
            # vue orthographique approchee : camera tres loin
            C=cam((cote*4000*IN,4*IN,-185*IN),(0,4*IN,-185*IN),2*np.degrees(np.arctan(45/4000)),2400,1000);r=rendre(P,C,tt=4096,near=1,amb=1.0,verre=False)
            im=r[0];h,w=im.shape[:2];ppp=1000/90*1.0
            rouge=(im[:,:,0]>.35)&(im[:,:,1]<.25*im[:,:,0]/.35*.6+.05)&(im[:,:,2]<.30)
            bas=np.full(w,np.nan)
            for x in range(w):
                y=np.nonzero(rouge[:,x])[0]
                if len(y)>20:
                    # plus grand segment
                    s=np.split(y,np.nonzero(np.diff(y)>3)[0]+1);k=max(s,key=len);bas[x]=k[-1]
            a=-185+(np.arange(w)-w/2)/ppp*(-1 if cote>0 else 1);yp=4-(bas-h/2)/ppp
            L=[]
            for a0 in np.arange(-280,-90,1.0):
                i=np.abs(a-a0+1.2).argmin();j=np.abs(a-a0-1.2).argmin()
                if np.isfinite(yp[i]) and np.isfinite(yp[j]): L.append((abs(yp[j]-yp[i]),a0))
            med=np.median([x for x,_ in L]) if L else 0;L.sort(reverse=True);V=[]
            for e,a0 in L:
                if all(abs(a0-b)>4 for _,b in V): V.append((round(float(e-med),2),float(a0)))
                if len(V)==4: break
            print('gauche' if cote>0 else 'droite',t,'niveau',l,'sauts du bord bas du rouge (po, a) :',V,flush=True)
