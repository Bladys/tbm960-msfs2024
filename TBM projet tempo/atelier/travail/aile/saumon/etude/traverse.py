"""croisements reels (triangle contre triangle) entre les pieces du saumon et celles des voisins, dans les etats de l'aileron ; collisions.py compte a tort comme contact ce qui est derriere une coque ouverte"""
import sys, os
A=sys.argv[sys.argv.index("--")+1:]; sys.path[:0]=[A[1],A[2]]; sys.dont_write_bytecode=True
import chemin, famille as FA, bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; S=[]; V=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_") or "os" not in o or o["os"] in K.CHAINES: continue
    if o.get("cote","")=="d": continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t)
    if len(t): (S if o.get("module","")=="saumon" else V).append((o.name,o["os"] if o["os"] in K.GROUPES else FA.RACINE,c,t.reshape(-1,3)))
E=FA.JEUX["aileron"]; vus={}
for nom,et in E:
    M=K.etat(**et)
    def pose(p): R=M.get(p[1]); return p[2] if R is None else p[2]@np.array(R)[:3,:3].T+np.array(R)[:3,3]
    TS=[(p,pose(p)) for p in S]; lo=np.min([c.min(0) for _,c in TS],0); hi=np.max([c.max(0) for _,c in TS],0); BS=[(p,c,BVHTree.FromPolygons(c.tolist(),p[3].tolist())) for p,c in TS]
    for q in V:
        d=pose(q)
        if (d.max(0)<lo-.1).any() or (d.min(0)>hi+.1).any(): continue
        b=BVHTree.FromPolygons(d.tolist(),q[3].tolist())
        for p,c,a in BS:
            r=a.overlap(b)
            if r:
                P=np.concatenate([d[q[3][j]] for _,j in r]); k=(p[0],q[0]); n=len(r)
                if n>vus.get(k,(0,))[0]: vus[k]=(n,nom,P.mean(0).round(2).tolist(),P.min(0).round(2).tolist(),P.max(0).round(2).tolist())
for k,v in sorted(vus.items(),key=lambda x:-x[1][0]): print("RES",k,v)
print("RES fin",len(vus),"couples ; etats",[n for n,_ in E])
