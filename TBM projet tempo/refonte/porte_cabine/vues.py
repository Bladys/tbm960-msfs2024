# -*- coding: utf-8 -*-
"""Vues fixes de la porte de cabine : memes cameras que les photos et que les images du 930, et gros plans a 30 cm (donnes porte fermee, emportes par la porte).
bl vues.py <fichier.blend> <prefixe des images> vues=930_8,930_9,haut,user1,cab960,chant_ar,coin_av,levier,pointe,...  [passes=32] [remplace=porte_cabine,karman,escalier] [contexte=...] [large_img=1400] [etat=...]"""
import sys, os, json, math
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = "H:/TBM 980/TBM 960/TBM projet tempo"
A0_ = sys.argv[sys.argv.index("--") + 1:]; OPT = dict(a.split("=", 1) for a in A0_[2:] if "=" in a); PRE = A0_[1]
src = open(os.path.join(R, "outils", "regarde.py"), encoding="utf-8").read(); src = src[:src.index('if "etat" in O: pose_etat')]; src = src.replace("groupe(list(bpy.data.objects))", "BASE_ = {o.name for o in bpy.data.objects}; groupe(list(bpy.data.objects))", 1)
__file__ = os.path.join(R, "outils", "regarde.py"); exec(compile(src, __file__, "exec"))
import mouvement_fus as MF
Mo = np.array(MF.etat(cabine=1.0)["PORTE_CABINE"], float)                       # porte ouverte, repere H en pouces
C930 = json.load(open(os.path.join(R, "portes", "cameras.json"), encoding="utf-8")); P1 = np.load(os.path.join(T, "pause_2412", "retour_2512", "cam1.npy"))


def base_cam(p):
    cy, cp, cr = p[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); return a, r * np.cos(cr) + h * np.sin(cr)


def tire(o, a, r, f, L, H, cadre, W1, nom, soleil):
    """camera libre : oeil o (metres, repere H), axe a, droite r, focale f en pixels de l'image L x H, cadre en pixels."""
    o, a, r = (np.asarray(v, float) for v in (o, a, r)); a = a / np.linalg.norm(a); r = r - (r @ a) * a; r /= np.linalg.norm(r); h = np.cross(r, a); x0, y0, x1, y1 = cadre; w = x1 - x0; q = B
    M = Matrix((q(r), q(h), q(-a))).transposed().to_4x4(); M.translation = q(o); cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / w * 36; cam.data.shift_x = ((x0 + x1) / 2 - L / 2) / w; cam.data.shift_y = -((y0 + y1) / 2 - H / 2) / w
    SC.render.resolution_x, SC.render.resolution_y = W1, int(round(W1 * (y1 - y0) / w)); so_.rotation_euler = (-B(soleil)).to_track_quat("-Z", "Y").to_euler(); SC.render.filepath = PRE + nom + ".png"; bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)


def lampes(l):
    for x in [x for x in SC.objects if x.name.startswith("APPOINT")]: bpy.data.objects.remove(x)
    for n_, x_ in enumerate(l):
        l_ = bpy.data.lights.new("APPOINT%d" % n_, "AREA"); l_.energy = x_[3]; l_.size = (x_[4] if len(x_) > 4 else 16) * IN; l_.color = (1, .96, .90); m_ = bpy.data.objects.new("APPOINT%d" % n_, l_); m_.location = B(x_[:3]) * IN; SC.collection.objects.link(m_)


def K10(K, L, H): return K[:3], K[3:6], K[6:9], H / 2 / float(K[9])


# gros plans : (oeil, cible, haut) en pouces dans H porte FERMEE, largeur vue a la cible en pouces, emporte (1) ou non (0) par la porte ouverte, taille, soleil
GP = dict(
    bord_ba=((17.5, -27.0, -204.0), (22.2, -18.2, -205.5), (0, 1, 0), 5.0, 1, (1300, 1000), (.2, -.8, .5)),
    bord_ar=((22.0, -4.5, -249.5), (22.6, -5.0, -239.0), (0, 1, 0), 5.0, 1, (1000, 1200), (.5, .4, -.8)),
    chant_ar=((23.0, 3.6, -250.5), (22.6, 5.2, -238.6), (0, 1, 0), 9.0, 1, (1000, 1300), (.6, .5, -.8)),
    chant_ar2=((14.5, 8.0, -249.0), (21.4, 6.0, -238.3), (0, 1, 0), 15.0, 1, (1100, 1300), (.4, .6, -.6)),
    coin_av=((12.0, -25.0, -190.5), (21.5, -14.5, -200.0), (0, 1, 0), 15.0, 1, (1300, 1000), (.2, -.8, .6)),
    coin_ar=((10.0, -25.0, -247.0), (18.0, -14.5, -235.5), (0, 1, 0), 15.0, 1, (1300, 1000), (.2, -.8, -.6)),
    coin_arb=((8.0, -14.0, -243.0), (19.5, -14.0, -235.5), (0, 1, 0), 12.0, 1, (1200, 1000), (-.7, -.3, -.6)),
    coin_arc=((18.0, -10.0, -252.0), (20.0, -14.0, -236.5), (0, 1, 0), 12.0, 1, (1200, 1000), (-.3, -.3, -.8)),
    crochet=((10.5, -24.5, -200.0), (20.6, -16.0, -207.7), (0, 1, 0), 8.0, 1, (1300, 1000), (.1, -.8, .5)),
    levier=((6.0, 14.0, -210.0), (22.3, 10.6, -213.0), (0, 1, 0), 18.0, 1, (1400, 900), (.3, -.6, .8)),
    pointe=((24.0, -34.0, -193.0), (24.5, -19.8, -206.0), (1, 0, 0), 24.0, 1, (1400, 900), (.4, -.8, .5)),
    pointe2=((34.0, -30.0, -186.0), (25.0, -18.5, -200.5), (0, 1, 0), 16.0, 1, (1400, 1000), (.6, -.5, .7)),
    fixe=((37.0, -8.0, -217.0), (24.5, -19.0, -203.5), (0, 1, 0), 16.0, 0, (1400, 1000), (.8, .7, -.3)),
    fixe2=((29.0, -27.0, -217.0), (24.5, -19.5, -203.0), (0, 1, 0), 14.0, 0, (1400, 1000), (.8, -.2, -.5)),
    gache=((33.0, -4.0, -214.0), (20.0, -16.8, -207.7), (0, 1, 0), 9.0, 0, (1300, 1000), (.8, .7, .2)),
    cadre_ar=((26.0, 12.0, -217.0), (23.0, 9.0, -240.5), (0, 1, 0), 22.0, 0, (1000, 1300), (.8, .5, .5)),
    cadre_av=((26.0, 14.0, -222.0), (23.6, 10.0, -196.0), (0, 1, 0), 24.0, 0, (1000, 1300), (.8, .5, -.5)),
    niche_av=((11.0, -6.5, -207.5), (20.8, -12.8, -199.6), (0, 1, 0), 9.0, 1, (1300, 1000), (.1, -.7, .4)),
    chant_av=((24.5, 6.0, -183.0), (23.8, 6.0, -197.4), (0, 1, 0), 15.0, 1, (900, 1300), (.6, .5, .8)),
    levier2=((9.0, 16.5, -207.0), (21.4, 13.0, -211.0), (0, 1, 0), 13.0, 1, (1400, 900), (.3, -.6, .8)),
    bouton=((11.0, 16.6, -194.5), (22.7, 15.8, -192.1), (0, 1, 0), 5.0, 0, (1000, 1000), (.3, .6, .4)),
    bouton_ext=((34.0, 2.6, -251.0), (22.96, 1.97, -251.74), (0, 1, 0), 4.5, 0, (1000, 1000), (.8, .5, .2)),
    poignee=((40.0, 6.0, -210.0), (24.4, 3.6, -213.5), (0, 1, 0), 15.0, 1, (1400, 900), (.8, .5, .3)),
    voyant=((12.5, 10.6, -203.5), (21.9, 10.1, -203.3), (0, 1, 0), 6.0, 1, (1300, 900), (.3, .6, .4)),
    coussin=((8.0, 12.0, -224.0), (21.8, 3.9, -229.0), (0, 1, 0), 14.0, 1, (1300, 900), (.2, -.5, .6)),
    niche_z=((14.5, -8.7, -204.5), (20.6, -12.3, -199.3), (0, 1, 0), 3.6, 1, (1300, 1000), (-.6, -.5, .4)),
    niche=((2.0, -4.0, -212.0), (22.0, -2.5, -210.0), (0, 1, 0), 30.0, 1, (1200, 1200), (.1, -.7, .4)),
    poche=((0.0, 6.0, -222.0), (21.0, 0.0, -229.0), (0, 1, 0), 24.0, 1, (1300, 1100), (.1, -.6, .5)),
    charniere=((6.0, 20.0, -206.0), (13.5, 31.0, -214.0), (0, 1, 0), 20.0, 0, (1400, 900), (.8, .6, .3)),
    face=((-52.0, 6.0, -218.0), (22.0, 6.0, -218.0), (0, 1, 0), 60.0, 1, (1300, 1300), (.05, -.6, .5)),
    seuil=((48.0, 12.0, -205.0), (20.0, -15.0, -218.0), (0, 1, 0), 50.0, 0, (1500, 950), (.8, .7, .2)),
    ferme=((90.0, 10.0, -200.0), (24.0, 6.0, -218.0), (0, 1, 0), 64.0, 0, (1300, 1200), (.9, .7, .4)))
OUV = dict(cabine=1.0)
if OPT.get("brut"):                                                             # fichier seulement construit (fus1.blend) : ses objets suivent leur groupe par simple matrice, sans noeuds
    VB = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); ECH = np.diag([IN, IN, IN, 1.0]); BRUTS = [(o, o.matrix_world.copy()) for o in bpy.data.objects if o.type == "MESH" and "os" in o and o.get("module") in OPT["brut"].split(",") and o.name in BASE_]; vieux = pose_etat; print("bruts", len(BRUTS))
    try:
        import atlas as AT_
        for o_, _ in BRUTS:
            if o_.get("normales") != "champ" and len(o_.data.polygons): AT_.normales_ponderees(o_)
    except Exception as e_: print("normales non ponderees", e_)

    def pose_etat(e):
        vieux(e); M = MF.etat(**e)
        for o, m0 in BRUTS: o.matrix_world = Matrix((VB @ ECH @ np.array(M.get(o["os"], np.eye(4)), float) @ np.linalg.inv(ECH) @ np.linalg.inv(VB)).tolist()) @ m0
        bpy.context.view_layer.update()
for v in OPT.get("vues", "930_8,930_9").split(","):
    e = lit(OPT["etat"]) if "etat" in OPT else OUV; SC.view_settings.exposure = float(O.get("expo", 0)); lampes([]); W1 = int(OPT.get("large_img", 1400))
    if v in ("930_8", "930_9"):
        k = next(x for x in C930 if x.startswith(v)); L, H = C930[k]["taille"]; pose_etat(e); o, a, r, f = K10(np.array(C930[k]["cam"], float), L, H); tire(o, a, r, f, L, H, (0, 0, L, H), W1, v, (.5, .8, .2) if v == "930_8" else (.8, .5, .2))
    elif v.startswith("loin"):         # loin8, loin10, loin13 : le joueur debout du cote de user_1, a 8, 10 ou 13 m ; loinb.. : meme distance, de l'arriere ; pixels comme dans le jeu (60 degres sur 2560 points)
        pose_etat(e); de = v[4:].startswith("b"); D_ = float(v[4:].lstrip("b")); c_ = (Mo @ np.array((22.0, 2.0, -218.0, 1.0)))[:3] * .4 + np.array((24.0, -12.0, -218.0)) * .6; d_ = P1[:3] / IN - c_; d_[1] = 0; d_ /= np.linalg.norm(d_); d_[2] *= -1 if de else 1; o = c_ * IN + d_ * D_; o[1] = P1[1]; a = c_ * IN - o; dist = np.linalg.norm(a); a /= dist; r = np.cross(a, (0, 1.0, 0)); f = 2217.0; w1 = int(3.3 * f / dist); h1 = int(3.0 * f / dist); print("loin", v, "oeil", np.round(o, 2), "taille", w1, h1); tire(o, a, r, f, w1, h1, (0, 0, w1, h1), w1, v, (.62, .70, .36) if not de else (.62, .70, -.30))
    elif v in ("ho_ar", "dh_ar"):      # coin arriere bas sous les cameras des photos de F-HAHF et N960DH
        Q_ = json.load(open(os.path.join(SF, "photos_fus.json"), encoding="utf8")); q_ = Q_["vues"][v[:2] + "_cabine"]; c_ = Q_["cameras"][q_["photo"]]; k_ = q_["w"] / 1200; x_, y_ = q_["x0"] + 850 * k_, q_["y0"] - 12 * k_; pose_etat(e); R_ = np.array(c_["R"], float); tire(np.array(c_["pos"], float) * IN, R_[2], R_[0], c_["f"], c_["w"], c_["h"], (x_, y_, x_ + 280 * k_, y_ + 140 * k_), W1, v, (.5, .8, .2))
    elif v == "haut": pose_etat(e); o, a, r, f = K10(np.load(os.path.join(R, "portes", "cam_hahf_portes.npy")).astype(float), 1540, 1056); tire(o, a, r, f, 1540, 1056, (858, 44, 1452, 396), W1, v, (.75, .6, .3))
    elif v == "cab960":
        pose_etat({}); o, a, r, f = K10(np.load(os.path.join(R, "portes", "cam_cab960.npy")).astype(float), 1518, 1260); lampes([(0, 31, -185, 14), (0, 31, -215, 14), (0, 31, -245, 14)]); SC.view_settings.exposure = float(O.get("expo", .5)); tire(o, a, r, f, 1518, 1260, (0, 0, 1518, 1260), W1, v, (-.5, .8, .2))
    elif v.startswith("user1"):
        pose_etat(dict(cabine=1.0)); a, r = base_cam(P1); cx, cy, f = P1[7], P1[8], P1[6]; Q = np.array([(x, y, z) for x in (18, 26) for y in (-18, 30) for z in (-196, -240)], float); Q = np.c_[Q, np.ones(len(Q))] @ Mo.T[:, :3] * IN; h = np.cross(r, a); d = Q - P1[:3]; z = d @ a; u, w = cx + f * (d @ r) / z, cy - f * (d @ h) / z; m = 25; x0, x1, y0, y1 = u.min() - m, u.max() + m, w.min() - m, w.max() + m; print("cadre user1", [round(q) for q in (x0, y0, x1, y1)])
        L2, H2 = 2 * cx, 2 * cy; tire(P1[:3], a, r, f, L2, H2, (x0, y0, x1, y1), W1, v, (.62, .70, .36))
    else:
        o, c, h, lar, emp, (w1, h1), sol = GP[v]; pose_etat(e if v != "ferme" else {}); X = [np.array(q, float) for q in (o, c)]; h = np.array(h, float); sol = np.array(sol, float)
        if emp and e.get("cabine", 0) > .99: X = [(Mo @ np.append(q, 1))[:3] for q in X]; h = Mo[:3, :3] @ h; sol = Mo[:3, :3] @ sol; sol = sol if sol[1] > 0 else sol * (1, -1, 1)
        a = X[1] - X[0]; D = np.linalg.norm(a); a /= D; r = np.cross(a, h); f = w1 / (lar / D); tire(X[0] * IN, a, r, f, w1, h1, (0, 0, w1, h1), w1, v, sol)
