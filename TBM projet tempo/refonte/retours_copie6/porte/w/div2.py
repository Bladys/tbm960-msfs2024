import bpy,sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/coque/sortie/coque_final.blend"
bpy.ops.wm.open_mainfile(filepath=T,load_ui=False)
for o in bpy.data.objects:
    if o.type!="MESH": continue
    V=np.array([o.matrix_world@v.co for v in o.data.vertices]); H=np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254
    if o.name.startswith("DIV"): print(o.name,len(o.data.polygons),H.min(0).round(2),H.max(0).round(2),[m.name for m in o.data.materials],np.array(o.matrix_world).round(3).tolist(),list(o.data.keys()),list(o.keys()), o.parent)
