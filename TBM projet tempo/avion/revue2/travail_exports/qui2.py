# quelles pieces au pixel : cote droit LOD2 (issue), LOD1, et position dans l'assemblage Blender
from gl import *;from rast import *
import json
from scipy.spatial import cKDTree
F={k:0.0 for k in('PORTE_CABINE','PORTE_PILOTE','TRAPPE_GPU','ISSUE_SECOURS','TRAPPE_OXYGENE','PORTE_COFFRE','CAPOT_PORTE_G','CAPOT_PORTE_D')};F.update(GOUVERNE_DIRECTION=0.5,GOUVERNE_PROFONDEUR=0.5,COMPENSATEUR_DIRECTION=0.5,COMPENSATEUR_PROFONDEUR=0.5)
O=json.load(open('bl_objets.json'))['objs'];z=np.load('bl_ouv0.npz');B=np.stack([z['P'][:,0],z['P'][:,2],-z['P'][:,1]],1);K=z['K'];T=cKDTree(B)
def nom(pt,n=6):
    d,i=T.query(pt,40);vu=[]
    for a,b in zip(d,i):
        s=O[K[b]]['nom']
        if s not in [v[0] for v in vu]: vu.append((s,round(a*1000)))
        if len(vu)>=n: break
    return vu
def qui(l,c,px,sans=()):
    pr=G('FUSELAGE',l).prims(F,lambda n:not n.startswith(('GPU_CABLE',)+tuple(sans)))
    im,TR,Z,Pi=rendre(pr,c,mode='id');off=np.cumsum([0]+[len(q['I']) for q in pr])
    for (x,y) in px:
        t=TR[y,x]
        if t<0: print(l,(x,y),'ciel');continue
        p=pr[Pi[t]];tri=p['P'][p['I'][t-off[Pi[t]]]];uv=p['uv'][p['I'][t-off[Pi[t]]]]
        print(l,(x,y),p['noeud'],p['mat'],'centre in',np.round(tri.mean(0)*39.37,1),'aretes cm',np.round([np.linalg.norm(tri[i]-tri[i-1])*100 for i in range(3)],1),'uv',np.round(uv.mean(0),3),'pieces proches',nom(tri.mean(0)))
qui(2,cam((-3.2,0.6,-4.8),(0,0.1,-4.8),60,1300,800),[(690,380),(655,385),(720,400),(765,350),(640,345),(720,243)])
