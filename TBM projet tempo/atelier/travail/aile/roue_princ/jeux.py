# jeu le plus petit entre la roue (pneu, jante, frein) et les autres modules, selon l'etat du train
import sys, os; sys.dont_write_bytecode=True
CO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','commun'); sys.path.insert(0,os.path.normpath(CO))
import chemin, famille as FA, file_attente, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import mouvement as K
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); P=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.name.startswith('ETIQUETTE_') or 'os' not in o or o['os'] in K.CHAINES: continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3)
    if len(t) and o.get('cote','')!='d': P.append(dict(nom=o.name,os=o['os'] if o['os'] in K.GROUPES else FA.RACINE,mod=o.get('module',''),co=c,tri=t,arbre=BVHTree.FromPolygons(c.tolist(),t.tolist())))
D=[p for p in P if p['mod']=='roue_princ' and p['nom'] in ('ROUEP_PNEU','ROUEP_JANTE_INT','ROUEP_JANTE_EXT','ROUEP_FREIN_CORPS','ROUEP_BOUCHON','ROUEP_COUDE','ROUEP_VALVE','ROUEP_PURGEUR','ROUEP_CLAVETTES')]; O=[p for p in P if p['mod']!='roue_princ']
for v in (0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1.):
    M=K.etat(train=v); G={g:np.linalg.inv(m) for g,m in M.items()}; L=[]
    for p in D:
        for q in O:
            if p['os']=='COULISSE' and q['os'] in ('COULISSE','FLEXIBLE_FREIN'): continue
            if p['os']=='ROUE' and q['nom'].startswith('JAMBE_FLEX'): continue
            R=G[q['os']]@M[p['os']]; c=(p['co']@R[:3,:3].T+R[:3,3]); lo,hi=q['co'].min(0)-1.5,q['co'].max(0)+1.5; m=np.all((c>lo)&(c<hi),1); best=9.
            for x in c[m][::2]:
                r=q['arbre'].find_nearest(Vector(x),1.5)
                if r[0] is not None and r[3]<best: best=r[3]; ou=M[q['os']]@np.r_[x,1.]
            if best<1.5: L.append((best,p['nom'],q['nom'],np.round(ou[:3],1).tolist()))
    L.sort(key=lambda x:x[0]); print('train %.1f :'%v,' ; '.join('%s/%s %.2f %s'%(a[6:],b,d,o) for d,a,b,o in L[:5]))
