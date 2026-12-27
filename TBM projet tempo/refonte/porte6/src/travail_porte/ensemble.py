# bl ensemble.py : mes mailles + le module du mecanisme (son .blend d'essai), rendu plein jour vif derriere : tout magenta vu = jour
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"; P=W+"src/travail_porte/"; import bpy, numpy as np, mathutils as mu, pickle, os
bpy.ops.wm.open_mainfile(filepath=W+"sortie/pieces6_porte.blend")
D=pickle.load(open(P+"mailles.pkl","rb")); V,N,F,U,t=D["PP_GARNITURE_BAS"]; o=bpy.data.objects["PP_GARNITURE_BAS"]; me=bpy.data.meshes.new("n"); me.from_pydata((np.c_[V[:,0],-V[:,2],V[:,1]]*.0254).tolist(),[],[[int(i) for i in f if i>=0] for f in F]); me.materials.append(bpy.data.materials["z_cuir_paroi"]); o.data=me
with bpy.data.libraries.load(W+"sortie/mecanisme_essai.blend") as (a,b): b.objects=list(a.objects); print("mecanisme",len(a.objects),a.objects[:60])
n=0
for o in b.objects:
    if o and o.type=="MESH": bpy.context.scene.collection.objects.link(o); n+=1; o.hide_render=False
print("lies",n,{o.name:len(o.data.polygons) for o in b.objects if o and o.type=="MESH"})
s=bpy.context.scene; s.render.engine="CYCLES"; s.cycles.samples=24; s.cycles.use_denoising=True; s.cycles.max_bounces=3; w=s.world or bpy.data.worlds.new("W"); s.world=w; w.use_nodes=True; nt=w.node_tree; g=next(x for x in nt.nodes if x.type=="BACKGROUND"); g.inputs[0].default_value=(.8,.85,.9,1)
lp=nt.nodes.new("ShaderNodeLightPath"); mg=nt.nodes.new("ShaderNodeBackground"); mg.inputs[0].default_value=(1,0,1,1); mx=nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); nt.links.new(g.outputs[0],mx.inputs[1]); nt.links.new(mg.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],next(x for x in nt.nodes if x.type=="OUTPUT_WORLD").inputs[0])
s.view_settings.view_transform="Standard"; c=bpy.data.cameras.new("C"); co=bpy.data.objects.new("C",c); s.collection.objects.link(co); s.camera=co; c.clip_start=.01
for k,(e,v,f) in dict(a=((3,6,-125),(23,-3,-122),22),b=((8,20,-132),(23.5,-9,-121),40),c=((12,2,-122),(22.5,-10.5,-121),30),d=((9,8,-136),(23.5,5,-134),34)).items():
    B=lambda q: mu.Vector((q[0],-q[2],q[1]))*.0254; co.location=B(e); co.rotation_euler=(B(v)-B(e)).to_track_quat("-Z","Y").to_euler(); c.lens=f; s.render.resolution_x=900; s.render.resolution_y=675; s.render.resolution_percentage=100; s.render.image_settings.file_format="PNG"; s.render.filepath=P+"m_%s.png"%k; bpy.ops.render.render(write_still=True)
