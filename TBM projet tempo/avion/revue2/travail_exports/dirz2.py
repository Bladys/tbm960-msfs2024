from gl import *;from rast import *
from PIL import Image
z=np.load('dir_essais.npz');F=[p for p in G('FUSELAGE',0).prims({},lambda n:n.startswith('FUSELAGE_MESH') or n.startswith('QUEUE_TAB'))];g0=[p for p in G('FUSELAGE',0).prims({}) if p['noeud']=='QUEUE_DIRECTION_MESH' and p['mat']=='TBM960_EMPENNAGE'][0];print('controle repere : gltf',g0['P'].min(0).round(2),g0['P'].max(0).round(2),'blender',z['orig_P'].min(0).round(2),z['orig_P'].max(0).round(2))
L=[]
for s in (1,-1):
    r=[]
    for n in ('orig','r30','r60','r80','r16','c30','c06'):
        p=dict(noeud='QUEUE_DIRECTION_MESH',mat='TBM960_EMPENNAGE',P=z[n+'_P'],N=z[n+'_N'],uv=z[n+'_U'],I=z[n+'_I'],i=0,attr=[]);c=cam((s*9,1.45,-9.35),(0,1.45,-9.35),11.5,560,560);im=rendre(F+[p],c,tt=4096);im=im[0] if isinstance(im,tuple) else im;r.append(np.clip(np.asarray(im)[...,:3],0,1))
    L.append(np.concatenate(r,1))
A=(np.concatenate(L,0)*255).astype(np.uint8);Image.fromarray(A).save('img/dirz2.png');print(A.shape)
