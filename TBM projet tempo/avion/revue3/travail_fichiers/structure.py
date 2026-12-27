import json,os,re,sys,glob,numpy as np
import gl
gl.M='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/model/'
from gl import *
P='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/'
MOD=dict(LODS); 
noms=[(n,l) for n,k in LODS.items() for l in range(k)]+[('HELICE_INTERNE',0)]
tot={}
for nom,l in noms:
    g=G(nom,l,gl.M)
    J=g.g
    tri=0;ver=0;vis={}
    W0=g.monde({})
    for i,n in enumerate(g.N):
        if 'mesh' not in n: continue
        for pr in J['meshes'][n['mesh']]['primitives']:
            t=J['accessors'][pr['indices']]['count']//3; v=J['accessors'][pr['attributes']['POSITION']]['count']
            m=J['materials'][pr['material']]['name'] if 'material' in pr else None
            vis.setdefault(m,[0,0]);vis[m][0]+=t;vis[m][1]+=v
            tri+=t;ver+=v
    mats=[m['name'] for m in J.get('materials',[])]
    print('== %s LOD%d : tri %d  som %d  noeuds %d  maillages %d  materiaux %d  anims %s'%(nom,l,tri,ver,len(g.N),len(J.get('meshes',[])),len(mats),{k:round(g.duree(k),3) for k in g.anims}))
    # images
    for im in J.get('images',[]):
        u=im.get('uri');b=os.path.basename(u)
        ok=[os.path.exists(P+d+'/'+b) for d in('texture','texture.BLANC_NEUTRE','texture.CONE_NOIR')]
        x=os.path.exists(P+'texture/'+b+'.xml')
        if not ok[0] or not x: print('   IMAGE MANQUANTE',u,ok,'xml',x)
    if len(set(n['name'] for n in g.N))!=len(g.N): 
        from collections import Counter
        print('   NOMS EN DOUBLE',[k for k,v in Counter(n['name'] for n in g.N).items() if v>1])
    print('   mat:',{k:tuple(v) for k,v in vis.items()})
