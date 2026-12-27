# -*- coding: utf-8 -*-
"""Rend des cadrages des photos de la fonderie avec une lumiere qui vient du haut de la photo, comme sur l'original ; le modele (cotes K) est etire dans le repere mesure de la fonderie.
voir_ph.py -- <fichier.blend> <dossier> cadres=<json> [options de voir_train.py]"""
import sys, os
ICI0 = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.normpath(os.path.join(ICI0, "..", "..", "..", "src")); f = os.path.join(SRC, "voir_train.py"); __file__ = f
exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
TH = np.array(K.T2H); J = json.load(open(os.path.join(ICI0, "..", "ref", "sept_sym.json"))); HT = np.linalg.inv(TH); W0 = np.diag([IN, IN, IN, 1.0]); W0[:3, :3] = VB * IN; WT = W0 @ TH; TW = np.linalg.inv(WT)
if Q.get("etire", "1") == "1":
    for o in PIECES:
        if o.hide_render or o["os"] not in ("JAMBE", "corps"): continue
        me = o.data; n = len(me.vertices); V = np.empty(n * 3); me.vertices.foreach_get("co", V); mw = np.array(o.matrix_world); P = V.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]; T = P @ TW[:3, :3].T + TW[:3, 3]; y = T[:, 1]
        T[:, 1] = np.where(y > 21.95, 21.79 + (y - 21.95) / .94, y - .16 * np.clip((y - 20) / 1.95, 0, 1)); P = T @ WT[:3, :3].T + WT[:3, 3]; mi = np.linalg.inv(mw); me.vertices.foreach_set("co", (P @ mi[:3, :3].T + mi[:3, 3]).ravel()); me.update()
SC.view_settings.view_transform = "Standard"; SC.view_settings.look = "None"; SC.view_settings.exposure = float(Q.get("expo", -.35))
for l in LU[1:]: l.hide_render = True
nt.nodes.clear(); bg = nt.nodes.new("ShaderNodeBackground"); bg.inputs[0].default_value = (.36, .36, .37, 1); bg.inputs[1].default_value = float(Q.get("fond", 1.0)); ou = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], ou.inputs[0])
if Q.get("gris"):
    b.inputs["Base Color"].default_value = (.72, .71, .69, 1); b.inputs["Roughness"].default_value = .30
for c in json.load(open(Q["cadres"])):
    k = c["vue"]; R = np.array(J["cams"][k]["R"]); C = np.array(J["cams"][k]["C"]); fo = J["f"]; x0, y0, w_ = c["x0"] / 4, c["y0"] / 4, c["l"] / 4; t = int(c.get("taille", 700))
    RH = TH[:3, :3] @ R.T @ np.diag([1, -1, -1.]); pH = TH[:3, :3] @ C + TH[:3, 3]; M = np.eye(4); M[:3, :3] = VB @ RH; M[:3, 3] = VB @ pH * IN; cam.matrix_world = Matrix(M.tolist()); cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = fo / w_ * 36
    cam.data.shift_x = (x0 + w_ / 2 - 640) / w_; cam.data.shift_y = -(y0 + w_ / 2 - 480) / w_
    ce = np.array(c["c"]); v = -R[1] * 1.0 - R[2] * float(Q.get("vers", .75)); v = v / np.linalg.norm(v); D_ = 26.0; p = ce + v * D_; pw = WT[:3, :3] @ p + WT[:3, 3]; vw = Vector(((WT[:3, :3] @ v) / IN).tolist()); l = LU[0]; l.location = Vector(pw.tolist()); l.rotation_euler = vw.to_track_quat("Z", "Y").to_euler(); l.data.size = float(Q.get("panneau", 16)) * IN; l.data.energy = float(Q.get("watts", 22))
    rend(os.path.join(OUT, c["nom"] + ".png"), t, t)
