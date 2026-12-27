# coupe plane d'un ensemble : coupe.py -- <blend> a|x|y valeur u0 u1 v0 v1 sortie.json [noms...]  ; repere H, en pouces ; segments par piece (le dessin est fait par coupe_dessin.py)
import sys, json; sys.dont_write_bytecode=True
import bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); ax={"x":0,"y":1,"a":2}[A[1]]; val=float(A[2]); u0,u1,v0,v1=map(float,A[3:7]); iu,iv={0:(2,1),1:(2,0),2:(0,1)}[ax]; R={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    if len(A)>8 and not any(o.name.startswith(n) for n in A[8:]): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); T=c[t]; d=T[:,:,ax]-val; s=d>0; m=s.any(1)&~s.all(1); L=[]
    for q,e in zip(T[m],d[m]):
        P=[q[i]+(q[(i+1)%3]-q[i])*e[i]/(e[i]-e[(i+1)%3]) for i in range(3) if (e[i]>0)!=(e[(i+1)%3]>0)]
        if len(P)==2 and max(P[0][iu],P[1][iu])>u0 and min(P[0][iu],P[1][iu])<u1 and max(P[0][iv],P[1][iv])>v0 and min(P[0][iv],P[1][iv])<v1: L.append([float(P[0][iu]),float(P[0][iv]),float(P[1][iu]),float(P[1][iv])])
    if L: R[o.name]=L
json.dump(dict(cadre=[u0,u1,v0,v1],titre="%s = %g"%(A[1],val),R=R),open(A[7],"w")); print({k:len(v) for k,v in R.items()})
