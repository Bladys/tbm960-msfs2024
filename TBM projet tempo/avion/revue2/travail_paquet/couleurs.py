import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
g=G(SRC+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD0.gltf")
for nom in("IMMAT_G","IMMAT_D","QUEUE_FEU_DIODES","CABINE_PLAFONNIERS"):
    n=g.g['nodes'][g.nom[nom]]
    for p in g.g['meshes'][n['mesh']]['primitives']:
        print(nom,list(p['attributes']),p.get('extras'))
        if 'COLOR_0' in p['attributes']:
            c=g.acc(p['attributes']['COLOR_0']); print("   couleur sommet min",c.min(0),"max",c.max(0))
# etiquettes et autres mailles dans la zone de l'immatriculation, a moins de 1 pouce de la peau
for m,P in [(x[1],x[0]/IN) for x in g.pts(g.nom['FUSELAGE_MESH'],None,True)]:
    s=(P[:,2]<-243)&(P[:,2]>-308)&(P[:,1]>-1.4)&(P[:,1]<14.2)&(np.abs(P[:,0])>12)
    print(m,"sommets dans le cadre :",s.sum(),"" if s.sum()==0 else (P[s].min(0).round(1),P[s].max(0).round(1)))
for mm in g.g['materials']:
    print(mm['name'],mm.get('alphaMode'),{k:v for k,v in mm.get('extensions',{}).items() if 'draw' in k.lower() or 'decal' in k.lower() or 'tags' in k.lower() or 'blend' in k.lower()}, mm.get('emissiveFactor'), 'tex emissive' if 'emissiveTexture' in mm else '')
