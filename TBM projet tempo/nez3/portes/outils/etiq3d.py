"""Pose les deux etiquettes sur la face interne de la porte gauche dans une copie de moteur0.blend, pour les voir par les cameras de la video ; controle aussi charniere contre poutre."""
import bpy, sys, numpy as np, math
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,A[1]); import pieces_capot as PC, pieces_alentour as PA, atlas as AT, decors as DE; from formes import repere
bpy.ops.wm.open_mainfile(filepath=A[0]); o=bpy.data.objects["PORTE_G_INT"]
for d in DE.DECORS:
    if d["sur"]!="PORTE_G_INT": continue
    l=PC.abscisse(d["s"],x=d["u"]); n=PC.normale(d["s"],l,1); q=AT.pose_decor(o,d,repere(PC.pt(d["s"],l,1,PC.EP),-n,(0,0,-1))); m=q.data.materials[0]; m.use_nodes=True; T=m.node_tree; b=next(x for x in T.nodes if x.type=="BSDF_PRINCIPLED"); t=T.nodes.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(A[2]+"/"+d["nom"]+".png"); t.image.pack(); u=T.nodes.new("ShaderNodeUVMap"); u.uv_map="DECOR"; T.links.new(u.outputs[0],t.inputs[0]); T.links.new(t.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.4
    bpy.ops.object.select_all(action="DESELECT"); q.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); print("etiquette",d["nom"],"l %.2f"%l)
def arb(p):
    V,F=p.v,[]
    for f in p.f:
        for k in range(1,len(f)-1): F.append((int(f[0]),int(f[k]),int(f[k+1])))
    return np.array(V,float),F
P=PA.longeron(); vp,fp=arb(P); bp=BVHTree.FromPolygons([tuple(x) for x in vp],fp)
for nom,p in (("feuille",PC.feuille_charniere(1)),("reste",PC.raidisseurs(1))):
    v,f=arb(p)
    for a in (0,20,40,60,86):
        X=PC.tourne_porte(v,1,a); r=BVHTree.FromPolygons([tuple(x) for x in X],f).overlap(bp); z=np.array([X[list(f[i])].mean(0) for i,_ in r]) if r else None
        print("CHARN",nom,a,len(r),"" if z is None else "x %.2f a %.2f  s %.1f a %.1f"%(z[:,0].min(),z[:,0].max(),(-3.85-z[:,2]).min(),(-3.85-z[:,2]).max()))
bpy.ops.wm.save_as_mainfile(filepath=A[3],copy=True); print("fini")
