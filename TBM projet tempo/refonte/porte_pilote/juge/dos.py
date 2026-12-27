# juge : memes vues, mais toute face vue par son DOS est peinte en magenta (le jeu ne la dessine pas : on verrait au travers)
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "juge.py"), encoding="utf-8").read()
src = src.replace("fait = None\nfor n in", "DOS()\nfait = None\nfor n in")
def DOS():
    n_ = 0; db = []
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt = m.node_tree; out = next((x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output), None)
        if out is None or not out.inputs[0].links: continue
        s = out.inputs[0].links[0].from_socket; g = nt.nodes.new("ShaderNodeNewGeometry"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, 0, 1, 1); e.inputs[1].default_value = 3; mx = nt.nodes.new("ShaderNodeMixShader")
        lp = nt.nodes.new("ShaderNodeLightPath"); mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; nt.links.new(g.outputs["Backfacing"], mu.inputs[0]); nt.links.new(lp.outputs["Is Camera Ray"], mu.inputs[1]); nt.links.new(mu.outputs[0], mx.inputs[0]); nt.links.new(s, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0]); n_ += 1
        if not m.use_backface_culling: db.append(m.name)
    print("materiaux marques", n_, "; double face :", db[:40])
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "juge.py"); exec(compile(src, "juge_dos", "exec"))
