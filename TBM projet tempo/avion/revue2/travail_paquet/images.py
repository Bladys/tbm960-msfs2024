import os,sys,json,glob,re
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
V=W+"avion/revue2/"
P=V+"paquet/Packages/rays-aircraft-tbm960-nez/"
S=V+"paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"
R=W+"avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"
lay={e['path'].lower():e for e in json.load(open(P+"layout.json",encoding='utf-8'))['content']}
ktx=[k for k in lay if k.endswith('.ktx2') or '.ktx2' in k]
print("KTX2 dans layout:",len(ktx))
base="simobjects/airplanes/rays_tbm960_nez/"
vus=set()
for f in sorted(glob.glob(P+"SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/*/model/*_LOD*.gltf"))+sorted(glob.glob(P+"SimObjects/Airplanes/Rays_TBM960_Nez/common/model/*.gltf")):
    g=json.load(open(f,encoding='utf-8')); att=f.replace('\\','/').split('/attachments/Rays/')[-1].split('/')[0] if 'attachments' in f else 'common'
    im=[i.get('uri') or i.get('name') for i in g.get('images',[])]
    manq=[]
    for u in im:
        n=os.path.basename(u).lower(); c=[k for k in ktx if os.path.basename(k).startswith(n.split('.')[0]+'.')]
        if not c: manq.append(u)
        for k in c: vus.add(k)
    print(os.path.basename(f),len(im),"images",sorted(set(os.path.splitext(u)[1] for u in im)),"SANS KTX2:",manq)
print("KTX2 jamais cites:",sorted(set(ktx)-vus))
for k in sorted(ktx): 
    if 'registration' in k or 'immat' in k: print(k)
d={}
for k in ktx:
    d.setdefault(os.path.dirname(k),[]).append(os.path.basename(k))
for a in sorted(d): print(a,len(d[a]))
g=json.load(open(S+"attachments/Rays/TBM960_Fuselage/model/TBM960_FUSELAGE_LOD0.gltf",encoding='utf-8'))
m=[x for x in g['materials'] if x['name']=='Registration_Number'][0]; print(json.dumps(m)[:900])
t=m.get('pbrMetallicRoughness',{}).get('baseColorTexture')
if t is not None: print(g['textures'][t['index']], g['images'][g['textures'][t['index']].get('source', g['textures'][t['index']].get('extensions',{}).get('MSFT_texture_dds',{}).get('source',0))])
