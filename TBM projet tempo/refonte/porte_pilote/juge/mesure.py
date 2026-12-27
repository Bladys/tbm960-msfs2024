import bpy, sys, bmesh
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); IN=.0254
H=lambda p: (p.x/IN, p.z/IN, -p.y/IN)
def parts(bm):
    vu=set()
    for v in bm.verts:
        if v in vu: continue
        s=[v]; vu.add(v); g=[]
        while s:
            a=s.pop(); g.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in vu: vu.add(b); s.append(b)
        yield g
for nom in ("PP_VOYANTS_VERRE",):
    o=bpy.data.objects[nom]; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for g in parts(bm):
        P=[o.matrix_world@v.co for v in g]; c=sum(P,Vector())/len(P); r=max((p-c).length for p in P)/IN
        print("MES", nom, "centre H=(%.1f, %.1f, %.1f)"%H(c), "diametre %.1f mm"%(2*r*25.4))
# aretes libres de l'habillage gris pres du montant arriere bas
o=bpy.data.objects["PP_HABILLAGE_GRIS"]; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
B=[e for e in bm.edges if e.is_boundary]; sel=[]
for e in B:
    c=H(o.matrix_world@((e.verts[0].co+e.verts[1].co)/2))
    if c[2]<-143 and 6<c[1]<14: sel.append((c, e.calc_length()/IN))
print("MES aretes libres HABILLAGE_GRIS total", len(B), "; pres du montant arriere (z<-143, 6<y<14):", len(sel), "longueur %.1f in"%sum(l for _,l in sel))
for c,l in sorted(sel,key=lambda t:-t[1])[:6]: print("MES  arete (%.2f, %.2f, %.2f) l=%.2f in"%(c+(l,)))
