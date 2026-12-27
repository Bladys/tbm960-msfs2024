# croisements reels de surfaces (triangle contre triangle) entre les pieces de la roue et les autres, dans plusieurs etats : insensible aux coques ouvertes
import sys, os; sys.dont_write_bytecode=True
CO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','commun'); sys.path.insert(0,os.path.normpath(CO))
import chemin, famille as FA, file_attente, bpy, numpy as np
from mathutils.bvhtree import BVHTree
import mouvement as K
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); Q=dict(a.split('=',1) for a in A[1:]); P=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('ETIQUETTE_') or 'os' not in o or o['os'] in K.CHAINES: continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
    if len(t): P.append(dict(nom=o.name,os=o['os'] if o['os'] in K.GROUPES else FA.RACINE,mod=o.get('module',''),cote=o.get('cote',''),co=c,tri=t))
E=[('repos',{})]
if 'roue' in Q: n=int(Q['roue']); E=[('roue %.1f deg'%(360.*k/n/float(Q.get('div',1))),dict(roue=k/n/float(Q.get('div',1)))) for k in range(n)]
if 'train' in Q: E+=[('train %.2f'%v,dict(train=v)) for v in (.1,.2,.3,.4,.5,.6,.65,.7,.75,.8,.85,.9,.95,1.)]
if 'amorti' in Q: E+=[('amorti %.2f'%v,dict(amorti=v)) for v in (.25,.5,.75,1.)]
vus={}; dedans=[p for p in P if p['mod']=='roue_princ']; autres=[p for p in P if p['mod']!='roue_princ']
for nom,et in E:
    M=K.etat(**et); cache={g for g,f in FA.CACHES.items() if f({**K.CLES,**et})}; W={}
    for p in P:
        if p['os'] in cache or p['cote']=='d': continue
        c=p['co']@M[p['os']][:3,:3].T+M[p['os']][:3,3]; W[p['nom']]=(c,BVHTree.FromPolygons(c.tolist(),p['tri'].tolist()),c.min(0),c.max(0),p)
    for i,p in enumerate(dedans):
        for q in (dedans[i+1:] if 'interne' in Q or 'roue' in Q else [])+(autres if 'interne' not in Q else []):
            if p['nom'] not in W or q['nom'] not in W: continue
            if p['os']==q['os'] and nom!=E[0][0]: continue
            if 'roue' in Q and p['os']==q['os'] and 'fixes' not in Q: continue
            a,b=W[p['nom']],W[q['nom']]
            if (a[2]>b[3]).any() or (b[2]>a[3]).any(): continue
            L=a[1].overlap(b[1])
            if L:
                u=np.unique([x[0] for x in L]); v=np.unique([x[1] for x in L]); m=a[0][p['tri'][u]].mean(1); s=np.concatenate([a[0][p['tri'][u]].reshape(-1,3),b[0][q['tri'][v]].reshape(-1,3)])
                lo=np.maximum(a[0][p['tri'][u]].reshape(-1,3).min(0),b[0][q['tri'][v]].reshape(-1,3).min(0)); hi=np.minimum(a[0][p['tri'][u]].reshape(-1,3).max(0),b[0][q['tri'][v]].reshape(-1,3).max(0)); vus.setdefault((p['nom'],q['nom']),[]).append((len(L),nom,m.mean(0),lo,hi))
for (a,b),L in sorted(vus.items(),key=lambda kv:-max(x[0] for x in kv[1])):
    w=max(L,key=lambda x:x[0]); print('CROISE %-22s %-24s %4d couples a %-16s vers (%.2f, %.2f, %.2f) zone (%.2f %.2f %.2f)-(%.2f %.2f %.2f) | %d etat(s) : %s'%(a,b,w[0],w[1],*w[2],*w[3],*w[4],len(L),', '.join(x[1] for x in L[:7])))
print('RESULTAT croisements :',len(vus),'couple(s),',len(E),'etat(s)')
