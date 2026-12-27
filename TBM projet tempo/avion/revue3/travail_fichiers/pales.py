import numpy as np,re
from gl import *
src=open('cmp2.py',encoding='utf8').read()
z=np.load('blend/anim.npz',allow_pickle=False);noms=[str(x) for x in z['noms']]
F0={'PROPELLER_PITCH':70.5/360}
g=G('HELICE',0);IN=.0254
bk=[c for c in z.files if c.startswith('B|pas|')];print(bk,z[bk[0]].shape)
ip=[i for i,n in enumerate(noms) if 'PALE' in n.upper()];print(len(ip),[noms[i] for i in ip][:8])
for c in bk:
    p=float(c.split('|')[2]);P=g.prims({'PROPELLER_PITCH':(90-p)/360});L={}
    for q in P: L.setdefault(q['noeud'],[]).append(q['P'][np.unique(q['I'])])
    bg={n:(np.concatenate(v).min(0)/IN,np.concatenate(v).max(0)/IN) for n,v in L.items()}
    B=z[c][ip];B=B[np.isfinite(B).all(tuple(range(1,B.ndim)))];B=B.reshape(len(B),2,3)
    pal=[n for n in bg if 'PALE' in n.upper() or 'BLADE' in n.upper()] or list(bg)
    a0=min(bg[n][0][2] for n in pal);a1=max(bg[n][1][2] for n in pal)
    print('pas %6.1f'%p,'glTF a %.2f a %.2f'%(a0,a1),'| blend a %.2f a %.2f'%(np.nanmin(B[:,0,2])/IN,np.nanmax(B[:,1,2])/IN),pal[:4])
