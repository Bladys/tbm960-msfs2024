# -*- coding: utf-8 -*-
"""Vues interieures en serie (un seul chargement). blender --background --python vues.py -- <fichier json des vues>
Mode sim : les faces de dos des materiaux a une seule face sont transparentes pour la camera, comme dans le simulateur."""
import sys, os, json, math, time
J = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
RAC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; ICI = RAC + "/avion/revue3/travail_dedans"
sys.argv = ["x", "--", J.get("projet", RAC + "/avion/revue3/projet"), ICI, "-", "1600", str(J.get("ech", 40))]
src = open(RAC + "/avion/src/rendre_avion.py", encoding="utf-8").read().split("OUVERT = dict(")[0]
exec(compile(src, "rendre_avion_debut", "exec"))
DEUX = set(J.get("deux_faces", []))
def rendre_sim(m):
    if m is None or m.name in DEUX or not m.use_nodes or m.get("_sim"): return
    nt = m.node_tree; N, L = nt.nodes, nt.links; out = next((n for n in N if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
    if out is None or not out.inputs[0].links: return
    s = out.inputs[0].links[0].from_socket; ge, lp, mu, mx, tr = (N.new(x) for x in ("ShaderNodeNewGeometry", "ShaderNodeLightPath", "ShaderNodeMath", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent"))
    mu.operation = "MULTIPLY"; L.new(ge.outputs["Backfacing"], mu.inputs[0]); L.new(lp.outputs["Is Camera Ray"], mu.inputs[1]); L.new(mu.outputs[0], mx.inputs[0]); L.new(s, mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); m["_sim"] = 1
if J.get("sim", 1):
    for m in list(bpy.data.materials): rendre_sim(m)
SC.cycles.transparent_max_bounces = 40
for v in J["vues"]:
    v = dict(v); nom = v.pop("nom"); et = v.pop("etat", {}); t0 = time.time()
    if v.get("pano"):
        o_ = v["oeil"]; d = v["vers"]; larg = v.get("larg", 4096)
        POSE_ = dict(et); pose(POSE_); sol.hide_render = False
        c = VB @ Vector(o_) * IN; z = -(VB @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); y = z.cross(x)
        cam.matrix_world = Matrix.Translation(c) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.type = "PANO"; cam.data.dof.use_dof = False
        for q in (cam.data, getattr(cam.data, "cycles", None)):
            try: q.panorama_type = "EQUIRECTANGULAR"
            except Exception as e: pass
        s = VB @ Vector(v.get("soleil", (.75, .60, .45))); so.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler(); so.data.energy = 4.2 * v.get("force", 1.0)
        SC.view_settings.exposure = v.get("expo", 0.0)
        SC.render.resolution_x, SC.render.resolution_y = larg, larg // 2; SC.render.filepath = os.path.join(ICI, nom + ".png"); bpy.ops.render.render(write_still=True); cam.data.type = "PERSP"
    else:
        o_ = Vector(v["oeil"]); d = Vector(v["vers"]).normalized(); f = v.get("focale", 22); lg = v.get("large", 10); LARGEUR = v.get("larg", 1600); SC.view_settings.exposure = v.get("expo", 0.0)
        vue(nom, tuple(o_ + d * lg * f / 36), tuple(-d), lg, focale=f, ratio=v.get("ratio", .7), soleil=tuple(v.get("soleil", (.75, .60, .45))), force=v.get("force", 1.0), **et)
    print("FAIT", nom, "%.0f s" % (time.time() - t0), flush=True)
