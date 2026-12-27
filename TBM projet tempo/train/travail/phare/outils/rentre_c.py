# garde de chaque piece livree au-dessus de la face exterieure des trappes, train rentre ; et saillie devant le plan de la glace de K
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import bpy, numpy as np, math, cotes_train as K, peau_ventre as PV
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); J=K.etat(0.0,None,0.0,0.0)["JAMBE"]; inv=np.linalg.inv(K.T2H); i_=math.radians(K.PHARE_INCL); n=np.array([0,-math.sin(i_),math.cos(i_)]); o_=np.array(K.PHARE_T); L=[]
for o in bpy.data.objects:
    if o.type!="MESH" or not o.name.startswith("PHARE_"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; h=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; t=h@inv[:3,:3].T+inv[:3,3]; r=h@J[:3,:3].T+J[:3,3]
    g=np.array([-(q-PV.point_peau(q[0],q[2]))@PV.normale_peau(q[0],q[2]) for q in r]); k=g.argmin(); d=(t-o_)@n; w=(t-o_)-d[:,None]*n; print("GARDE %-16s mini %.2f in en x %.1f a %.1f ; saillie devant la glace %+.3f ; rayon maxi %.2f"%(o.name,g[k],r[k][0],r[k][2],d.max(),np.linalg.norm(w,axis=1).max()))
