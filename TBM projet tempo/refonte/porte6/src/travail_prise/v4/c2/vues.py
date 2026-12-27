import sys; exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/c2/scene.py").read())
ar=sys.argv[sys.argv.index("--")+1:]; vues=ar[0].split(","); larg=int(ar[1])
R=pickle.load(open(D+"rep.pkl","rb")); c0,ax,Mc,Wg,no=(np.array(R[k]) for k in ("c0","ax","Mc","Wg","no"))
n=lambda v: v/np.linalg.norm(v)
def mat(nm,c,r,al=1,coat=0):
    m=bpy.data.materials.new(nm); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Alpha"].default_value=al
    if coat: b.inputs["Coat Weight"].default_value=coat
    return m
bleu,noir,ver=mat("xext",(.012,.028,.075),.25,coat=1),mat("xjnoir",(.012,.012,.012),.5),mat("xverre",(.8,.9,1),.02,.05)
for nm,m in (("tole_porte",bleu),("tole_fuselage",bleu),("joint_ext",noir),("glace",ver),("glace_int",ver),("hublot",noir)):
    o=bpy.data.objects["dec_"+nm]; o.data.materials.clear(); o.data.materials.append(m)
for m in bpy.data.materials:
    if m.name.startswith("vitre") and m.use_nodes: next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED").inputs["Alpha"].default_value=.08
s.render.engine="CYCLES"; s.cycles.samples=32; s.cycles.use_denoising=True; s.cycles.max_bounces=6; s.view_settings.view_transform="Standard"; s.render.image_settings.file_format="PNG"; s.render.threads_mode="FIXED"; s.render.threads=6
w=s.world or bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(x for x in nt.nodes if x.type=="BACKGROUND"); bg.inputs[0].default_value=(.45,.6,.82,1); bg.inputs[1].default_value=.8
su=bpy.data.lights.new("S","SUN"); su.energy=2.6; su.angle=.05; so=bpy.data.objects.new("S",su); s.collection.objects.link(so)
la=bpy.data.lights.new('A','AREA'); la.energy=4; la.size=.6; lo=bpy.data.objects.new('A',la); s.collection.objects.link(lo)
c=bpy.data.cameras.new("C"); co=bpy.data.objects.new("C",c); s.collection.objects.link(co); s.camera=co; c.clip_start=.01; c.sensor_width=36; c.sensor_fit="HORIZONTAL"
def look(obj,E,C,up):
    F=(C-E).normalized(); r=F.cross(up).normalized(); u=r.cross(F); M=mu.Matrix((r,u,-F)).transposed().to_4x4(); M.translation=E; obj.matrix_world=M
H=lambda p: B(np.array(p,float)*.0254); I=.0254
oeil=np.array([.32,.566,-3.62])/I
m=lambda d: d/I/1000*1000   # metres -> pouces
P=lambda d,dist: c0+n(d)*dist/I
# nom : (porte, oeil, cible, haut, focale/largeur, (X,Y), soleil, lampe, repere porte)
V={
 "dehors":   (0, P(no,.46), c0, (0,1,0), 1.25, (4,3), n(no+np.array([0,.9,.5])), P(no+np.array([0,.3,.6]),.5), True),
 "dehors2":  (0, P(no+np.array([.1,-.35,.45]),.55), c0+ax*.6, (0,1,0), 1.15, (4,3), n(no+np.array([.3,.9,-.5])), P(no+np.array([0,.4,-.8]),.5), True),
 "dessous":  (0, P(.75*no-.66*ax,.40), c0+ax*1.6, tuple(ax), 1.2, (3,4), n(no+np.array([0,.2,.9])), P(no+np.array([0,.3,.9]),.5), True),
 "pilote":   (0, oeil, c0+ax*.8, (0,1,0), 1.2, (4,3), n(np.array([.1,.9,-.35])), oeil+np.array([-4,8,-4]), False),
 "pilote_large":(0, oeil, c0, (0,1,0), .7, (4,3), n(np.array([.1,.9,-.35])), oeil+np.array([-4,8,-4]), False),
 "face":     (0, P(Mc,.50), c0+ax*.6, (0,1,0), 1.3, (4,3), n(Mc+ax*.8+np.array([0,.3,0])), P(Mc-ax,.6), True),
 "ouv_siege":(1.0, oeil, None, (0,1,0), 1.1, (4,3), n(np.array([-.2,.8,-.5])), oeil+np.array([-4,8,-4]), False),
 "ouv_photo":(1.0, P(n(Mc)*.85+np.array([0,-.35,0])-n(np.array([0,0,1]))*.15-Wg*.0,.75), c0-ax*3.5+Wg*3, (0,1,0), .95, (6,5), n(Mc+np.array([0,.7,.2])), P(Mc+np.array([0,.6,0]),.7), True),
 "ouv_photo2":(1.0, P(n(Mc)*.6+np.array([0,-.55,0])-np.array([0,0,.45]),.70), c0-ax*2+Wg*2, (0,1,0), 1.0, (6,5), n(Mc+np.array([0,.7,-.4])), P(Mc+np.array([0,.6,-.4]),.7), True),
 "ferme_cab":(0, P(n(Mc)*.85+np.array([0,-.35,-.15]),.75), c0-ax*3.5+Wg*3, (0,1,0), .95, (6,5), n(Mc+np.array([0,.7,.2])), P(Mc+np.array([0,.6,0]),.7), True),
}
V["zoom2"]=(V["ouv_photo2"][0],V["ouv_photo2"][1],c0,(0,1,0),3.2,(4,3))+V["ouv_photo2"][6:]
V["zoom1"]=(V["ouv_photo"][0],V["ouv_photo"][1],c0,(0,1,0),3.2,(4,3))+V["ouv_photo"][6:]
V["zoomp"]=(0,oeil,c0,(0,1,0),3.0,(4,3))+V["pilote"][6:]
V["zoomf"]=(0,V["face"][1],c0,(0,1,0),2.6,(4,3))+V["face"][6:]
V["ras_bas"]=(0,P(n(Mc)*.55-ax*.75+Wg*.25,.42),c0-ax*1.8,tuple(ax),2.2,(4,3),n(Mc*.25+Wg*.9+ax*.3),P(Mc*.4+Wg+ax*.2,.5),True)
V["ras_haut"]=(0,P(n(Mc)*.55+ax*.75+Wg*.25,.45),c0+ax*2.6,(0,1,0),2.2,(4,3),n(Mc*.25+Wg*.9-ax*.3),P(Mc*.4+Wg-ax*.2,.5),True)
import math as _m
_e1=n(Mc-(Mc@ax)*ax); _e2=n(Wg-(Wg@ax)*ax-(Wg@_e1)*_e1)
def _d(th,el): t,p=_m.radians(th),_m.radians(el); return (_e1*_m.cos(t)+_e2*_m.sin(t))*_m.cos(p)+ax*_m.sin(p)
V["u_photo"]=(1.0,c0+_d(-22,-38)*.72/I,c0-ax*3.6+Wg*3.2,(0,1,0),1.05,(6,5),n(_d(-10,20)+np.array([0,.8,0])),c0+_d(-40,10)*.7/I,True)
V["siege55"]=(.55,oeil,None,(0,1,0),1.4,(4,3),n(np.array([-.2,.8,-.5])),oeil+np.array([-4,8,-4]),False)
V["dehors3"]=(0,P(np.array([.80,-.42,.43]),.42),c0+ax*.2,(0,1,0),1.45,(6,5),n(np.array([.7,.1,.7])),P(np.array([.6,.6,.2]),.5),True)
Zm=None
def zebre():
    m=bpy.data.materials.new("zebre"); m.use_nodes=True; nn=m.node_tree; nn.nodes.clear(); t=nn.nodes.new("ShaderNodeTexCoord"); d=nn.nodes.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; d.inputs[1].default_value=(.35,.25,.9); k=nn.nodes.new("ShaderNodeMath"); k.operation="MULTIPLY"; k.inputs[1].default_value=44; z=nn.nodes.new("ShaderNodeMath"); z.operation="SINE"; g=nn.nodes.new("ShaderNodeMath"); g.operation="MULTIPLY_ADD"; g.inputs[1].default_value=6; g.inputs[2].default_value=.5; g.use_clamp=True; e=nn.nodes.new("ShaderNodeEmission"); u=nn.nodes.new("ShaderNodeOutputMaterial")
    nn.links.new(t.outputs["Reflection"],d.inputs[0]); nn.links.new(d.outputs["Value"],k.inputs[0]); nn.links.new(k.outputs[0],z.inputs[0]); nn.links.new(z.outputs[0],g.inputs[0]); nn.links.new(g.outputs[0],e.inputs[0]); nn.links.new(e.outputs[0],u.inputs[0]); return m
for k in vues:
    z=k.startswith("z_"); nm=k[2:] if z else k
    t,oe,ci,ha,f,(X,Y),sol,lamp,loc=V[nm]; A=porte(t)
    g=(lambda p: A@H(p)) if loc else H
    Ev=g(oe); Cv=g(ci) if ci is not None else A@H(c0-ax*2+Wg*2)
    up=(A.to_3x3() if loc else mu.Matrix.Identity(3))@B(ha)
    look(co,Ev,Cv,up); c.lens=36*f
    d=(A.to_3x3() if loc else mu.Matrix.Identity(3))@B(sol); so.rotation_euler=d.to_track_quat("Z","Y").to_euler()
    look(lo,g(lamp),g(c0),mu.Vector((0,0,1)))
    s.render.resolution_x=larg if X>=Y else int(larg*X/Y); s.render.resolution_y=int(s.render.resolution_x*Y/X); s.render.resolution_percentage=100
    if z:
        if Zm is None: Zm=zebre()
        o=bpy.data.objects["PP_GARNITURE_HAUT"]; vx=list(o.data.materials)
        for i,mm in enumerate(vx): o.data.materials[i]=Zm if mm.name.startswith("z_sable") else mm
    s.render.filepath=D+k+".png"; bpy.ops.render.render(write_still=True)
    if z:
        for i,mm in enumerate(vx): o.data.materials[i]=mm
    print("vue",k)
