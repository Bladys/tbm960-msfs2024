# aretes ouvertes, multiples et sommets seuls : ou sont-ils ? (repere du nez, pouces)
import bpy, bmesh, sys, collections
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); noms=A[1:]
for o in sorted((o for o in bpy.data.objects if o.type=="MESH" and "os" in o),key=lambda o:o.name):
    if noms and o.name not in noms: continue
    b=bmesh.new(); b.from_mesh(o.data); h=lambda v:(v.x/.0254,v.z/.0254,-v.y/.0254)
    ko=[e for e in b.edges if len(e.link_faces)!=2]
    if not ko: b.free(); continue
    g={v:v for e in ko for v in e.verts}
    def r(a):
        while g[a] is not a: a=g[a]
        return a
    for e in ko:
        a,c=r(e.verts[0]),r(e.verts[1])
        if a is not c: g[a]=c
    L=collections.defaultdict(list)
    for e in ko: L[r(e.verts[0])].append(e)
    print(o.name,len(ko),"aretes,",len(L),"groupes")
    for k,E in L.items():
        P=[h(v.co) for e in E for v in e.verts]; n=len(P); print("   %3d aretes  centre (%.2f %.2f %.2f)  taille %.3f  faces par arete %s"%(len(E),*[sum(p[i] for p in P)/n for i in range(3)],max(max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)),collections.Counter(len(e.link_faces) for e in E)))
    b.free()
