# choc_det.py : detail des penetrations d'un couple, etat par etat (blender) : -- fichier.blend A B [min=.02]
import sys, os
S_="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"; sys.path.insert(0,S_); sys.dont_write_bytecode=True
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); MIN=float(next((a[4:] for a in A if a.startswith("min=")),".02")); prs=[a.split(":") for a in A[1:] if ":" in a]
def lit(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    # points supplementaires : milieux des aretes et centres
    s=np.vstack([c,(c[t[:,0]]+c[t[:,1]])/2,(c[t[:,1]]+c[t[:,2]])/2,(c[t[:,2]]+c[t[:,0]])/2,c[t].mean(1)]); return dict(os=o["os"],co=s,arbre=BVHTree.FromPolygons(c.tolist(),t.tolist()),lo=c.min(0),hi=c.max(0))
D=[]
for d in (-26,-20,-14,-7,0,8,16,25,35): D.append(("dir %d"%d,dict(direction=d,tab_dir=-.27*d)))
for d in (30,20,10,5,-5,-10): D.append(("prof %d"%d,dict(profondeur=d,tab_prof=-.67*d)))
def dedans(b,v):
    n=0; o=Vector(v); di=Vector((.3713,.7319,.5714)).normalized()
    while n<60:
        h=b["arbre"].ray_cast(o,di)
        if h[0] is None: break
        n+=1; o=h[0]+di*1e-4
    return n%2
for A_,B_ in prs:
    p,q=lit(A_),lit(B_); print("==",A_,B_)
    for nom,et in D:
        M=K.etat(**et); G={g:np.linalg.inv(M[g]) for g in (p["os"],q["os"])}; L=[]
        for a,b,s in ((p,q,"a dans b"),(q,p,"b dans a")):
            R=G[b["os"]]@M[a["os"]]; c=a["co"]@R[:3,:3].T+R[:3,3]; m=np.all((c>b["lo"]-.01)&(c<b["hi"]+.01),1)
            for v in c[m]:
                r=b["arbre"].find_nearest(Vector(v)); d=(Vector(v)-r[0]).dot(r[1])
                if d<-MIN and dedans(b,v): L.append((-d,s,((M[b["os"]]@np.r_[v,1.0])[:3]).round(2).tolist()))
        L.sort(reverse=True); print("  %-9s %d points"%(nom,len(L)),"; ".join("%.3f %s %s"%x for x in L[:5]))
