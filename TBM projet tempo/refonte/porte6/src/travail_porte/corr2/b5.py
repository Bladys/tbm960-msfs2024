import bpy,sys,numpy as np,glob; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
np.set_printoptions(suppress=True,linewidth=200,precision=2)
for f in [T+"cockpit_d/zones/coque/sortie/coque_bas.blend",T+"refonte/porte6/src/poste/coque/sortie/coque_plafond.blend"]:
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if "032" in o.name and o.type=="MESH":
            M=np.array(o.matrix_world); V=np.array([v.co[:] for v in o.data.vertices])@M[:3,:3].T+M[:3,3]; V=np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254
            print(f.split("/")[-1],o.name,len(V),sum(len(p.vertices)-2 for p in o.data.polygons),V.min(0),V.max(0),{m.name for m in o.data.materials},o.get("noeud"),dict(o).keys() if o.name.endswith("FIXE") else "")
            if o.name=="SUP_032_01_FIXE":
                # composantes
                import collections; n=len(V); par=list(range(n))
                def r(x):
                    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
                    return x
                for e in o.data.edges: par[r(e.vertices[0])]=r(e.vertices[1])
                C=collections.defaultdict(list); [C[r(i)].append(i) for i in range(n)]
                for L in C.values(): X=V[L]; q,e=K.vers_carte(X); print("   comp",len(L),X.min(0),X.max(0),"e",e.min(),e.max())
