"""Trajet du bouchon d'huile (CHEMIN_BOUCHON d'articulations.py) devant la porte gauche ouverte : jeu le plus faible. Lecture seule."""
import bpy, sys, json, re, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254; bpy.ops.wm.open_mainfile(filepath=A[0]); B=bpy.data.objects; SC=bpy.context.scene
import ast
ch=next(ast.literal_eval(n.value) for n in ast.parse(open(A[1]+"/articulations.py",encoding="utf-8").read()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="CHEMIN_BOUCHON"); print("chemin",ch)
def V(o):
    me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); M=np.array(o.matrix_world); return (v@M[:3,:3].T+M[:3,3])/IN, [tuple(q.vertices) for q in me.loop_triangles]
P=json.loads(SC["portes"])["1"]; b=lambda q:np.array((q[0],-q[2],q[1]),float); pt,ax=b(P["point"]),b(P["axe"]); R=np.array(Matrix.Rotation(np.radians(-P["angle"]),3,Vector(ax)))
T_=P["tirant"]; piv,axt,dr=b(T_["pivot"]),b(T_["axe"]),b(T_["direction"]); Rt=np.array(Matrix.Rotation(np.radians(T_["angle"]),3,Vector(axt)))
arb={}
for n in ("PORTE_G","PORTE_G_INT","VIS_PORTE_G","FERRURE_TIRANT_G","TIRANT_G","TIGE_G"):
    v,f=V(B[n])
    if n.startswith("TIGE"): v=v+dr*T_["course"]
    if n.startswith("TI"): v=(v-piv)@Rt.T+piv
    arb[n]=BVHTree.FromPolygons([tuple(q) for q in (v-pt)@R.T+pt],f)
for n in ("BANDE_CENTRALE","POUTRE_CENTRALE","CADRE_PORTES","JOINT_ROUGE","BATI_MOTEUR"): v,f=V(B[n]); arb[n]=BVHTree.FromPolygons([tuple(q) for q in v],f)
noms=[o.name for o in B if "BOUCHON" in o.name]; print("objets bouchon",noms)
o=B["BOUCHON_HUILE"]; me=o.data; v,_=V(o); keep=set()
for p in me.polygons:
    if me.materials[p.material_index].name.split(".")[0]!="fonte_sombre": keep.update(p.vertices)
v=v[sorted(keep)]; print("bouchon mobile de",v.min(0).round(2),"a",v.max(0).round(2),"(x, -a, y)")
lisse=lambda a,b_,i:(lambda x:x*x*(3-2*x))(min(1.0,max(0.0,(i-a)/(b_-a)))); pire={}
for im in range(28,99,2):
    d_=sum((b(d)*lisse(p[0],p[1],im) for d,p in ch),np.zeros(3)); X=v+d_
    for n,t_ in arb.items():
        for q in X[::2]:
            d=t_.find_nearest(Vector(q))[3]
            if d is not None and d<pire.get(n,(9e9,))[0]: pire[n]=(d,im,q)
print("arrivee",d_.round(2))
for n,(d,im,q) in sorted(pire.items(),key=lambda e:e[1][0]): print("JEU %-18s %.2f in a l'image %d vers (x %.1f, y %.1f, s %.1f)"%(n,d,im,q[0],q[2],q[1]-3.85))
print("fini")
