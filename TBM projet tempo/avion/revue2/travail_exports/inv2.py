import json
M='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue2/model/'
g=json.load(open(M+'TBM960_FUSELAGE_LOD0.gltf',encoding='utf8'))
print(json.dumps(g['meshes'][0],indent=0)[:1500])
print(json.dumps(g['skins'],indent=0)[:1200])
print([ (a['componentType'],a['type'],a.get('normalized'),a['count']) for a in g['accessors'][:14]])
print(g['bufferViews'][:6])
def arbre(i,d=0):
    n=g['nodes'][i]
    print('  '*d+n['name'],'mesh' if 'mesh' in n else '', 'skin' if 'skin' in n else '', {k:v for k,v in n.items() if k in('translation','rotation','scale','matrix')}, list(n.get('extensions',{}).keys()), n.get('extras',''))
    for c in n.get('children',[]): arbre(c,d+1)
for r in g['scenes'][0]['nodes']: arbre(r)
