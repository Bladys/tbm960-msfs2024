# bl : objets proches de la prise dans mecanisme_essai.blend et pieces6_porte.blend (repere H, po)
import bpy, numpy as np, pickle, sys
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"; out={}
for f in ("mecanisme_essai","pieces6_porte"):
    bpy.ops.wm.open_mainfile(filepath=T+"sortie/%s.blend"%f)
    dg=bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); v=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); m=np.array(o.matrix_world); v=v@m[:3,:3].T+m[:3,3]; h=np.c_[v[:,0],v[:,2],-v[:,1]]/.0254
        t=np.array([x.vertices[:] for x in me.loop_triangles]); 
        if len(h)==0: continue
        g=(h[:,2]<-123)&(h[:,2]>-136)&(h[:,1]>17)&(h[:,1]<26)&(h[:,0]>17)
        print(f,o.name,o.get("groupe"),len(t),"pres" if g.any() else "",[x.name for x in o.data.materials][:4]); out[f+"/"+o.name]=(h,t,[x.name for x in o.data.materials])
pickle.dump(out,open(T+"src/travail_prise/objets.pkl","wb"))
