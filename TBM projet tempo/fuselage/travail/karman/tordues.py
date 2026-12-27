# facettes dont l'orientation vraie s'ecarte de la normale d'ombrage : marches et plis caches
import sys, bpy, numpy as np
a=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); I=.0254; lim=float(a[1]) if len(a)>1 else 14
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type!="MESH" or not (o.name.startswith("KARMAN_CARENAGE_A") or o.name.startswith("KARMAN_CARENAGE_DE") or o.name.startswith("KARMAN_COIN_C") or o.name.startswith("KARMAN_PORTE_OXY_P")): continue
    me=o.data; V=np.array([v.co[:] for v in me.vertices])/I; X=np.stack([V[:,0],V[:,2],-V[:,1]],1); h=lambda n: np.array([n[0],n[2],-n[1]]); cn=me.corner_normals; mats=[m.name.split(".")[0] for m in me.materials]; L=[]
    for p in me.polygons:
        m=mats[p.material_index]; N=np.array([h(cn[l].vector) for l in p.loop_indices]); n=N.mean(0); n/=np.linalg.norm(n); g=np.degrees(np.arccos(np.clip(n@h(p.normal),-1,1))); ar=p.area/I/I
        if g>lim and m=="fuselage_ext" and ar>2e-4: c=X[list(p.vertices)].mean(0); L.append((g*np.sqrt(ar),g,ar,c.round(2).tolist()))
    L.sort(reverse=True); print("TORDUE %-28s %3d"%(o.name,len(L)),["%.0f deg %.4f po2 (%.1f,%.1f,%.1f)"%(g,ar,*c) for _,g,ar,c in L[:14]])
