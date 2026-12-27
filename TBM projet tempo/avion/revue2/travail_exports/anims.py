from gl import *
# duree, nb de cles, saut de signe, valeur image 0 vs pose de repos, comparaison entre niveaux
IN=39.37007874
for m,n in LODS.items():
    g0=G(m,0);gs=[G(m,l) for l in range(n)]
    for a in g0.anims:
        A=g0.anims[a];D=g0.duree(a)
        sauts=0;maxang=0
        for l,g in enumerate(gs):
            if a not in g.anims: print('   %s LOD%d : animation %s ABSENTE'%(m,l,a));continue
            if abs(g.duree(a)-D)>1e-4: print('   %s LOD%d %s duree %.4f != %.4f'%(m,l,a,g.duree(a),D))
            for c in g.anims[a]['channels']:
                if c['target']['path']!='rotation': continue
                s=g.anims[a]['samplers'][c['sampler']];q=g.acc(s['output']);dd=(q[1:]*q[:-1]).sum(1)
                if (dd<0).any(): sauts+=(dd<0).sum();print('   saut signe',m,l,a,g.N[c['target']['node']]['name'],np.nonzero(dd<0)[0][:5])
                maxang=max(maxang,np.degrees(2*np.arccos(np.clip(np.abs(dd).min(),0,1))))
        ncl=max(len(g0.acc(s['input'])) for s in A['samplers']);t0=min(float(g0.acc(s['input'])[0,0]) for s in A['samplers'])
        inter=set(s.get('interpolation','LINEAR') for s in A['samplers'])
        # image 0 vs repos
        W0=g0.monde({});W1=g0.monde({a:0.0});noeuds=[c['target']['node'] for c in A['channels']]
        dep=max((np.linalg.norm(W0[i]-W1[i]),g0.N[i]['name']) for i in noeuds)
        print('%s %s : duree %.3f s, t0 %.4f, %d cles, %s, sauts %d, pas max %.1f deg ; ecart repos/image0 %.5f (%s)'%(m,a,D,t0,ncl,inter,sauts,maxang,*dep))
        # niveaux
        for f in (0,.25,.5,.75,1):
            WM=[g.monde({a:f}) if a in g.anims else None for g in gs]
            for l in range(1,n):
                if WM[l] is None: continue
                pire=(0,'')
                for nom,i in g0.idx.items():
                    if nom in gs[l].idx:
                        j=gs[l].idx[nom];e=np.abs(WM[0][i]-WM[l][j]).max()
                        if e>pire[0]: pire=(e,nom)
                if pire[0]>1e-4: print('     LOD%d f=%.2f ecart %.5f m %s'%(l,f,*pire))
