# Blender : rendus au meme cadre que des morceaux de photo d'origine. args : fichier.blend cadres.json [gris=1] [ech=32] [seul=..] [cache=..]
import sys, os, json
sys.dont_write_bytecode = True; SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/"
A = sys.argv[sys.argv.index("--") + 1:]; J = json.load(open(A[1])); sys.argv = sys.argv[:sys.argv.index("--") + 1] + [A[0], os.path.dirname(A[1]) + "/vues", "nom=rien"] + A[2:]
exec(compile(open(SRC + "voir_fus.py", encoding="utf8").read().replace("__file__", repr(SRC + "voir_fus.py")), "voir_fus", "exec"))
bg.inputs[1].default_value = float(Q.get("monde", 1.3))
if Q.get("lampe"):                                                             # eclairage de la cabine : une grande nappe sous le plafond, une autre du cote droit
    for (x, y, a, en, t) in ((0, 27, -205, 1.0, 30), (-14, 12, -196, .7, 24), (2, 14, -238, .5, 20)):
        l = bpy.data.objects.new("LAMPE", bpy.data.lights.new("LAMPE", "AREA")); SC.collection.objects.link(l); v = VB3 @ Vector((x, y, a)) * IN; l.location = v; c = VB3 @ Vector((22, 4, -212)) * IN; l.rotation_euler = (c - v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t * IN; l.data.energy = float(Q["lampe"]) * en
AXE_ = {"aj": ((13.61, 33.75, -196.), (14.30, 31.97, -240.), {"fhahf651": -102.69, "n960dh": -103.16}), "peau": ((12.71, 33.19, -196.), (12.67, 31.18, -240.), {"fhahf651": -102.53, "n960dh": -103.02})}
for q in J:
    if Q.get("axe") in AXE_: z = AXE_[Q["axe"]]; K.F.AXES["PORTE_CABINE"] = (z[0], z[1], z[2].get(q["ph"], -102.6))
    pose(K.lit(q["etat"])); x0, y0, w, h = q["cadre"]; W_ = q["W"]; H_ = int(round(W_ * h / w)); R = Matrix(q["R"]); pos = Vector(q["pos"]); M = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN; cam.matrix_world = M
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = q["f"] / w * 36; cam.data.shift_x = .5 - (q["cx"] - x0) / w; cam.data.shift_y = ((q["cy"] - y0) - h / 2) / w; ce = Vector(q["centre"]); lumiere(ce, (pos - ce).normalized(), q.get("large", 40)); rend(os.path.join(OUT, "k_%s.png" % q["nom"]), W_, H_)
