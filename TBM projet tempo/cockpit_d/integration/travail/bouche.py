import sys,numpy as np; sys.path[:0]=['outils','../socle']; import gltf_ecrit, morceaux as MO, cabine
d=gltf_ecrit.Doc('travail/jeu_avant/model/TBM960_COCKPIT_LOD0.gltf'); j=d.j; N=j['nodes']; par={N[c]['name']:n['name'] for n in N for c in n.get('children',[])}; t=MO.positions(d)
for n in N:
    if n['name'].startswith(('GAU_034','POR_01','DIV_001')):
        b=''; nt=0
        if 'mesh' in n:
            X=np.vstack([np.asarray(d.D[p['attributes']['POSITION']],float)/.0254+t[n['name']] for p in j['meshes'][n['mesh']]['primitives']]); b=(X.min(0).round(2).tolist(),X.max(0).round(2).tolist()); nt=sum(len(d.D[p['indices']])//3 for p in j['meshes'][n['mesh']]['primitives'])
        print(n['name'],'<',par.get(n['name']),nt,b,[k for k in n if k in('rotation','matrix')])
print([a['name'] for a in j['animations'] if a['name'].startswith(('GAU_034','POR_'))])
import glob
arbre,nm=cabine.semis(); print(type(nm),len(nm)); nm=np.asarray(nm); P=arbre.data
for x in sorted({str(x) for x in nm if 'AERAT' in str(x) or 'PILOTE' in str(x)}): m=nm==x; print(x,m.sum(),P[m].min(0).round(2).tolist(),P[m].max(0).round(2).tolist())
