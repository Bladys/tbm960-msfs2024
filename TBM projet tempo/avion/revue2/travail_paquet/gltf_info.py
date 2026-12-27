import json,sys,os,struct,numpy as np
V=sys.argv[1]
S=V+"/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/"
C=V+"/paquet/Packages/rays-aircraft-tbm960-nez/SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/"
def lire(p): return json.load(open(p,encoding='utf-8'))
for lod in range(5):
    for t,R in(("SRC",S),("CMP",C)):
        g=lire(R+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD%d.gltf"%lod)
        mats=[m['name'] for m in g['materials']]
        names=[n.get('name') for n in g['nodes']]
        print(lod,t,len(names),"noeuds",len(g.get('meshes',[])),"mailles",len(mats),"mat",len(g.get('animations',[])),"anims")
        print("   mats:",mats)
        print("   LUM:",[n for n in names if n and n.startswith('LUM')])
        print("   anims:",[(a['name'],a.get('extensions',{}).get('ASOBO_unique_id',{}).get('id') if a.get('extensions') else None) for a in g.get('animations',[])])
