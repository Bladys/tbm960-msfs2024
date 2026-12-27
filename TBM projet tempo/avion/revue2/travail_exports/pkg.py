# primitives > 65535 sommets : intactes dans le paquet compile ?
import json,glob,os,numpy as np
R=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\revue2\paquet'
for f in glob.glob(R+r'\Packages\**\*LOD0.gltf',recursive=True):
    g=json.load(open(f,encoding='utf-8'));A=g['accessors']
    for m in g['meshes']:
        for p in m['primitives']:
            n=A[p['attributes']['POSITION']]['count'];ac=A[p['indices']]
            if n>65535 or 'extras' in p and n>200000:
                print(os.path.basename(f),m.get('name'),'sommets',n,'type indices',ac['componentType'],'count',ac['count'],'max',ac.get('max'),'extras',str(p.get('extras'))[:200])
