import sys,math,pickle
T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"; D=W+"img/prise/controle_1/"
sys.dont_write_bytecode=True; sys.path.insert(0,W+"src"); import bpy,numpy as np,mathutils as mu, peau as K
ar=sys.argv[sys.argv.index("--")+1:]; vues=ar[0].split(",")
bpy.ops.wm.open_mainfile(filepath=W+"sortie/pieces6_porte.blend")
with bpy.data.libraries.load(W+"sortie/mecanisme_essai.blend") as (f,t): t.objects=[n for n in f.objects]
s=bpy.context.scene; FIX=("PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_CORDON","PP_CORDON_BAS","PP_FERRURES_CADRE","PP_GACHES","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_BAGUE_PICOTS","PP_CAISSON","PP_JOINT_TUBE")
for o in t.objects:
    if o is None or o.type!="MESH": continue
    s.collection.objects.link(o); o["c1"]="fixe" if o.name.split(".")[0] in FIX else "mobile"
B=lambda v: mu.Vector((v[0],-v[2],v[1]))          # modele ou H (x,y,z) -> Blender
def mk(n,P,F,col,rough=.4,alpha=1.,coat=0):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(B(p*.0254)) for p in P],[],F); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.update()
    o=bpy.data.objects.new(n,me); s.collection.objects.link(o)
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Alpha"].default_value=alpha
    if coat: b.inputs["Coat Weight"].default_value=coat
    me.materials.append(m); return o
# tole et joint : decor du modeleur (peau exterieure) ; glace : la VRAIE (VITRE_PILOTE du modele monte)
dec=pickle.load(open(W+"src/travail_prise/decor.pkl","rb"))
for n,col in (("tole_porte",(.015,.03,.08)),("tole_fuselage",(.015,.03,.08)),("joint_ext",(.012,.012,.012))):
    P,F,N=dec[n]; o=mk(n,P,F,col,.3); o["c1"]="fixe" if n=="tole_fuselage" else "mobile"
h,tri=pickle.load(open(D+"glace.pkl","rb")); used=np.unique(tri); idx=-np.ones(len(h),int); idx[used]=np.arange(len(used))
gl=mk("glace_vraie",h[used],idx[tri].tolist(),(.85,.93,1),.02,.04); gl["c1"]="mobile"
def est_mobile(o): return o["c1"]=="mobile" if "c1" in o else (o.get("groupe","")or"").startswith("PP_") or o.get("groupe")=="PORTE_PILOTE" or o.name.startswith("ETIQUETTE_")
mob=[o for o in s.objects if o.type=="MESH" and est_mobile(o)]; base={o.name:o.matrix_world.copy() for o in mob}
def porte(t):
    R=[K.ouvre(np.array([p],float),t)[0] for p in ((0,0,0),(1,0,0),(0,1,0),(0,0,1))]; hh=lambda p: B(np.array(p)*.0254); o0=hh(R[0]); X=[(hh(R[i])-o0)/.0254 for i in (1,2,3)]
    A=mu.Matrix((X[0],-X[2],X[1])).transposed().to_4x4(); A.translation=o0
    for o in mob: o.matrix_world=A@base[o.name]
    bpy.context.view_layer.update(); return A
for m in bpy.data.materials:
    if m.name.startswith("vitre") and m.use_nodes: next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Alpha"].default_value=.08
s.render.engine="CYCLES"; s.cycles.samples=48; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.view_settings.view_transform="Standard"; s.render.image_settings.file_format="JPEG"; s.render.image_settings.quality=92
wd=bpy.data.worlds.new("c1w"); s.world=wd; wd.use_nodes=True; bg=next(n for n in wd.node_tree.nodes if n.type=="BACKGROUND"); bg.inputs[0].default_value=(.35,.45,.6,1); bg.inputs[1].default_value=.9
sun=bpy.data.lights.new("S","SUN"); sun.energy=2.8; sun.angle=.05; so=bpy.data.objects.new("S",sun); s.collection.objects.link(so)
fl=bpy.data.lights.new("F","SUN"); fl.energy=.6; fl.angle=.6; fo=bpy.data.objects.new("F",fl); s.collection.objects.link(fo)
c=bpy.data.cameras.new("C"); co=bpy.data.objects.new("C",c); s.collection.objects.link(co); s.camera=co; c.clip_start=.01; c.sensor_width=36; c.sensor_fit="AUTO"
def cam(E,C,up,fov):
    F=(C-E).normalized(); r=F.cross(up).normalized(); u=r.cross(F); M=mu.Matrix((r,u,-F)).transposed().to_4x4(); M.translation=E; co.matrix_world=M; c.angle=math.radians(fov)
cr=mu.Vector((0.569,3.265,0.517)); Z=mu.Vector((0,0,1)); V=lambda *a: mu.Vector(a)
eye=V(.32,3.62,.566)
def at(d,dist): return cr+mu.Vector(d).normalized()*dist
# (porte, oeil, cible, haut, champ deg, largeur, hauteur, soleil vers, glace)
VUES=dict(
 ext_face =(0,at((1,0,-.02),.80),cr,Z,32,1300,900,(.8,-.3,.45),True),
 ext_avant=(0,at((.75,-.62,-.22),.62),cr,Z,38,1300,1000,(.7,-.5,.5),True),
 ext_arr  =(0,at((.72,.62,-.25),.62),cr,Z,38,1300,1000,(.7,.5,.5),True),
 ext_bas  =(0,at((.72,.05,-.69),.55),cr,Z,40,1300,1000,(.8,.1,.2),True),
 ext_pres =(0,at((.86,-.32,-.40),.34),cr,Z,38,1400,1100,(.55,-.75,.35),False),
 dessous  =(0,V(.535,3.37,.335),V(.560,3.245,.545),V(-.02,-.62,.78),50,640,1100,(.75,.3,-.3),True),
 dessous2 =(0,V(.56,3.41,.37),V(.555,3.235,.555),V(-.02,-.7,.72),46,700,1100,(.9,.1,.1),True),
 oeil     =(0,eye,cr,Z,42,1300,900,(.6,-.5,.6),True),
 oeil_haut=(0,V(.40,3.55,.66),cr,Z,40,1300,900,(.3,-.6,.75),True),
 oeil_pres=(0,V(.43,3.47,.47),cr,Z,45,1300,900,(-.3,.2,.9),True),
 cab_face =(0,at((-.93,.12,.35),.50),cr,Z,36,1300,1000,(-.6,.6,.5),True),
 ouvert   =(1,None,None,Z,52,1300,1100,(-.4,.3,.8),True),
 ouvert55 =(.55,None,None,Z,48,1300,1100,(-.3,.8,.6),True),
)
def zebre():
    m=bpy.data.materials.new("zebre"); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t_=n.nodes.new("ShaderNodeTexCoord"); d=n.nodes.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; d.inputs[1].default_value=(.35,.25,.9); k=n.nodes.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=44; z=n.nodes.new("ShaderNodeMath"); z.operation="SINE"; g=n.nodes.new("ShaderNodeMath"); g.operation="MULTIPLY_ADD"; g.inputs[1].default_value=6; g.inputs[2].default_value=.5; g.use_clamp=True; e=n.nodes.new("ShaderNodeEmission"); u=n.nodes.new("ShaderNodeOutputMaterial")
    n.links.new(t_.outputs["Reflection"],d.inputs[0]); n.links.new(d.outputs["Value"],k.inputs[0]); n.links.new(k.outputs[0],z.inputs[0]); n.links.new(z.outputs[0],g.inputs[0]); n.links.new(g.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],u.inputs[0]); return m
ZB=None
for k in vues:
    zz=k.startswith("z_"); kk=k[2:] if zz else k
    t_,E,C,up,fov,X,Y,sol,glv=VUES[kk]; A=porte(t_)
    if t_:
        cm=A@cr; E=cm+mu.Vector((-.55,.42,.0)) if kk=="ouvert" else cm+mu.Vector((-.45,.50,-.02)); C=cm+mu.Vector((0,.02,-.09))
    cam(E,C,up,fov); gl.hide_render=not glv
    so.rotation_euler=mu.Vector(sol).to_track_quat("Z","Y").to_euler(); fo.rotation_euler=(E-C).to_track_quat("Z","Y").to_euler()
    s.render.resolution_x,s.render.resolution_y=X,Y
    if zz:
        if ZB is None: ZB=zebre()
        o=bpy.data.objects["PP_GARNITURE_HAUT"]; save=list(o.data.materials)
        for i,m in enumerate(save): 
            if m.name.startswith("z_sable"): o.data.materials[i]=ZB
    s.render.filepath=D+k+".jpg"; bpy.ops.render.render(write_still=True)
    if zz:
        for i,m in enumerate(save): o.data.materials[i]=m
    print("vue",k,flush=True)
