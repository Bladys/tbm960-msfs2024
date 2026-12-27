import bpy,sys,os,math
import numpy as np
a=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=os.path.join(a[0],"TBM960_ENSEMBLE.blend"),load_ui=False)
for n in ("ROUE_PNEU","BAS_PISTON","ROUE_FLOUE"):
    for o in bpy.data.objects:
        if o.type=="MESH" and o.name.startswith(n):
            V=np.array([tuple((o.matrix_world@v.co)/.0254) for v in o.data.vertices]); c=(V.max(0)+V.min(0))/2; d=V-c
            r=np.hypot(d[:,1],d[:,2]); ang=np.degrees(np.arctan2(d[:,2],d[:,1])); k=r>r.max()-.03; u=np.unique(np.round(ang[k],1)); print("COMPTE",o.name,"cache" if o.hide_render else "visible",len(o.data.polygons),"faces ; rayon",round(r.max(),2),"crans au rayon max",len(u),"centre",c.round(2).tolist())
