import sys,json,numpy as np; sys.path[:0]=['outils','../socle']; import gltf_ecrit, morceaux as MO, lieux
z=np.load(lieux.D+'/zones/coque/travail/ext_mesh.npz')
for n in ('PP_BOUCHE_AIR','VITRE_PILOTE_AERATEUR','VITRE_DROITE_AERATEUR','PP_BOUTON','PP_BAGUE_BOUTON','PP_LEVIER_INT','PP_ACCOUDOIR','PP_VOYANTS'):
    v=z[n+'|v']; print(n,v.min(0).round(2).tolist(),v.max(0).round(2).tolist())
d=gltf_ecrit.Doc('travail/jeu_avant/model/TBM960_COCKPIT_LOD0.gltf'); j=d.j; t=MO.positions(d); N={n['name']:n for n in j['nodes']}
print('pivots',{k:t[k].round(2).tolist() for k in ('GAU_034','GAU_034_CADRE','POR_013')})
for p in j['meshes'][N['GAU_034']['mesh']]['primitives']: 
    X=np.asarray(d.D[p['attributes']['POSITION']])/.0254+t['GAU_034']; print(j['materials'][p['material']]['name'],len(d.D[p['indices']])//3,X.min(0).round(2),X.max(0).round(2))
for a in j['animations']:
    if a['name'].startswith('GAU_034'):
        for c in a['channels']: s=a['samplers'][c['sampler']]; print(a['name'],j['nodes'][c['target']['node']]['name'],c['target']['path'],np.asarray(d.D[s['input']]).ravel()[[0,-1]],np.asarray(d.D[s['output']])[[0,-1]].round(3).tolist())
v=z['PP_BOUCHE_AIR|v']; c=(v.min(0)+v.max(0))/2; print('ecart centre bouche / pivot GAU_034 (pouces)',(c-t['GAU_034']).round(2).tolist())
