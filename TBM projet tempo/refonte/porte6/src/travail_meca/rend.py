"""bl rend.py <sortie.jpg> <t 0..1 de l'animation> <ox,oy,oa> <vx,vy,va> <focale mm> [L,H] [options : seul, clay, zebre, panneaux] : rendu Eevee de l'essai avec les voisins"""
import bpy,sys,os,numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
AA=sys.argv[sys.argv.index("--")+1:]; GR=[]; [GR.append([]) if (i==0 or AA[i-1]=="+") else 0 for i in range(0)]
cur=[]
for a in AA:
    if a=="+": GR.append(cur); cur=[]
    else: cur.append(a)
GR.append(cur); A=GR[0]; opt=A[6:]; from mathutils import Matrix,Vector
VO=T+"refonte/porte6/src/travail_meca/voisins.blend"
bpy.ops.wm.open_mainfile(filepath=T+"refonte/porte6/sortie/mecanisme_essai.blend"); from finitions import F as FI
NV=["PP_PEAU","PP_BRAS","PP_BRAS_NEZ","PP_BRAS_PLAQUES","PP_POCHES","PP_BOSSAGES","PP_LEVIER_EXT","PP_POIGNEE_CUVETTE","PP_POIGNEE_BOITE","PEAU_AV_G","PEAU_AV_V","VITRE_PILOTE","VITRE_PB_G","CABINE_SIEGES_PILOTES","CABINE_PLANCHE","MP_MONTANTS","MP_PLATINE","MP_JAMBES","MP_AXES","MP_MARCHE_HAUTE","MP_MARCHE_BASSE","MP_NEZ","MP_PALETTE","CABINE_PLANCHER_POSTE"]
if "seul" not in opt:
    with bpy.data.libraries.load(T+"refonte/assemblage/fus/fus1.blend",link=False) as (s,d): d.objects=[n for n in s.objects if n in NV]
    for o in d.objects: bpy.context.scene.collection.objects.link(o)
    with bpy.data.libraries.load(T+"refonte/porte6/sortie/pieces6_porte.blend") as (a,b): b.objects=list(a.objects)
    for o in b.objects:
        if o.type=="MESH": bpy.context.scene.collection.objects.link(o); o["os"]=o.get("groupe","PORTE_PILOTE")
for m in bpy.data.materials:
    n=m.name.split(".")[0]; m.use_nodes=True; b=next((x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"),None)
    if b is None or n not in FI: continue
    c,r,me=FI[n][:3]
    if n=="fuselage_ext": c,r,me=(.55,.56,.58),.3,0
    b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=me
import pieces6_mecanisme as Z, mouvement_fus as KM; Z.applique_mouvement(); from geo import VERS_BLENDER,IN
B=np.diag([IN]*3+[1.])@VERS_BLENDER if VERS_BLENDER.shape==(4,4) else None; M=KM.etat(pilote=float(A[1])); Bi=np.linalg.inv(B)
for o in list(bpy.data.objects):
    if o.type!="MESH": continue
    g=o.get("os","FUSELAGE")
    if g in M: o.data=o.data.copy(); o.data.transform(Matrix((B@M[g]@Bi).tolist())@o.matrix_world); o.matrix_world=Matrix()
    if g not in M and g!="FUSELAGE": print("groupe inconnu",o.name,g)
if "ver" in opt:
    for o in bpy.data.objects:
        if o.name.startswith("VITRE"): o.hide_render=True
sc=bpy.context.scene; c=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",c); sc.collection.objects.link(co); w=bpy.data.worlds.new("w"); s=bpy.data.lights.new("s","SUN"); so=bpy.data.objects.new("s",s); sc.collection.objects.link(so)
for A in GR:
    L,H=[int(x) for x in A[5].split(",")]
    v=lambda s:Vector((B@np.r_[[float(x) for x in s.split(",")],1])[:3].tolist()); sc=bpy.context.scene;   co.location=v(A[2]); co.rotation_euler=(v(A[3])-v(A[2])).to_track_quat("-Z","Y").to_euler(); c.lens=float(A[4]); c.clip_start=.005; sc.camera=co
    sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.75,.85,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=.9
    s.energy=3.2; s.angle=.05;  so.rotation_euler=(co.location-v(A[3])).normalized().lerp(Vector((.3,.3,1)),.45).to_track_quat("Z","Y").to_euler()
    sc.render.engine="CYCLES"; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.threads_mode="FIXED"; sc.render.threads=8
    sc.render.resolution_x,sc.render.resolution_y=L,H; sc.render.image_settings.file_format="JPEG"; sc.view_settings.view_transform="Standard"; sc.render.filepath=A[0]; bpy.ops.render.render(write_still=True); print("rendu",A[0])
