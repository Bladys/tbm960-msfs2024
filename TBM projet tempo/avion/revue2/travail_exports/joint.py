# joint capot / fuselage : qui est devant, de combien
from gl import *;from rast import *
import sys
F={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','CAPOT_PORTE_G','CAPOT_PORTE_D')}
for l in (0,1,2):
    c=cam((0.6,1.5,-1.4),(0.15,0.38,-1.87),40,1300,800)
    pr=[]
    for m in('CAPOT','FUSELAGE'):
        for p in G(m,l).prims(F): p['modele']=m;pr.append(p)
    im,T,Z,Pi=rendre(pr,c,mode='id')
    # zone sombre du joint : pixels (430..700, 200..420)
    from collections import Counter
    for (x,y) in ((436,212),(531,287),(640,380),(720,440),(800,520),(900,640),(480,240),(600,330),(690,420),(780,520)):
        t=T[y,x]
        if t<0: print(l,x,y,'ciel');continue
        p=pr[Pi[t]]
        off=np.cumsum([0]+[len(q['I']) for q in pr])[Pi[t]]
        tri=p['P'][p['I'][t-off]];uv=p['uv'][p['I'][t-off]].mean(0)
        cc=tri.mean(0)
        print(l,(x,y),p['modele'],p['noeud'],p['mat'],'centre in',np.round(cc*39.37,2),'aretes mm',np.round([np.linalg.norm(tri[i]-tri[i-1])*1000 for i in range(3)],1),'uv',np.round(uv,4))
