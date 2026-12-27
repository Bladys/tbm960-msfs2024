import os,sys,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
import glob
# noeuds cites par les comportements, par modele et par LOD ; durees d'animation ; echelles ; noms en double
for m in("Helice","Capot","Moteur","Train","Fuselage"):
    x=open(SRC+"TBM960_%s/model/TBM960_%s.xml"%(m,m.upper()),encoding='utf-8').read()
    lods=re.findall(r'minSize="(\d+)"\s+ModelFile="([^"]+)"',x) or re.findall(r'ModelFile="([^"]+)"[^>]*minSize="(\d+)"',x)
    print(m,lods)
    beh=open(CMP+"TBM960_%s/model/TBM960_%s.behavior.xml"%(m,m.upper()),encoding='utf-8').read()
    noeuds=sorted(set(re.findall(r'Node="([^"]+)"',beh))|set(re.findall(r'HighlightNodeId="([^"]+)"',beh)))
    anims=re.findall(r'<Animation OwnerID="\d+" Name="([^"]+)" Guid="([^"]+)" Length="([\d.]+)"',beh)
    R=[]
    for f in sorted(glob.glob(CMP+"TBM960_%s/model/*_LOD*.gltf"%m)):
        g=G(f); N=[n.get('name') for n in g.g['nodes']]; A={a['name'] for a in g.g.get('animations',[])}
        dbl=[k for k in set(N) if N.count(k)>1]; ids=[n.get('extensions',{}).get('ASOBO_unique_id',{}).get('id') for n in g.g['nodes']]
        d2=[k for k in set(ids) if k is not None and ids.count(k)>1]
        dur={a:round(g.duree(a),4) for a in A}
        print("  ",os.path.basename(f),"noeuds absents:",[n for n in noeuds if n not in N],"anims absentes:",[a[0] for a in anims if a[0] not in A],"en trop:",[a for a in A if a not in [q[0] for q in anims]],"doublons:",dbl,d2,"durees:",sorted(set(dur.values())) if m!='Fuselage' else "")
    print("   anims:",anims)
gu=[]
for m in("Helice","Capot","Moteur","Train","Fuselage"):
    beh=open(CMP+"TBM960_%s/model/TBM960_%s.behavior.xml"%(m,m.upper()),encoding='utf-8').read(); gu+=re.findall(r'Guid="([^"]+)"',beh)
print("GUID d'animation",len(gu),"differents",len(set(gu)))
