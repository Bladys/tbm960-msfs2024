# faces du fond de lacage : normales de face, normales de coin, aretes vives, matiere
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); o=bpy.data.objects["PUITS_JOINT_LACE"]; me=o.data; IN=.0254
co=np.array([v.co for v in me.vertices])/IN; print("sommets",len(co),"matieres",[m.name for m in me.materials],"attr",[(x.name,x.domain,x.data_type) for x in me.attributes])
n=0
for f in me.polygons:
    p=co[list(f.vertices)]; H=np.stack([p[:,0],p[:,2],-p[:,1]],1); s=H.max(0)-H.min(0)
    if s[1]>5 and s[2]>.5 and s[0]<.02:
        n+=1; print("face",np.round(H.min(0),3),np.round(H.max(0),3),"n",[round(q,3) for q in f.normal],"lisse",f.use_smooth,"coins",[[round(q,2) for q in me.corner_normals[l].vector] for l in f.loop_indices],"m",f.material_index)
print(n)
