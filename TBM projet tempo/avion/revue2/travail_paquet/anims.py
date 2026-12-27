import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
R=SRC if len(sys.argv)<3 else CMP
g=G(R+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD%s.gltf"%sys.argv[1])
def boite(noms,ov=None):
    P=[]
    for n in noms:
        for k in g.desc(g.nom[n]):
            p=g.pts(k,ov)
            if len(p): P.append(p)
    a=np.vstack(P)/IN; return a
for a in g.g['animations']:
    nom=a['name']; d=g.duree(nom)
    cibles=sorted({g.g['nodes'][c['target']['node']]['name'] for c in a['channels']})
    ts=[g.acc(s['input']).ravel() for s in a['samplers']]
    print("%-24s duree=%.4f s debut=%.4f cles=%s interp=%s cibles=%d"%(nom,d,min(t.min() for t in ts),sorted({len(t) for t in ts}),sorted({s.get('interpolation','LINEAR') for s in a['samplers']}),len(cibles)), cibles if len(cibles)<8 else cibles[:7]+['...'])
def pt(nom,ov,f):
    """position monde du point le plus en arriere de la maille au repos, sous l'anim"""
    i=g.nom[nom]; p0=g.pts(i); return p0
print()
for an,mesh in(('GOUVERNE_DIRECTION','QUEUE_DIRECTION_MESH'),('COMPENSATEUR_DIRECTION','QUEUE_TAB_DIR_MESH'),('GOUVERNE_PROFONDEUR','QUEUE_PROFONDEUR_G_MESH'),('GOUVERNE_PROFONDEUR','QUEUE_PROFONDEUR_D_MESH'),('COMPENSATEUR_PROFONDEUR','QUEUE_TAB_PROF_G_MESH'),('COMPENSATEUR_PROFONDEUR','QUEUE_TAB_PROF_D_MESH')):
    if mesh not in g.nom: print(mesh,'absent'); continue
    i=g.nom[mesh]; p0=g.pts(i)/IN; k=np.argsort(p0[:,2])[:max(10,len(p0)//200)]
    rep=p0[k].mean(0)
    for f in(0,.25,.5,.75,1.0):
        ov=g.anim(an,f); M=g.monde(i,ov); M0=g.monde(i)
        p=g.pts(i,ov)/IN; q=p[k].mean(0)
        dR=M[:3,:3]@np.linalg.inv(M0[:3,:3]); ang=np.degrees(np.arccos(np.clip((np.trace(dR)-1)/2,-1,1)))
        print("%-24s %-24s f=%.2f bord de fuite x=%+.2f y=%+.2f a=%.2f  (repos %+.2f %+.2f %.2f) delta=(%+.2f %+.2f %+.2f) angle=%.2f"%(an,mesh,f,*q,*rep,*(q-rep),ang))
