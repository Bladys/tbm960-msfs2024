# bl images.py <vues : a,b,c,d,za,zc> [largeur] : sortie/pieces6_porte.blend + mecanisme_essai.blend + decor.pkl ; ecrit src/travail_prise/i_<vue>.png
import sys,math,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"; sys.path.insert(0,W+"src"); import bpy, numpy as np, mathutils as mu, peau as K
ar=sys.argv[sys.argv.index("--")+1:]; vues=ar[0].split(","); larg=int(ar[1]) if len(ar)>1 else 900
bpy.ops.wm.open_mainfile(filepath=W+"src/travail_prise/v3/ctl/gele_pieces6_porte.blend")
with bpy.data.libraries.load(W+"src/travail_prise/v3/ctl/gele_meca.blend") as (f,t): t.objects=[n for n in f.objects]
s=bpy.context.scene; FIX=("PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_CORDON","PP_CORDON_BAS","PP_FERRURES_CADRE","PP_GACHES","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_BAGUE_PICOTS"); mobiles=[]
for o in t.objects:
    if o is None or o.type!="MESH": continue
    s.collection.objects.link(o); o["prise"]="fixe" if o.name.split(".")[0] in FIX else "mobile"
B=lambda v: mu.Vector((v[0],-v[2],v[1]))
for n,(P,F,N) in pickle.load(open(W+"src/travail_prise/decor.pkl","rb")).items():
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(B(p*.0254)) for p in P],[],F); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.update(); me.normals_split_custom_set_from_vertices([tuple(B(x)) for x in N]); o=bpy.data.objects.new(n,me); s.collection.objects.link(o); o["prise"]="fixe" if n in ("tole_fuselage","hublot") else "mobile"
def mat(n,c,r,al=1,met=0,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Alpha"].default_value=al; b.inputs["Metallic"].default_value=met
    if coat: b.inputs["Coat Weight"].default_value=coat
    return m
bleu,noir,ver=mat("ext",(.012,.028,.075),.25,coat=1),mat("jnoir",(.012,.012,.012),.5),mat("verre",(.8,.9,1),.02,.05)
for n,m in (("tole_porte",bleu),("tole_fuselage",bleu),("joint_ext",noir),("glace",ver),("glace_int",ver),("hublot",noir)): bpy.data.objects[n].data.materials.append(m)
for m in bpy.data.materials:          # le mecanisme garde des couleurs simples
    if m.name.startswith("vitre") and m.use_nodes: next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Alpha"].default_value=.08
def est_mobile(o): return o["prise"]=="mobile" if "prise" in o else (o.get("groupe","")or"").startswith("PP_") or o.get("groupe")=="PORTE_PILOTE" or o.name.startswith("ETIQUETTE_")
mob=[o for o in s.objects if o.type=="MESH" and est_mobile(o)]; base={o.name:o.matrix_world.copy() for o in mob}
def porte(t):
    R=[K.ouvre(np.array([p],float),t)[0] for p in ((0,0,0),(1,0,0),(0,1,0),(0,0,1))]; h=lambda p: B(np.array(p)*.0254); o0=h(R[0]); M=mu.Matrix(((0,)*4,)*4)
    X=[(h(R[i])-o0)/.0254 for i in (1,2,3)]          # images de x, y, a
    A=mu.Matrix((X[0],-X[2],X[1])).transposed().to_4x4(); A.translation=o0          # Blender (x, -a, y)
    for o in mob: o.matrix_world=A@base[o.name]
    return A
s.render.engine="CYCLES"; s.cycles.samples=64; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.view_settings.view_transform="Standard"; s.render.image_settings.file_format="PNG"
w=s.world or bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=="BACKGROUND"); tc=nt.nodes.new("ShaderNodeTexCoord"); sp=nt.nodes.new("ShaderNodeSeparateXYZ"); ra=nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"],sp.inputs[0]); nt.links.new(sp.outputs["Z"],ra.inputs[0]); nt.links.new(ra.outputs[0],bg.inputs[0]); e=ra.color_ramp.elements
e[0].position=0; e[0].color=(.045,.05,.055,1); e[1].position=.9; e[1].color=(.10,.24,.55,1); x=ra.color_ramp.elements.new(.012); x.color=(.62,.74,.86,1); x=ra.color_ramp.elements.new(.004); x.color=(.07,.075,.08,1); bg.inputs[1].default_value=1.25
l=bpy.data.lights.new("S","SUN"); l.energy=3.2; l.angle=.03; so=bpy.data.objects.new("S",l); s.collection.objects.link(so)
la=bpy.data.lights.new('A','AREA'); la.energy=7; la.size=.7; lo=bpy.data.objects.new('A',la); lo.location=(0,136*.0254,30*.0254); lo.rotation_euler=(0,math.radians(-60),0); s.collection.objects.link(lo)          # clarte de la cabine
c=bpy.data.cameras.new("C"); co=bpy.data.objects.new("C",c); s.collection.objects.link(co); s.camera=co; c.clip_start=.01; c.sensor_width=36; c.sensor_fit="HORIZONTAL"
def zebre():
    m=bpy.data.materials.new("zebre"); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t=n.nodes.new("ShaderNodeTexCoord"); d=n.nodes.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; d.inputs[1].default_value=(.35,.25,.9); k=n.nodes.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=44; z=n.nodes.new("ShaderNodeMath"); z.operation="SINE"; g=n.nodes.new("ShaderNodeMath"); g.operation="MULTIPLY_ADD"; g.inputs[1].default_value=6; g.inputs[2].default_value=.5; g.use_clamp=True; e=n.nodes.new("ShaderNodeEmission"); u=n.nodes.new("ShaderNodeOutputMaterial")
    n.links.new(t.outputs["Reflection"],d.inputs[0]); n.links.new(d.outputs["Value"],k.inputs[0]); n.links.new(k.outputs[0],z.inputs[0]); n.links.new(z.outputs[0],g.inputs[0]); n.links.new(g.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],u.inputs[0]); return m
# vue : (porte ouverte, oeil et cible en repere H porte fermee, haut de l'image, focale / largeur, taille, soleil (direction vers le soleil), repere porte ?)
exec(open(W+"img/prise/ma_verif/cam.py").read()); exec(open(W+"src/travail_prise/v3/cam_v3.py").read())
Z=None
for k in vues:
    t,oe,ci,ha,f,(X,Y),sol,loc=VUES[k[-1]]; A=porte(t); g=(lambda p: A@(B(np.array(p,float)*.0254))) if loc else (lambda p: B(np.array(p,float)*.0254)); E,C=g(oe),g(ci); up=(A.to_3x3() if loc else mu.Matrix.Identity(3))@B(ha); F=(C-E).normalized(); r=F.cross(up).normalized(); u=r.cross(F); M=mu.Matrix((r,u,-F)).transposed().to_4x4(); M.translation=E; co.matrix_world=M; c.lens=36*f; d=(A.to_3x3() if loc else mu.Matrix.Identity(3))@B(sol); so.rotation_euler=d.to_track_quat("Z","Y").to_euler(); s.render.resolution_x=larg; s.render.resolution_y=int(larg*Y/X); s.render.resolution_percentage=100
    if k[0]=="z":
        if Z is None: Z=zebre()
        o=bpy.data.objects["PP_GARNITURE_HAUT"]; vx=[m for m in o.data.materials]
        for i,m in enumerate(vx): o.data.materials[i]=Z if m.name.startswith("z_sable") else m
    s.render.filepath=W+"src/travail_prise/v3/i_%s.png"%k; bpy.ops.render.render(write_still=True)
    if k[0]=="z":
        for i,m in enumerate(vx): o.data.materials[i]=m
    print("vue",k)
