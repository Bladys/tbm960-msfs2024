# -*- coding: utf-8 -*-
"""Rend le modele sous l'angle des six photos de la fonderie demontee et de la photo de face du 960 (cameras calees ensemble par t96.py).
blender --background --python voir_fonderie.py -- <fichier.blend> <dossier> tr=F,R,A,B,T,D,P1,P2 [memes options que voir_train.py]
P1 : haut de la face du 960 ; P2 : jupe. L'image couvre la fenetre FEN de la photo entiere, au meme nombre de pixels."""
import sys, os
ICI0 = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(ICI0, "..", "..", "..", "src"); SRC = os.path.normpath(SRC); f = os.path.join(SRC, "voir_train.py"); __file__ = f
exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
CF = json.load(open(os.path.join(ICI0, "..", "ref", "cams_fonderie.json"))); TH = np.array(K.T2H); FEN = dict(P1=(900, 1900, 2300, 1500), P2=(1400, 2950, 1150, 1250))
for v in Q.get("tr", "").split(","):
    if not v: continue
    if v[0] == "P":
        a = np.array(CF["aopa"]); t = np.linalg.norm(a[:3]); k = a[:3] / t; X_ = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + math.sin(t) * X_ + (1 - math.cos(t)) * X_ @ X_; C, fo = a[3:6], a[6]; x0, y0, W_, H_ = FEN[v]
    else: c = CF["cams"][v]; R = np.array(c["R"]); C = np.array(c["C"]); fo = CF["f"]; x0 = y0 = 0; W_, H_ = 1280, 960
    RH = TH[:3, :3] @ R.T @ np.diag([1, -1, -1.]); pH = TH[:3, :3] @ C + TH[:3, 3]
    M = np.eye(4); M[:3, :3] = VB @ RH; M[:3, 3] = VB @ pH * IN; cam.matrix_world = Matrix(M.tolist()); cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = fo / W_ * 36; cam.data.shift_x = cam.data.shift_y = 0
    if v[0] == "P": cam.data.shift_x = (x0 + W_ / 2 - 4043 / 2) / W_; cam.data.shift_y = -(y0 + H_ / 2 - 6061 / 2) / W_
    d = TH[:3, :3] @ -R[2]; ce = K.t(0, 21.5 if v in "FRABP1" else (28 if v == "T" else 14.5), 0); lumiere(ce, d, 14); rend(os.path.join(OUT, "tr_%s.png" % v), W_, H_)
