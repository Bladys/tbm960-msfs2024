import numpy as np
from gl import *
z=np.load('blend/anim.npz',allow_pickle=False);noms=[str(x) for x in z['noms']];ty=[str(x) for x in z['type']];par=[str(x) for x in z['parent']]
ix={n:i for i,n in enumerate(noms)}
G0={n:G(n,0) for n in('FUSELAGE','CAPOT','MOTEUR','TRAIN','HELICE')}
A=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])   # Blender -> glTF
com={g:[n for n in G0[g].idx if n in ix] for g in G0}
print({g:(len(com[g]),len(G0[g].idx)) for g in G0}); print('non trouves', {g:[n for n in G0[g].idx if n not in ix][:60] for g in G0})
print('empties blend', [n for n,t in zip(noms,ty) if t!='MESH'][:200])
np.save('com.npy',0)
