import numpy as np
from gl import *
z=np.load('blend/anim.npz',allow_pickle=False);noms=[str(x) for x in z['noms']];IN=.0254;g=G('HELICE',0)
def V(f): return np.concatenate([q['P'][np.unique(q['I'])] for q in g.prims({'PROPELLER_PITCH':f%1})])/IN
a,b=V((90+9.3)/360),V((90-86.1)/360);mv=np.abs(a-b).max(1)>1e-3
B1,B2=z['B|pas|-9.3'],z['B|pas|86.1'];ob=[i for i in range(len(noms)) if np.isfinite(B1[i]).all() and np.abs(B1[i]-B2[i]).max()>1e-5]
print(len(ob),'objets mobiles :',[noms[i] for i in ob][:14]);print('sommets glTF mobiles',int(mv.sum()),'sur',len(mv))
F={f:V(f/360)[mv] for f in range(0,360,6)};BX={f:np.r_[v.min(0),v.max(0)] for f,v in F.items()}
for p in (-9.3,19.5,38.4,60,86.1):
    B=z['B|pas|%g'%p][ob].reshape(-1,2,3)/IN;t=np.r_[B[:,0].min(0),B[:,1].max(0)];v=V((90-p)/360)[mv];h=np.r_[v.min(0),v.max(0)]
    m=min(BX,key=lambda f:np.abs(BX[f]-t).max());print('pas %6.1f blend'%p,np.round(t,2),'glTF',np.round(h,2),'ecart %.2f'%np.abs(h-t).max(),'| meilleur f=%d/360 ecart %.2f (attendu %.1f)'%(m,np.abs(BX[m]-t).max(),90-p))
