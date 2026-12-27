import numpy as np
from gl import *
z=np.load('blend/anim.npz',allow_pickle=False);noms=[str(x) for x in z['noms']];IN=.0254
g=G('HELICE',0);ip=[i for i,n in enumerate(noms) if n.startswith('PALE_86DB01B_')];print([noms[i] for i in ip])
pts={}
for p in (-9.3,19.5,38.4,60,86.1):
    P=g.prims({'PROPELLER_PITCH':(90-p)/360});q=np.concatenate([q['P'][np.unique(q['I'])] for q in P if q['noeud'] not in('CONE_HELICE','CONE_OMBRE')])/IN
    r=np.hypot(q[:,0]-q[:,0].mean(),q[:,1]-np.median(q[:,1]));B=z['B|pas|%g'%p][ip].reshape(-1,2,3)/IN
    k=r>9;print('pas %6.1f'%p,'glTF : x %.2f..%.2f y %.2f..%.2f a(r>9) %.2f..%.2f'%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[k,2].min(),q[k,2].max()),'| blend : x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f'%(B[:,0,0].min(),B[:,1,0].max(),B[:,0,1].min(),B[:,1,1].max(),B[:,0,2].min(),B[:,1,2].max()))
