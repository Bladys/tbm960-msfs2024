# bl rendu_photos.py <sortie dossier> [noms...] : le .blend d'essai vu des cameras des photos (16 17 20 21) et de pres
import sys, json, os; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"
import bpy, numpy as np, mathutils as mu
bpy.ops.wm.open_mainfile(filepath=W+"sortie/pieces6_porte.blend"); C=json.load(open(W+"src/travail/cameras.json"))
def pt(n,o,c,f): o,c=np.array(o)*.0254,np.array(c)*.0254; d=c-o; d/=np.linalg.norm(d); C[n]=[[1200,900],[*o,np.arctan2(d[0],d[2]),np.arcsin(d[1]),f,0.]]
pt("levier",(8,13,-131),(23.5,5,-127.5),.8); pt("buse",(10,11,-126),(23,5.5,-120),1.1); pt("poignee",(6,16,-134),(21,20,-128),1.); pt("droite",(7,12,-134),(-24,5,-127),.62); pt("bas",(3,4,-124),(23,-3,-123),.75); pt("arriere",(8,9,-134),(23,4,-140),.9)
s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.samples=48; s.cycles.use_denoising=True; s.cycles.max_bounces=4; w=s.world or bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=="BACKGROUND"); b.inputs[0].default_value=(.75,.85,1,1); b.inputs[1].default_value=1.0
l=bpy.data.lights.new("S","SUN"); l.energy=2.0; l.angle=.3; o=bpy.data.objects.new("S",l); o.rotation_euler=(.7,.5,.4); s.collection.objects.link(o); l=bpy.data.lights.new("A","AREA"); l.energy=9; l.size=.6; o=bpy.data.objects.new("A",l); o.location=(0,131*.0254,24*.0254); s.collection.objects.link(o)
s.view_settings.view_transform="Standard"; c=bpy.data.cameras.new("C"); co=bpy.data.objects.new("C",c); s.collection.objects.link(co); s.camera=co; c.clip_start=.01; c.sensor_fit="HORIZONTAL"; c.sensor_width=36
B=lambda v: mu.Vector((v[0],-v[2],v[1]))
for m in bpy.data.materials:
    if m.name.startswith("vitre") and m.use_nodes: n=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); n.inputs["Alpha"].default_value=.08
for k in sys.argv[sys.argv.index("--")+2:] if "--" in sys.argv else ["17"]:
    S,x=C[k]; e=np.array(x[:3]); yw,pi,f,ro=x[3:7]; F=np.array([np.sin(yw)*np.cos(pi),np.sin(pi),np.cos(yw)*np.cos(pi)]); r=np.cross(F,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,F); r,u=r*np.cos(ro)+u*np.sin(ro),u*np.cos(ro)-r*np.sin(ro)
    M=mu.Matrix((B(r),B(u),-B(F))).transposed().to_4x4(); M.translation=B(e); co.matrix_world=M; c.lens=36*f; s.render.resolution_x=900; s.render.resolution_y=int(900*S[1]/S[0]); s.render.resolution_percentage=100; s.render.image_settings.file_format="PNG"; s.render.filepath=os.path.join(sys.argv[sys.argv.index("--")+1],"r_%s.png"%k); bpy.ops.render.render(write_still=True)
