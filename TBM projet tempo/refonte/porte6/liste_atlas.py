import bpy,collections; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/"; bpy.ops.wm.open_mainfile(filepath=D+"fus/fus1.blend"); C=collections.defaultdict(list)
for o in bpy.data.objects:
    if o.type=="MESH" and len(o.data.polygons):
        c=[o.matrix_world@v.co for v in list(o.data.vertices)[::max(1,len(o.data.vertices)//200)]]; z=-sum(v.y for v in c)/len(c)
        C[o.get("atlas")].append((round(z,1),o.name))
for k,v in sorted(C.items(),key=lambda q:str(q[0])): print("R",k,len(v),[n for z,n in v if -4.2<z<-2.6][:40])
