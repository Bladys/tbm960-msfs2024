import sys, os
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/porte_pilote/src")
import file_attente, bpy, numpy as np, bmesh
A=sys.argv[sys.argv.index("--")+1:]
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); t=0; L=[]
    for o in bpy.data.objects:
        if o.type=="MESH" and (o.name.startswith("PP_") or "_PP_" in o.name or o.name.startswith("pp_")): o.data.calc_loop_triangles(); L.append((len(o.data.loop_triangles),len(o.data.polygons),o.name)); t+=L[-1][0]
    print("##",f,t); print(" ; ".join("%s %d/%d"%(n,a,b) for a,b,n in sorted(L,reverse=True)))
    o=bpy.data.objects.get("PP_GACHES"); b=bmesh.new(); b.from_mesh(o.data); E=[e for e in b.edges if len(e.link_faces)<2]; print("aretes ouvertes",len(E)); vu=set(); 
    for e in E:
        if e in vu: continue
        pile=[e]; vu.add(e); G=[]
        while pile:
            k=pile.pop(); G.append(k)
            for v in k.verts:
                for m in v.link_edges:
                    if m not in vu and len(m.link_faces)<2: vu.add(m); pile.append(m)
        P=np.array([v.co for k in G for v in k.verts])/.0254; print("  boucle",len(G),"centre",np.round([P[:,0].mean(),P[:,2].mean(),-P[:,1].mean()],2),"taille",np.round(np.ptp(P,axis=0),3),"mat",o.data.materials[G[0].link_faces[0].material_index].name if G[0].link_faces else "")
