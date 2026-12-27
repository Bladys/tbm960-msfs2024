# isophotes (zebre) : bandes selon la reflexion, pour voir les cassures de courbure : -- <blend> <dossier> [options voir_fus] V nom:x,y,a:dx,dy,da:large...
import sys, os
A = sys.argv[sys.argv.index("--") + 1:]; i = A.index("V"); VUES = A[i + 1:]; f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/voir_fus.py"; sys.argv = sys.argv[:sys.argv.index("--") + 1] + A[:i]; __file__ = f
exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
import bpy
m = bpy.data.materials.new("zebre"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o_ = t.nodes.new("ShaderNodeOutputMaterial"); e = t.nodes.new("ShaderNodeEmission"); co = t.nodes.new("ShaderNodeTexCoord"); s = t.nodes.new("ShaderNodeSeparateXYZ")
mu = t.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY_ADD"; ad = t.nodes.new("ShaderNodeMath"); ad.operation = "MULTIPLY"; fr = t.nodes.new("ShaderNodeMath"); fr.operation = "PINGPONG"; gr = t.nodes.new("ShaderNodeMapRange")
t.links.new(co.outputs["Reflection"], s.inputs[0]); ad.inputs[1].default_value = 1.0; t.links.new(s.outputs["Y"], ad.inputs[0]); mu.inputs[1].default_value = 1.0; t.links.new(s.outputs["Z"], mu.inputs[0]); t.links.new(ad.outputs[0], mu.inputs[2]); fr.inputs[1].default_value = .09; t.links.new(mu.outputs[0], fr.inputs[0])
gr.inputs["From Min"].default_value = .035; gr.inputs["From Max"].default_value = .055; t.links.new(fr.outputs[0], gr.inputs["Value"]); t.links.new(gr.outputs["Result"], e.inputs["Color"]); t.links.new(e.outputs[0], o_.inputs[0])
for o in PIECES:
    if o.type == "MESH":
        for k in range(len(o.data.materials)): o.data.materials[k] = m
for v in VUES:
    q = v.split(":"); c, d = ([float(x) for x in s.split(",")] for s in q[1:3]); et = q[4].replace("=", ":") if len(q) > 4 else ""
    pose(K.lit(et)); ca = q[5].split(",") if len(q) > 5 and q[5] else []; se = q[6].split(",") if len(q) > 6 and q[6] else []
    for o in PIECES: o.hide_render = bool((ca and choisi(o, ca)) or (se and not choisi(o, se)))
    vue(q[0], c, d, float(q[3]), ratio=float(Q.get("ratio", .72)))
