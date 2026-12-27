# -*- coding: utf-8 -*-
"""Rend le module sous la caméra calée sur la photo du constructeur (camera_photo.json), au format exact de la photo.
bl photo.py <blend> <dossier> nom=... [x0= y0= w= h=] [taille=1649] + réglages de voir.py (etat, seul, cache, gris, ech)"""
import sys, os, json
CO = os.environ.get("CO") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "commun")
ICI_ = os.path.dirname(os.path.abspath(__file__)); f_ = os.path.join(CO, "voir.py"); sys.path.insert(0, CO); __file__ = f_
exec(compile(open(f_, encoding="utf8").read(), f_, "exec"), globals())
c = json.load(open(os.path.join(ICI_, "camera_photo.json"))); g = lambda k, d: float(Q.get(k, d)); x0, y0, w_, h_ = g("x0", 0), g("y0", 0), g("w", c["w"]), g("h", c["h"]); W = int(Q.get("taille", 1649)); H = int(round(W * h_ / w_))
R = Matrix(c["R"]); R = Matrix((R[0], R[1], R[2])); pos = Vector((c["pos"][0], c["pos"][1], c["pos"][2])) / 25.4
M = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN; cam.matrix_world = M
cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = c["f"] / w_ * 36; cam.data.shift_x = .5 - (c["cx"] - x0) / w_; cam.data.shift_y = ((c["cy"] - y0) - h_ / 2) / w_; cam.data.type = "PERSP"
ce = Vector((0, 16, 0)); lumiere(ce, (pos - ce).normalized(), 58); SC.render.film_transparent = bool(int(Q.get("vide", 1))); rend(os.path.join(OUT, Q.get("nom", "photo_rendu") + ".png"), W, H)
