# trou dans la garniture du poste : faces retirees ou retournees ?
from gl import *
import numpy as np
def rayon(P,I,o,d):
    A=P[I[:,0]];e1=P[I[:,1]]-A;e2=P[I[:,2]]-A;h=np.cross(d,e2);det=np.einsum('ij,ij->i',e1,h)
    with np.errstate(all='ignore'):
        f=1/det;s=o-A;u=f*np.einsum('ij,ij->i',s,h);q=np.cross(s,e1);v=f*(q@d);t=f*np.einsum('ij,ij->i',e2,q)
    m=(np.abs(det)>1e-15)&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>0.01);k=np.nonzero(m)[0];k=k[np.argsort(t[k])]
    return [(round(float(t[i]),4),'face' if det[i]>0 else 'dos') for i in k[:4]]
o=np.array([.29,.64,-3.434])
for l in (0,1,2):
    pr=G('FUSELAGE',l).prims({})
    for px in ((16.2,31.8,-133.7),(15.1,32.5,-133.7),(17.4,30.9,-133.7)):
        d=np.array(px)*.0254-o;d/=np.linalg.norm(d)
        for p in pr:
            r=rayon(p['P'],p['I'],o,d)
            if r: print('LOD',l,px,p['noeud'],p['mat'],r)
# etendue du trou : grille de directions, premiere surface CABINE vue de face contre premiere surface tout court
pr=G('FUSELAGE',0).prims({});C=[p for p in pr if p['noeud']=='CABINE_MESH'][0];S=[p for p in pr if p['noeud']=='FUSELAGE_MESH' and p['mat']=='TBM960_FUSELAGE_AV'][0]
