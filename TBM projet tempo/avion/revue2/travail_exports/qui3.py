from qui2 import *
P0=[p for p in G('FUSELAGE',0).prims(F) if p['mat']=='TBM960_CABINE' and p['noeud']=='CABINE_MESH'][0]
u0=P0['uv'][P0['I']].mean(1);c0=P0['P'][P0['I']].mean(1);Tu=cKDTree(u0)
print('--- pieces de cabine en saillie au LOD2, retrouvees par UV dans le LOD0')
for uv in ((0.131,0.925),(0.16,0.909)):
    d,i=Tu.query(uv,5)
    for a,b in zip(d,i): print(uv,'uv a',round(a,4),'pos LOD0 in',np.round(c0[b]*39.37,1),nom(c0[b],4))
print('--- zone verte du poste')
oeil=np.array([0.29,0.64,-3.434]);ta=np.radians(55);f=np.array([0,np.sin(ta),np.cos(ta)])
c=cam(oeil,oeil+f,75,1200,760,(0,1,0))
pr=[];
for m in ('FUSELAGE',): pr+=G(m,0).prims(F,lambda n:not n.startswith('GPU_CABLE'))
im,TR,Z,Pi=rendre(pr,c,near=0.02,mode='id');off=np.cumsum([0]+[len(q['I']) for q in pr])
for (x,y) in ((150,80),(300,150),(340,280),(30,120),(420,100),(200,300)):
    t=TR[y,x];p=pr[Pi[t]];tri=p['P'][p['I'][t-off[Pi[t]]]];uv=p['uv'][p['I'][t-off[Pi[t]]]]
    print((x,y),p['noeud'],p['mat'],'centre in',np.round(tri.mean(0)*39.37,1),'uv',np.round(uv.mean(0),3),'dist oeil m',round(float(np.linalg.norm(tri.mean(0)-oeil)),2),nom(tri.mean(0)))
# surface verte vue : pixels dont la primitive est autre que cabine dans la vue
from collections import Counter
C=Counter()
for t in TR[TR>=0].ravel()[::7]: C[(pr[Pi[t]]['noeud'],pr[Pi[t]]['mat'])]+=7
print(C.most_common(10))
