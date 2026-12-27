# copie du .blend avec la glace transparente et les diodes allumees, comme dans le fichier final
import sys, bpy
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for m in bpy.data.materials:
    b=next((n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None) if m.node_tree else None
    if not b: continue
    if m.name=="phare_glace":
        for l in list(m.node_tree.links):
            if l.to_node==b and l.to_socket.name in("Base Color","Alpha","Roughness"): m.node_tree.links.remove(l)
        c=[float(x) for x in A[2].split(",")]; b.inputs["Base Color"].default_value=(c[0],c[1],c[2],1); b.inputs["Alpha"].default_value=c[3]; b.inputs["Roughness"].default_value=.05; b.inputs["Metallic"].default_value=0; m.use_backface_culling=True
        try: m.surface_render_method="BLENDED"
        except Exception as e: print(e)
    if m.name=="phare_diode" and "allume" in A:
        b.inputs["Emission Color"].default_value=(1,.95,.86,1); b.inputs["Emission Strength"].default_value=60.0
bpy.ops.wm.save_as_mainfile(filepath=A[1]); print("VERRE",A[1])
