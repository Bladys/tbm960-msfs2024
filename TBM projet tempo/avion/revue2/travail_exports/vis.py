# portes de capot : le moteur et la porte s'affichent-ils ensemble au meme instant ? ; ombre portee ; noms attendus par le XML presents a tous les niveaux
import re,json,os
from gl import *
D=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\revue2\model'
for m,n in LODS.items():
    x=open(os.path.join(D,'TBM960_%s.xml'%m),encoding='utf-8').read()
    noms=set(re.findall(r'<(?:NODE_ID|IN_BASE_NAME|PART_ID|NODE_ID_\w+|HIGHLIGHT_NODE_ID|MESH_ID)>([^<]+)<',x))|set(re.findall(r'<Param Name="NODE_ID">([^<]+)<',x));an=set(re.findall(r'<ANIM_NAME>([^<]+)<',x))
    seuils=re.findall(r'minSize="([\d.]+)"',x)
    print(m,'seuils',seuils,'noeuds cites',sorted(noms),'anims citees',sorted(an))
    for l in range(n):
        g=json.load(open(os.path.join(D,'TBM960_%s_LOD%d.gltf'%(m,l)),encoding='utf-8'));N={k.get('name') for k in g['nodes']};A={a['name'] for a in g.get('animations',[])}
        ab=[k for k in noms if k not in N];aa=[k for k in an if k not in A];ex=[k for k in A if k not in an]
        print('   LOD',l,'noeuds absents',ab,'anims absentes',aa,'anims sans code',ex)
