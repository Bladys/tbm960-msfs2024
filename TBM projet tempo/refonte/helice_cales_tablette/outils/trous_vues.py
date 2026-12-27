# -*- coding: utf-8 -*-
"""Cherche les trous d'un modele exporte : une face vue de dos, transparente dans le jeu, est peinte en magenta vif ; on compte ces pixels depuis beaucoup de cameras.
bl trous_vues.py <dossier images> <prefixe> "modeles=<a.gltf>[@axe:0|@avion|@pose:x,y,z,lacet][@fond];..." cams=helice|dome [centre=x,y,z] [dist=.6,1.2,3] [n=40] [bas=-.95 : hauteur la plus basse des directions] [champ=30] [temps=ANIM:s,...] [cache=noeud,...] [cote=700]
@fond : ce modele cache la vue mais ses propres dos ne comptent pas. Sortie : une ligne par distance, puis les six pires vues en image."""
import sys, os, math
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/poste/outils"); from gltf_np import Modele, trs
A = sys.argv[sys.argv.index("--") + 1:]; D, PRE = A[:2]; O = dict(a.split("=", 1) for a in A[2:]); temps = {x.split(":")[0]: float(x.split(":")[1]) for x in O.get("temps", "").split(",") if x}; cache = set(x for x in O.get("cache", "").split(",") if x); COTE = int(O.get("cote", 700)); B = lambda p: Vector((p[0], -p[2], p[1]))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
SC = bpy.context.scene; AXE = trs((-.0057153, -.0019062, -.0001663), (.00872355, -.02617595, .00022843, .99961926))


def mat(nom, dos, double):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); so = nt.nodes.new("ShaderNodeOutputMaterial"); g = nt.nodes.new("ShaderNodeNewGeometry"); a, b = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeEmission"); a.inputs[0].default_value = (.12, .12, .12, 1); b.inputs[0].default_value = (*dos, 1); mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(a.outputs[0], mx.inputs[1]); nt.links.new((a if double else b).outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], so.inputs[0]); return m


UN, DEUX, FOND = mat("un", (1, 0, 1), False), mat("deux", (1, 0, 1), True), mat("fond", (0, 0, .4), False); tot = 0
for x in O["modeles"].split(";"):
    v = x.split("@"); f, opts = v[0], v[1:]; m = Modele(f); an = {a["name"] for a in m.j.get("animations", [])}; base = np.eye(4)
    for p in opts:
        if p.startswith("axe:"): a = math.radians(float(p[4:])) / 2; base = AXE @ trs(r=(0, 0, math.sin(a), math.cos(a)))
        elif p.startswith("pose:"): q = [float(k) for k in p[5:].split(",")] + [0.0]; a = math.radians(q[3]) / 2; base = trs(q[:3], (0, math.sin(a), 0, math.cos(a)))
    for nom, (i, k), ma, X, I in m.morceaux({k: v for k, v in temps.items() if k in an}, base):
        if cache & set(m.ancetres(i)) or "ASOBO_material_invisible" in ma.get("extensions", {}) or "CLIC" in ma.get("name", ""): continue
        me = bpy.data.meshes.new(nom); me.from_pydata(np.stack([X[:, 0], -X[:, 2], X[:, 1]], 1).tolist(), [], I.tolist()); me.materials.append(FOND if "fond" in opts else DEUX if ma.get("doubleSided") else UN); o = bpy.data.objects.new(nom, me); SC.collection.objects.link(o); tot += 0 if "fond" in opts else len(I)
print("triangles du modele :", tot)
SC.render.engine = "CYCLES"; SC.cycles.samples = 1; SC.cycles.use_denoising = False; SC.cycles.max_bounces = 0; SC.cycles.pixel_filter_type = "BOX"; SC.cycles.filter_width = .01; SC.render.resolution_x = SC.render.resolution_y = COTE; SC.render.resolution_percentage = 100; SC.view_settings.view_transform = "Standard"; SC.render.image_settings.file_format = "PNG"; SC.render.use_persistent_data = True; P = bpy.context.preferences.addons["cycles"].preferences
try:
    P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    SC.cycles.device = "GPU"
except Exception as e: print("carte graphique indisponible :", e)
SC.world = bpy.data.worlds.new("M2"); SC.world.use_nodes = True; next(n for n in SC.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.5, .7, .9, 1)
cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005; cam.data.clip_end = 200; cam.data.sensor_width = 36; cam.data.lens = 18 / math.tan(math.radians(float(O.get("champ", 30)) / 2)); C = np.array([float(x) for x in O.get("centre", "0,0,0").split(",")]); n = int(O.get("n", 40)); bas = float(O.get("bas", -.95)); R = []
i = np.arange(n) + .5; h = 1 - i / n * (1 - bas) if bas > -.99 else 1 - 2 * i / n; ph = np.pi * (1 + 5 ** .5) * i; s = np.sqrt(np.clip(1 - h * h, 0, 1)); dirs = np.stack([s * np.cos(ph), h, s * np.sin(ph)], 1)
if O.get("cams") == "helice": dirs = np.vstack([dirs[(dirs[:, 2] > -.35)], [[np.cos(a) * .94, np.sin(a) * .94, -.34] for a in np.radians(np.arange(0, 360, 24))]])      # ni dans le capot, ni juste derriere lui
os.makedirs(D, exist_ok=True); tmp = os.path.join(D, PRE + "_trou_tmp.png")
for d in [float(x) for x in O.get("dist", ".6,1.2,3").split(",")]:
    T = []
    for j, u in enumerate(dirs):
        o, c = B(C + u * d), B(C); z = (o - c).normalized(); hh = Vector((0, 0, 1)) if abs(z.z) < .985 else Vector((0, -1, 0)); x = hh.cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(o) @ Matrix((x, y, z)).transposed().to_4x4(); SC.render.filepath = tmp; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(tmp); a = np.empty(COTE * COTE * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(COTE, COTE, 4); bpy.data.images.remove(im); k = (a[..., 0] > .8) & (a[..., 1] < .3) & (a[..., 2] > .8); T.append(int(k.sum())); R.append((T[-1], d, j, a if T[-1] > 3 else None, k if T[-1] > 3 else None))
    print("distance %.2f m : %d vues, %d avec un trou de plus de 3 pixels, pire %d pixels, total %d" % (d, len(T), sum(t > 3 for t in T), max(T), sum(T)), flush=True)
from itertools import islice
for r, (q, d, j, a, k) in enumerate(sorted((x for x in R if x[3] is not None), key=lambda x: -x[0])[:6]):
    I, J = np.nonzero(k); b = a.copy(); y0, x0 = max(0, int(np.median(I)) - 90), max(0, int(np.median(J)) - 90); im = bpy.data.images.new("v", COTE, COTE); im.pixels.foreach_set(b.ravel()); im.filepath_raw = os.path.join(D, "%s_trou%d.png" % (PRE, r)); im.file_format = "PNG"; im.save(); print("   vue %d a %.2f m, direction %s : %d pixels, au centre (%d, %d) depuis le bas gauche -> %s_trou%d.png" % (j, d, np.round(dirs[j], 2).tolist(), q, np.median(J), np.median(I), PRE, r))
os.path.exists(tmp) and os.remove(tmp); print("trous finis")
