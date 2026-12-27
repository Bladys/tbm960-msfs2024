import sys,glob,os,numpy as np; sys.path[:0]=['outils','../socle']; import gltf_ecrit, morceaux as MO, lieux
z=np.load(lieux.D+'/zones/coque/travail/ext_mesh.npz'); V,T=z['PP_BOUCHE_AIR|v'],z['PP_BOUCHE_AIR|t']
def axe(X):
    c=X.mean(0); w,u=np.linalg.eigh(np.cov((X-c).T)); return c.round(2).tolist(),np.sqrt(w).round(2).tolist(),u.T.round(3).tolist()
g=MO.groupes(V,T)
for k in np.unique(g): X=V[np.unique(T[g==k])]; print('morceau',k,(g==k).sum(),X.min(0).round(2).tolist(),X.max(0).round(2).tolist(),axe(X))
d=gltf_ecrit.Doc('travail/jeu_avant/model/TBM960_COCKPIT_LOD0.gltf'); j=d.j; t=MO.positions(d); N={n['name']:n for n in j['nodes']}
p=j['meshes'][N['GAU_034']['mesh']]['primitives'][0]; X=np.asarray(d.D[p['attributes']['POSITION']],float)/.0254+t['GAU_034']; I=np.asarray(d.D[p['indices']]).reshape(-1,3).astype(int); g=MO.groupes(X,I)
for k in np.unique(g): Y=X[np.unique(I[g==k])]; print('GAU_034 morceau',k,(g==k).sum(),Y.min(0).round(2).tolist(),Y.max(0).round(2).tolist(),axe(Y))
for f in ('avion/projet','refonte/avion/projet'):
    for m in ('FUSELAGE','PORTES'):
        for q in range(5):
            F=lieux.T+'/%s/model/TBM960_%s_LOD%d.gltf'%(f,m,q)
            if not os.path.exists(F): continue
            d=gltf_ecrit.Doc(F); j=d.j; L=[n for n in j['nodes'] if n['name']=='PORTE_PILOTE_MESH']
            if not L: print(f,m,q,'pas de PORTE_PILOTE_MESH'); continue
            t=MO.positions(d); 
            for p in j['meshes'][L[0]['mesh']]['primitives']:
                X=np.asarray(d.D[p['attributes']['POSITION']],float)/.0254+t['PORTE_PILOTE_MESH']; I=np.asarray(d.D[p['indices']]).reshape(-1,3).astype(int); C=X[I]; m_=((C.min(1)>[21.1,4.5,-119.95])&(C.max(1)<[23.1,6.7,-118.5])).all(1)
                if m_.any():
                    g=MO.groupes(X,I[m_]); print(f,m,q,j['materials'][p['material']]['name'],m_.sum(),[(int((g==k).sum()),X[np.unique(I[m_][g==k])].min(0).round(2).tolist()) for k in np.unique(g)][:8])
