"""Une seule fois, 25/12 7 h 30 : remet dans travail/jeu la bouche GAU_034, son cadre et l'axe POR_013, repris de travail/jeu_avant (meme depot de la coque, 24/12 23 h 09), que porte.retire avait otes a 7 h 03."""
import sys,json,os,shutil,numpy as np; sys.path[:0]=['outils','../socle']; import gltf_ecrit, porte
A,B='travail/jeu_avant','travail/jeu'; NOMS=['POR_013','GAU_034_CADRE','GAU_034']
if not os.path.exists('travail/jeu_0730'): shutil.copytree(B,'travail/jeu_0730')
for q in range(5):
    fa,fb=['%s/model/TBM960_COCKPIT_LOD%d.gltf'%(x,q) for x in (A,B)]; a,b=gltf_ecrit.Doc(fa),gltf_ecrit.Doc(fb); Na={n['name']:(i,n) for i,n in enumerate(a.j['nodes'])}; Nb={n['name']:i for i,n in enumerate(b.j['nodes'])}; L=[x for x in NOMS if x in Na]
    if not L or 'POR_013' in Nb: print(q,'rien',L); continue
    par={c:n['name'] for n in a.j['nodes'] for c in n.get('children',[])}; nv={}
    for x in L:
        i,n=Na[x]; m={k:json.loads(json.dumps(v)) for k,v in n.items() if k not in('children','mesh')}
        if 'mesh' in n and x!='POR_013':
            P=[]
            for p in a.j['meshes'][n['mesh']]['primitives']:
                mat=a.j['materials'][p['material']]['name']; k=next(i for i,z in enumerate(b.j['materials']) if z['name']==mat)
                na={w:v for w,v in a.j['accessors'][p['indices']].items()}; at={}
                for w,v in p['attributes'].items(): i2=b.ajoute(a.D[v],w=='POSITION',34962); [b.j['accessors'][i2].__setitem__('normalized',True)] if a.j['accessors'][v].get('normalized') else None; at[w]=i2
                P.append({**{w:v for w,v in p.items() if w not in('attributes','indices','material')},'attributes':at,'indices':b.ajoute(a.D[p['indices']],False,34963),'material':k})
            b.j['meshes'].append({'name':x,'primitives':P}); m['mesh']=len(b.j['meshes'])-1
        nv[x]=len(b.j['nodes']); b.j['nodes'].append(m); Nb[x]=nv[x]; b.j['nodes'][Nb[par[i]]].setdefault('children',[]).append(nv[x])
    for an in a.j.get('animations',[]):
        C=[c for c in an['channels'] if a.j['nodes'][c['target']['node']]['name'] in L]
        if not C: continue
        assert len(C)==len(an['channels']); S=[];K=[]
        for c in C: s=an['samplers'][c['sampler']]; S.append({**s,'input':b.ajoute(a.D[s['input']],True),'output':b.ajoute(a.D[s['output']])}); K.append({'sampler':len(S)-1,'target':{'node':Nb[a.j['nodes'][c['target']['node']]['name']],'path':c['target']['path']}})
        b.j.setdefault('animations',[]).append({**{w:v for w,v in an.items() if w not in('channels','samplers')},'channels':K,'samplers':S})
    b.purge(); b.ecrit(fb); print(q,L)
bon=lambda k: any(k==x or k.startswith(x+'_') for x in ('POR_013','GAU_034'))
for f in ('noeuds.json','animations.json','mouvements.json'):
    x,y=[json.load(open('%s/%s'%(d,f),encoding='utf-8')) for d in (A,B)]
    if isinstance(x,dict): n=[k for k in x if bon(k) and k not in y]; y.update({k:x[k] for k in n})
    else: n=[v for v in x if bon(str(v.get('noeud',''))) and v not in y]; y+=n
    open('%s/%s.neuf'%(B,f),'w',encoding='utf-8',newline='\n').write(json.dumps(y,ensure_ascii=False,indent=1)); os.replace('%s/%s.neuf'%(B,f),'%s/%s'%(B,f)); print(f,len(n))
