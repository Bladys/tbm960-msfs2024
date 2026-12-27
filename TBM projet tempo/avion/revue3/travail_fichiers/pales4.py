import numpy as np
from gl import *
z=np.load('blend/anim.npz',allow_pickle=False);noms=[str(x) for x in z['noms']];ix={n:i for i,n in enumerate(noms)};IN=.0254;g=G('HELICE',0)
A=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]);K=A@z['M|pas|19.5'][ix['CALAGE_HELICE']]@np.linalg.inv(A)
def V(f): return np.concatenate([q['P'][np.unique(q['I'])] for q in g.prims({'PROPELLER_PITCH':f%1})])
a,b=V((90+9.3)/360),V((90-86.1)/360);mv=np.abs(a-b).max(1)>1e-5
for p in (-9.3,19.5,38.4,60,86.1):
    v=V((90-p)/360)[mv];r=np.hypot(v[:,0],v[:,1])/IN;t=np.degrees(np.arctan2(v[:,0],v[:,1]));w=(v@K[:3,:3].T+K[:3,3])/IN;S=[]
    for k in range(5):
        m=(r>7)&(np.abs((t+72*k+180)%360-180)<36);B=z['B|pas|%g'%p][ix['PALE_86DB01B_%d'%(k+1)]].reshape(2,3)/IN;h=np.array([w[m].min(0),w[m].max(0)]);S.append(np.round(h-B,2).tolist())
    print('pas %6.1f ecart glTF incline - .blend, pale 1 et 5 [min,max](x,y,a) :'%p,S[0],S[4])
