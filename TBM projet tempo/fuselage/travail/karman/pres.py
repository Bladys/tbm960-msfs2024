# maillage autour d'un point : sommets, aretes (vives ou non, angle), normales de coin
import sys, bpy, numpy as np, bmesh
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I=.0254; o=bpy.data.objects[a[1]]; me=o.data; c=np.array([float(x) for x in a[2].split(",")]); r=float(a[3])
V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); S=np.linalg.norm(X-c,axis=1); K=[i for i in np.argsort(S) if S[i]<r]
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); h=lambda n: (round(n[0],3),round(n[2],3),round(-n[1],3)); cn=me.corner_normals; mats=[m.name for m in me.materials]
coin={}
for p in me.polygons:
    for l in p.loop_indices: coin.setdefault(me.loops[l].vertex_index,{}).setdefault(h(cn[l].vector),[]).append(p.index)
for i in K:
    v=bm.verts[i]; print("SOMMET",i,X[i].round(3).tolist(),"normales",[(k,len(q),sorted({mats[me.polygons[f].material_index] for f in q})) for k,q in coin.get(i,{}).items()])
    for e in v.link_edges:
        w=e.other_vert(v); L=e.link_faces; g=np.degrees(e.calc_face_angle(0)) if len(L)==2 else -1
        if e.smooth and g<12: continue
        print("    vers",w.index,X[w.index].round(3).tolist(),"%.2f po"%(e.calc_length()/I),"angle %.0f"%g,"doux" if e.smooth else "VIF",[h(f.normal) for f in L])
