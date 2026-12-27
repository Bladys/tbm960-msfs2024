# blender --background --python voir_meca.py -- <etape1.blend> <dossier images> [croise] [vues]
import sys, os, math, re
sys.dont_write_bytecode=True
import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254
SRC="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/helice/src/"
bpy.ops.wm.open_mainfile(filepath=A[0]); SC=bpy.context.scene
if "croise" in A[2:]:
    M=[o for o in bpy.data.objects if o.type=="MESH" and o["groupe"]!="CONE"]
    cone=[o for o in bpy.data.objects if o.type=="MESH" and o["groupe"]=="CONE"]
    def arbre(o,dg):
        e=o.evaluated_get(dg); me=e.to_mesh(); W=np.array(e.matrix_world); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        t=BVHTree.FromPolygons(co.tolist(),[tuple(p.vertices) for p in me.polygons],epsilon=0); e.to_mesh_clear(); return t,co.min(0),co.max(0)
    vus={}
    for b in (86.1,78,70,62,54,46,38.4,30,19.5,10,0,-9.3):
        f=90-b; SC.frame_set(int(math.floor(f)),subframe=f-math.floor(f)); dg=bpy.context.evaluated_depsgraph_get(); dg.update()
        T={o.name:arbre(o,dg) for o in M+cone}
        for a in ("CONTREPOIDS_1","CONTREPOIDS_3","PALE_86DB01B_1","PALE_86DB01B_4","PIED_1","FAISCEAUX_DEGIVRAGE","CLOISON_AR","CONE_HELICE"):
            if a not in T: continue
            for n,(t,lo,hi) in T.items():
                if n==a or (T[a][1]>hi).any() or (T[a][2]<lo).any(): continue
                k=T[a][0].overlap(t)
                if k: vus.setdefault((a,n),[]).append((b,len(k)))
    for (a,n),v in sorted(vus.items()): print("CROISE",a,n,v)
    # jeux mini du contrepoids et du faisceau
    for b in (86.1,62,38.4,19.5,-9.3):
        f=90-b; SC.frame_set(int(math.floor(f)),subframe=f-math.floor(f)); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); T={o.name:arbre(o,dg) for o in M+cone}
        for a in ("CONTREPOIDS_1","FAISCEAUX_DEGIVRAGE"):
            if a not in bpy.data.objects: continue
            o=bpy.data.objects[a].evaluated_get(dg); W=o.matrix_world; P=[W@v.co for v in o.to_mesh().vertices]; r=[]
            for n,(t,lo,hi) in T.items():
                if n==a: continue
                d=min((t.find_nearest(p)[3] or 9) for p in P[::3])/IN
                r.append((round(d,2),n))
            print("JEU",b,a,sorted(r)[:7]); o.to_mesh_clear()
if "vues" in A[2:]:
    t=open(SRC+"cuire.py",encoding="utf-8").read(); i=t.index("F = {"); j=t.index("REPETES"); exec(t[i:j])
    i=t.index("POLI = {"); j=t.index("def gpu"); exec(t[i:j]); F.update(POLI)
    for m in bpy.data.materials:
        if m.name in F:
            c,r,me=F[m.name][:3]; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); p=nt.nodes.new("ShaderNodeBsdfPrincipled"); o=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(p.outputs[0],o.inputs[0])
            p.inputs["Base Color"].default_value=(*c,1); p.inputs["Roughness"].default_value=r; p.inputs["Metallic"].default_value=me
            b=nt.nodes.new("ShaderNodeBevel"); b.inputs["Radius"].default_value=.03*IN; b.samples=6; nt.links.new(b.outputs[0],p.inputs["Normal"])
    SC.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences
    for ty in ("OPTIX","CUDA"):
        try:
            pr.compute_device_type=ty; pr.get_devices()
            if any(d.type==ty for d in pr.devices): break
        except Exception: pass
    for d in pr.devices: d.use=d.type!="CPU"
    SC.cycles.device="GPU"; SC.cycles.samples=40; SC.cycles.use_denoising=True; SC.view_settings.view_transform="AgX"
    w=SC.world or bpy.data.worlds.new("m"); SC.world=w; w.use_nodes=True; w.node_tree.nodes.clear(); bg=w.node_tree.nodes.new("ShaderNodeBackground"); ow=w.node_tree.nodes.new("ShaderNodeOutputWorld"); w.node_tree.links.new(bg.outputs[0],ow.inputs[0]); bg.inputs[0].default_value=(.75,.8,.85,1); bg.inputs[1].default_value=.55
    VB=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
    for p,e in (((3,3,3.5),260),((-3.2,1.5,1.5),140),((0,2,-4),160)):
        l=bpy.data.lights.new("L","AREA"); l.size=1.6; l.energy=e*.35; o=bpy.data.objects.new("L",l); SC.collection.objects.link(o); q=VB@Vector(p)*.6; o.location=q; o.rotation_euler=(-q).to_track_quat("-Z","Y").to_euler()
    cam=bpy.data.objects.new("CAM",bpy.data.cameras.new("CAM")); SC.collection.objects.link(cam); SC.camera=cam; cam.data.clip_start=.01
    def vue(nom,centre,direction,largeur,ratio=.75,pas=19.5,sans=("CONE",)):
        for o in bpy.data.objects:
            if o.type=="MESH": o.hide_render=o["groupe"] in sans or o.name in sans
        for c in bpy.data.collections: c.hide_render=False
        f=90-pas; SC.frame_set(int(math.floor(f)),subframe=f-math.floor(f))
        d=(VB@Vector(direction)).normalized(); c=VB@Vector(centre)*IN; x=Vector((0,0,1)).cross(d).normalized(); y=d.cross(x); cam.data.lens=70; cam.matrix_world=Matrix.Translation(c+d*largeur*IN*70/36)@Matrix((x,y,d)).transposed().to_4x4()
        SC.render.resolution_x,SC.render.resolution_y=1100,int(1100*ratio); SC.render.filepath=os.path.join(A[1],nom+".png"); bpy.ops.render.render(write_still=True); print("RENDU",nom,flush=True)
    vue("m1_mecanisme",(0,0,2),(-.60,.42,.68),21)
    vue("m2_contrepoids",(0,6.4,2.6),(-.55,.55,.62),7)
    vue("m3_faisceau",(0,7.0,-2.0),(.80,.62,.10),7)
    vue("m4_faisceau_drapeau",(0,7.0,-1.5),(.80,.62,.25),8,pas=86.1)
    vue("m5_arriere",(0,0,-3),(-.42,.32,-.85),24,sans=("CONE","CLOISON_AR"))
