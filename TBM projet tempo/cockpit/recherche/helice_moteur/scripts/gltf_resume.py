import json, sys, os
p = sys.argv[1]
d = json.load(open(p, encoding='utf-8'))
print('FICHIER', os.path.basename(p), os.path.getsize(p))
print('scenes', d.get('scenes'))
nodes = d.get('nodes', [])
print('nb nodes', len(nodes), 'meshes', len(d.get('meshes', [])), 'skins', len(d.get('skins', [])), 'anims', len(d.get('animations', [])))
for i, n in enumerate(nodes):
    s = {k: n[k] for k in ('name', 'children', 'mesh', 'skin', 'translation', 'rotation', 'scale', 'extensions', 'extras') if k in n}
    print(i, json.dumps(s, ensure_ascii=False)[:400])
print('MATERIAUX')
for i, m in enumerate(d.get('materials', [])):
    print(i, json.dumps(m, ensure_ascii=False)[:900])
for a in d.get('animations', []):
    print('ANIM', a.get('name'), 'channels', len(a['channels']), 'samplers', len(a['samplers']))
    for c in a['channels'][:12]:
        s = a['samplers'][c['sampler']]
        inp = d['accessors'][s['input']]
        print('  noeud', c['target'].get('node'), nodes[c['target']['node']].get('name') if 'node' in c['target'] else None, c['target']['path'], s.get('interpolation'), 'count', inp['count'], 'min', inp.get('min'), 'max', inp.get('max'))
print('ASSET', json.dumps(d.get('asset'), ensure_ascii=False)[:600])
print('EXT', d.get('extensionsUsed'))
