import sys,math,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W_=T+"refonte/porte6/"; C=W_+"src/travail_prise/v3/ctl/"; sys.dont_write_bytecode=True; sys.path.insert(0,W_+"src")
import bpy, numpy as np, mathutils as mu, peau as K
IN=25.4
ar=sys.argv[sys.argv.index("--")+1:]; vues=ar[0].split(","); larg=int(ar[1])
bpy.ops.wm.open_mainfile(filepath=C+"gele_pieces6_porte.blend")
with bpy.data.libraries.load(C+"gele_meca.blend") as (f,t): t.objects=[n for n in f.objects]
s=bpy.context.scene; FIX=("PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_CORDON","PP_CORDON_BAS","PP_FERRURES_CADRE","PP_GACHES","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_BAGUE_PICOTS")
for o in t.objects:
    if o is None or o.type!="MESH": continue
    s.collection.objects.link(o); o["prise"]="fixe" if o.name.split(".")[0] in FIX else "mobile"
B=lambda v: mu.Vector((v[0],-v[2],v[1]))
for n,(P,F,N) in pickle.load(open(C+"decor_copie.pkl","rb")).items():
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(B(p*.0254)) for p in P],[],F); me.polygons.foreach_set("use_smooth",[True]*len(F)); me.update(); me.normals_split_custom_set_from_vertices([tuple(B(x)) for x in N]); o=bpy.data.objects.new(n,me); s.collection.objects.link(o); o["prise"]="fixe" if n in ("tole_fuselage","hublot") else "mobile"
def mat(n,c,r,al=1,coat=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Alpha"].default_value=al
    if coat: b.inputs["Coat Weight"].default_value=coat
    return m
bleu,noir,ver=mat("ext",(.012,.028,.075),.25,coat=1),mat("jnoir",(.012,.012,.012),.5),mat("verre",(.8,.9,1),.02,.05)
for n,m in (("tole_porte",bleu),("tole_fuselage",bleu),("joint_ext",noir),("glace",ver),("glace_int",ver),("hublot",noir)): bpy.data.objects[n].data.materials.append(m)
for m in bpy.data.materials:
    if m.name.startswith("vitre") and m.use_nodes: next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Alpha"].default_value=.08
def est_mobile(o): return o["prise"]=="mobile" if "prise" in o else (o.get("groupe","") or "").startswith("PP_") or o.get("groupe")=="PORTE_PILOTE" or o.name.startswith("ETIQUETTE_")
mob=[o for o in s.objects if o.type=="MESH" and est_mobile(o)]; base={o.name:o.matrix_world.copy() for o in mob}
def porte(t):
    R=[K.ouvre(np.array([p],float),t)[0] for p in ((0,0,0),(1,0,0),(0,1,0),(0,0,1))]; h=lambda p: B(np.array(p)*.0254); o0=h(R[0])
    X=[(h(R[i])-o0)/.0254 for i in (1,2,3)]; A=mu.Matrix((X[0],-X[2],X[1])).transposed().to_4x4(); A.translation=o0
    for o in mob: o.matrix_world=A@base[o.name]
    return A
s.render.engine="CYCLES"; s.cycles.samples=48; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.view_settings.view_transform="Standard"; s.render.image_settings.file_format="PNG"
w=s.world or bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=="BACKGROUND"); bg.inputs[0].default_value=(.42,.52,.66,1); bg.inputs[1].default_value=.75
l=bpy.data.lights.new("S","SUN"); l.energy=2.6; l.angle=.05; so=bpy.data.objects.new("S",l); s.collection.objects.link(so)
c=bpy.data.cameras.new("C"); co=bpy.data.objects.new("C",c); s.collection.objects.link(co); s.camera=co; c.clip_start=.005; c.sensor_width=36; c.sensor_fit="HORIZONTAL"
def zebre():
    m=bpy.data.materials.new("zebre"); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); t=n.nodes.new("ShaderNodeTexCoord"); d=n.nodes.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; d.inputs[1].default_value=(.35,.25,.9); k=n.nodes.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=44; z=n.nodes.new("ShaderNodeMath"); z.operation="SINE"; g=n.nodes.new("ShaderNodeMath"); g.operation="MULTIPLY_ADD"; g.inputs[1].default_value=6; g.inputs[2].default_value=.5; g.use_clamp=True; e=n.nodes.new("ShaderNodeEmission"); u_=n.nodes.new("ShaderNodeOutputMaterial")
    n.links.new(t.outputs["Reflection"],d.inputs[0]); n.links.new(d.outputs["Value"],k.inputs[0]); n.links.new(k.outputs[0],z.inputs[0]); n.links.new(z.outputs[0],g.inputs[0]); n.links.new(g.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],u_.inputs[0]); return m
def u(v): return v/np.linalg.norm(v)
D=pickle.load(open(C+"creux.pkl","rb")); cen=D["c"]; M=D["M"]; Ng=D["Ng"]
c0=K.C("vitre_porte"); x0=390.0; q=c0.a(np.array([x0])); P0=K.point(q)[0]; t_=u(K.point(c0.a(np.array([x0+1])))[0]-K.point(c0.a(np.array([x0-1])))[0]); Wd=u(np.cross(M,t_)); 
if Wd@(cen-P0)<0: Wd=-Wd
mm=1/IN
EYE_P=np.array([0.32,0.566,-3.62])/.0254
# (porte, oeil, cible, haut, champ horizontal en mm a la cible, format, soleil, suit la porte)
V_={}
V_["face"]=(0,cen+u(Ng)*600*mm,cen,np.array([0,1.,0]),300,(1400,1000),u(Ng+np.array([0,.6,.3])),True)
V_["dehors"]=(0,cen+u(.55*Ng+.75*Wd+np.array([0,0,.35]))*520*mm,cen,np.array([0,1.,0]),340,(1400,1100),u(Ng*.5+Wd*.3+np.array([0,.7,.4])),True)
V_["dehors2"]=(0,cen+u(.9*Ng+.45*Wd+np.array([0,0,-.3]))*520*mm,cen,np.array([0,1.,0]),340,(1400,1100),u(Ng*.5+Wd*.3+np.array([0,.7,.4])),True)
_e=cen-t_*390*mm+Wd*230*mm+Ng*10*mm
V_["dessous"]=(0,_e,cen+t_*45*mm,u(np.cross(M,u(cen-_e))),200,(700,1200),u(Wd*.6+M*.5-t_*.5),True)
V_["pilote"]=(0,EYE_P,cen,np.array([0,1.,0]),520,(1400,1100),u(np.array([-.3,.8,-.3])),False)
V_["pilote_large"]=(0,EYE_P,cen+np.array([0,-4.,0]),np.array([0,1.,0]),900,(1400,1100),u(np.array([-.3,.8,-.3])),False)
V_["cabine"]=(0,cen+u(M)*700*mm,cen,np.array([0,1.,0]),420,(1400,1100),u(M*.6+np.array([0,.8,0])-t_*.2),True)
V_["ouverte"]=(.55,cen+u(M+np.array([0,.25,-.55]))*850*mm,cen+np.array([0,-6.,-1.]),np.array([0,1.,0]),640,(1400,1200),u(M*.6+np.array([0,.8,.2])),True)
V_["ouverte_bas"]=(.55,cen+u(M+np.array([0,-.55,-.4]))*800*mm,cen+np.array([0,-4.,0]),np.array([0,1.,0]),560,(1400,1200),u(M*.6+np.array([0,.8,.2])),True)
Z=None
for k in vues:
    nom=k[1:] if k.startswith("z_") else k
    if k.startswith("z_") or k.startswith("m_"): nom=k[2:]
    t,oe,ci,ha,champ,(X,Y),sol,loc=V_[nom]; A=porte(t); g=(lambda p: A@B(np.array(p)*.0254)) if loc else (lambda p: B(np.array(p)*.0254)); R3=A.to_3x3() if loc else mu.Matrix.Identity(3)
    E,Ci=g(oe),g(ci); up=R3@B(ha); F=(Ci-E).normalized(); r=F.cross(up).normalized(); u_=r.cross(F); Mx=mu.Matrix((r,u_,-F)).transposed().to_4x4(); Mx.translation=E; co.matrix_world=Mx
    c.lens=36*(Ci-E).length/(champ/1000); so.rotation_euler=(R3@B(sol)).to_track_quat("Z","Y").to_euler(); s.render.resolution_x=int(X*larg/1400); s.render.resolution_y=int(Y*larg/1400)
    if k.startswith("z_"):
        if Z is None: Z=zebre()
        o=bpy.data.objects["PP_GARNITURE_HAUT"]; vx=[m for m in o.data.materials]
        for i,m in enumerate(vx): o.data.materials[i]=Z if m.name.startswith("z_sable") else m
    if k.startswith("m_"):
        o=bpy.data.objects["PP_GARNITURE_HAUT"]; me=o.data
        if "rouge" not in bpy.data.materials:
            m=bpy.data.materials.new("rouge"); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); e=n.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value=(1,0,0,1); ou=n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(e.outputs[0],ou.inputs[0])
            me.materials.append(m); PV=np.load(C+"pocket_v.npy"); Q=np.array([v.co[:] for v in me.vertices]); mw=np.array(base[o.name]); Q=Q@mw[:3,:3].T+mw[:3,3]; H=np.c_[Q[:,0],Q[:,2],-Q[:,1]]/.0254
            keys={tuple(k_) for k_ in np.round(PV*25.4/0.02).astype(int).tolist()}; from mathutils.kdtree import KDTree as KD; kd=KD(len(PV)); [kd.insert(p,i) for i,p in enumerate(PV)]; kd.balance(); inp=[kd.find(p)[2]<.0004 for p in H]; _=[0 for k_ in np.round(H*25.4/0.02).astype(int).tolist()]; n_=0
            for pl in me.polygons:
                if all(inp[i] for i in pl.vertices): pl.material_index=len(me.materials)-1; n_+=1
            print("polygones du creux peints",n_)
    s.render.filepath=C+k+".png"; bpy.ops.render.render(write_still=True)
    if k.startswith("z_"):
        for i,m in enumerate(vx): o.data.materials[i]=m
    print("vue",k)
