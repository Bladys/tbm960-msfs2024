import numpy as np
from gl import *
z=np.load('blend/anim.npz',allow_pickle=False);noms=[str(x) for x in z['noms']];ix={n:i for i,n in enumerate(noms)};IN=.0254;g=G('HELICE',0)
A=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]])
par=[str(x) for x in z['parent']]
def ch(n):
    L=[n]
    while par[ix[n]] in ix: n=par[ix[n]];L.append(n)
    return L
print('chaine .blend',ch('PALE_86DB01B_1'))
for n in ch('PALE_86DB01B_1')+['CONE_HELICE' if 'CONE_HELICE' in ix else 'PALE_86DB01B_2']:
    M=z['M|pas|19.5'][ix[n]];print(' ',n,'type',z['type'][ix[n]],'avant (0,-1,0) local ->',np.round((A@M)[:3,:3]@np.array([0,-1,0]),4),'origine',np.round((A@M)[:3,3]/IN,2))
P=g.prims({'PROPELLER_PITCH':70.5/360});W=g.monde({'PROPELLER_PITCH':70.5/360})
for n in list(g.idx)[:14]: j=g.idx[n];print('  glTF',n,'z local ->',np.round(W[j][:3,:3]@np.array([0,0,1]),4),'origine',np.round(W[j][:3,3]/IN,2))
# axe reel du cone : centre de la section avant contre section arriere
c=np.concatenate([q['P'][np.unique(q['I'])] for q in P if q['noeud']=='CONE_HELICE'])/IN
lo=c[c[:,2]<c[:,2].min()+1.5];hi=c[c[:,2]>c[:,2].max()-1.0];d=hi.mean(0)-lo.mean(0);d/=np.linalg.norm(d);print('axe du cone glTF',np.round(d,4),'degres droite/bas',np.round(np.degrees(np.arctan2(-d[0],d[2])),2),np.round(np.degrees(np.arctan2(-d[1],d[2])),2))
for k in range(1,6):
    b=z['B|pas|19.5'][ix['PALE_86DB01B_%d'%k]].reshape(2,3)/IN;print('pale',k,'.blend',np.round(b,2).tolist())
q=np.concatenate([q['P'][np.unique(q['I'])] for q in P if q['noeud'] not in('CONE_HELICE','CONE_OMBRE')])/IN;r=np.hypot(q[:,0]-1,q[:,1]-2.5);t=np.degrees(np.arctan2(q[:,0]-1,q[:,1]-2.5));k=r>12
for s in range(5):
    m=k&(np.abs((t-72*s+180)%360-180)<36)
    if m.any(): print('pale glTF secteur',72*s,np.round([q[m].min(0),q[m].max(0)],2).tolist())
