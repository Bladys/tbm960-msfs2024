# aretes.py -- fichier.blend NOM x0 x1 y0 y1 a0 a1 : faces et aretes vives d'une piece dans une boite (repere H)
import sys, bpy, bmesh, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); o=bpy.data.objects[A[1]]; b=[float(x) for x in A[2:8]]; bm=bmesh.new(); bm.from_mesh(o.data); I=.0254
h=lambda v:(v.co.x/I, v.co.z/I, -v.co.y/I)
M=np.array(o.matrix_world); print("matrice identite",np.allclose(M,np.eye(4)))
ok=lambda p: b[0]<=p[0]<=b[1] and b[2]<=p[1]<=b[3] and b[4]<=p[2]<=b[5]
n=0
for e in bm.edges:
    p,q=h(e.verts[0]),h(e.verts[1])
    if ok(p) and ok(q):
        an=np.degrees(e.calc_face_angle(0)) if len(e.link_faces)==2 else -1
        if not e.smooth or an>20 or an<0: print("ARETE vive" if not e.smooth else "arete","angle %.1f"%an,np.round(p,3),np.round(q,3)); n+=1
print("FACES",sum(1 for f in bm.faces if all(ok(h(v)) for v in f.verts)),"aretes signalees",n)
for f in bm.faces:
    P=[h(v) for v in f.verts]
    if any(ok(p) for p in P) and (f.calc_area()/I**2<.01 or len(P)>5): print("FACE %d sommets aire %.5f"%(len(P),f.calc_area()/I**2),np.round(P[:6],2).tolist())
