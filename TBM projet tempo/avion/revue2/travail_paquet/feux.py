import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
import re
cfg=open(SRC+"TBM960_Fuselage/config/systems.cfg",encoding='utf-8').read()
defs=[dict((k.strip(),v.strip()) for k,v in (x.split(':',1) for x in l.split('=',1)[1].split('#') if ':' in x)) for l in cfg.splitlines() if l.startswith('lightdef')]
for lod in range(5):
    for t,R in(("SRC",SRC),("CMP",CMP)):
        g=G(R+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD%d.gltf"%lod)
        for d in defs:
            n=g.nom.get(d['Node']); e=g.nom.get(d['EmMesh']); s=""
            if n is None: s+=" NOEUD ABSENT"
            else:
                M=g.monde(n); z=M[:3,2]/np.linalg.norm(M[:3,2]); s+=" pos(%.2f %.2f %.2f) Z=(%.2f %.2f %.2f)"%(*(M[:3,3]/IN),*z)
            if e is None: s+=" EMMESH ABSENT"
            else:
                L=g.pts(e,None,True); s+=" em:%s c=(%.1f %.1f %.1f)"%([m for _,m in L],*(np.vstack([a for a,_ in L]).mean(0)/IN))
            if t=="SRC" and lod in(0,1,2,3,4) or 'ABSENT' in s: print(lod,t,d['Name'],s)
    m=[x for x in g.g['materials'] if x['name'] in('LIGHTS','Registration_Number','TBM960_GLACE_FEUX')]
    if lod in(0,): print(json.dumps(m,indent=0)[:6000])
