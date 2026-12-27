# -*- coding: utf-8 -*-
"""Vues du juge.  bl vues_juge.py <blend> <prefixe> lot=photos930|pres|etats|jours|dos contexte=... remplace=... (reprend le chargement et le decor de regarde.py)"""
import sys, os, json, math
import numpy as np
R = "H:/TBM 980/TBM 960/TBM projet tempo/refonte"; R_ = sys.argv[0]
import mathutils
A0_ = sys.argv[sys.argv.index("--") + 1:]; OPT = dict(a.split("=", 1) for a in A0_[2:] if "=" in a); PRE = A0_[1]
ROUT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(PRE))))
if not os.path.exists(os.path.join(ROUT, "outils", "regarde.py")): ROUT = R
src = open(os.path.join(ROUT, "outils", "regarde.py"), encoding="utf-8").read(); src = src[:src.index('if "etat" in O: pose_etat')]
__file__ = os.path.join(ROUT, "outils", "regarde.py"); exec(compile(src, __file__, "exec"))
import mouvement_fus as MF
T = "H:/TBM 980/TBM 960/TBM projet tempo"
P1 = np.load(os.path.join(T, "pause_2412", "retour_2512", "cam1.npy")); C930 = json.load(open(os.path.join(ROUT, "portes", "cameras.json"), encoding="utf-8"))


def Mo(v): return np.array(MF.etat(cabine=float(v))["PORTE_CABINE"], float)


def tr(M, p): return (M @ np.append(np.array(p, float), 1))[:3]


def tire(o, a, r, f, L, H, cadre, W1, nom, soleil):
    o, a, r = (np.asarray(v, float) for v in (o, a, r)); a = a / np.linalg.norm(a); r = r - (r @ a) * a; r /= np.linalg.norm(r); h = np.cross(r, a); x0, y0, x1, y1 = cadre; w = x1 - x0
    M = Matrix((B(r), B(h), B(-a))).transposed().to_4x4(); M.translation = B(o); cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / w * 36; cam.data.shift_x = ((x0 + x1) / 2 - L / 2) / w; cam.data.shift_y = -((y0 + y1) / 2 - H / 2) / w
    SC.render.resolution_x, SC.render.resolution_y = W1, int(round(W1 * (y1 - y0) / w)); so_.rotation_euler = (-B(soleil)).to_track_quat("-Z", "Y").to_euler(); SC.render.filepath = PRE + nom + ".png"; bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)


def plan(nom, oeil, cible, focale=50, etat=1.0, porte=True, taille=(1300, 1000), haut=(0, 1, 0), sol=None):
    """oeil, cible en pouces, porte FERMEE ; porte=True : le point de vue est emporte par la porte."""
    pose_etat(dict(cabine=etat)); o, c, h = np.array(oeil, float), np.array(cible, float), np.array(haut, float)
    if porte and etat > 0:
        M = Mo(etat); o, c, h = tr(M, o), tr(M, c), M[:3, :3] @ h
    a = c - o; a /= np.linalg.norm(a)
    if abs(a @ (h / np.linalg.norm(h))) > .97: h = np.array((0, 0, 1.0))
    r = np.cross(a, h); s = -a + np.array((.25, .55, .15)) if sol is None else np.array(sol, float)
    tire(o * IN, a, r, focale / 36 * taille[0], taille[0], taille[1], (0, 0) + tuple(taille), taille[0], nom, s)


lot = OPT["lot"]
if lot == "photos930":
    for v in ("930_8", "930_9"):
        k = next(x for x in C930 if x.startswith(v)); K = np.array(C930[k]["cam"], float); L, H = C930[k]["taille"]; pose_etat(dict(cabine=1.0))
        tire(K[:3], K[3:6], K[6:9], H / 2 / float(K[9]), L, H, (0, 0, L, H), 1400, v, (.5, .8, .2) if v == "930_8" else (.8, .5, .2))
    pose_etat(dict(cabine=1.0)); cy, cp, cr = P1[3:6]; a = np.array([np.sin(cy) * np.cos(cp), np.sin(cp), np.cos(cy) * np.cos(cp)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); h = np.cross(r, a); r = r * np.cos(cr) + h * np.sin(cr); cx, cy_, f = P1[7], P1[8], P1[6]
    M = Mo(1.0); Q = np.array([tr(M, (x, y, z)) for x in (18, 26) for y in (-18, 30) for z in (-196, -240)]) * IN; h = np.cross(r, a); d = Q - P1[:3]; z = d @ a; u, w = cx + f * (d @ r) / z, cy_ - f * (d @ h) / z
    x0, x1, y0, y1 = u.min() - 60, u.max() + 60, w.min() - 40, w.max() + 190; tire(P1[:3], a, r, f, 2 * cx, 2 * cy_, (x0, y0, x1, y1), 1100, "user1", (.62, .70, .36))
elif lot == "pres":
    # 1 m (39 in) et 30 cm (12 in), endroits choisis par le juge
    plan("face_1m", (-32, 4, -218), (22, 4, -218), 32, taille=(1400, 1400))
    plan("bas_1m", (-12, -28, -202), (21, -6, -218), 35, taille=(1400, 1100))
    plan("hublot_30", (10, 13, -219), (22, 8, -213), 45)
    plan("accoudoir_30", (10, 8, -222), (21.5, 2, -229), 45)
    plan("accoudoir_dessus", (10, 14, -236), (21.5, 2, -227), 45)
    plan("charniere_30", (6, 22, -208), (15.5, 29, -214), 45)
    plan("charniere_1m", (-10, 10, -218), (16, 27, -218), 50, taille=(1600, 800))
    plan("voyants_30", (11, 14, -207), (22, 10, -204), 55)
    plan("levier_30", (11, 5, -219), (22, 10.5, -214), 50)
    plan("coin_haut_av_30", (10, 17, -207), (20, 24, -198), 45)
    plan("coin_haut_ar_30", (10, 17, -229), (20, 24, -238), 45)
    plan("chant_av_haut_30", (22, 12, -184), (23, 14, -196), 45)
    plan("chant_ar_haut_30", (20, 20, -251), (22, 17, -239), 45)
    plan("chant_bas_milieu_30", (18, -28, -214), (21.5, -16.5, -218), 45)
    plan("renfoncement_coin_30", (11, -2, -207), (21, -11, -200), 45)
    plan("renfoncement_bas_30", (11, -12, -222), (21, -9, -211), 45)
    plan("dehors_av_1m", (52, 8, -172), (21, 4, -213), 45, taille=(1400, 1100))
    plan("dehors_ar_1m", (52, 0, -268), (21, 2, -222), 45, taille=(1400, 1100))
    plan("dehors_dessus_1m", (55, 28, -218), (20, 6, -218), 45, taille=(1400, 1100))
elif lot == "cadre":
    plan("fixe_haut_av_30", (34, 20, -205), (21, 25, -197), 45, porte=False)
    plan("fixe_haut_ar_30", (34, 20, -230), (21, 25, -240), 45, porte=False)
    plan("fixe_bas_av_30", (36, -6, -207), (21, -15, -198), 45, porte=False)
    plan("fixe_bas_ar_30", (36, -4, -228), (21, -15, -237), 45, porte=False)
    plan("seuil_1m", (52, 14, -218), (20, -15, -218), 45, porte=False, taille=(1400, 900))
    plan("seuil_30", (30, -6, -224), (20.5, -17, -218), 40, porte=False)
    plan("interieur_cadre_av", (0, 12, -222), (21, 8, -196), 30, porte=False, taille=(1000, 1300))
    plan("interieur_cadre_ar", (0, 12, -214), (21, 8, -240), 30, porte=False, taille=(1000, 1300))
    plan("karman_dessous_1m", (48, -40, -190), (23, -19, -204), 45, porte=False, sol=(.7, -.5, .3))
    plan("karman_arriere_30", (36, -17, -217), (24, -20, -204), 40, porte=False, sol=(.8, .3, -.5))
elif lot == "etats":
    for e in (0.0, 0.5, 1.0):
        n = str(int(e * 100))
        plan("dehors_%s" % n, (108, 18, -172), (20, 8, -218), 50, etat=e, porte=False, taille=(1100, 1100), sol=(.8, .7, .3))
        plan("dedans_%s" % n, (-20, 18, -252), (20, 2, -208), 24, etat=e, porte=False, taille=(1200, 1000), sol=(-.3, .8, .2))
    plan("avant_50", (42, 4, -150), (20, 4, -218), 70, etat=.5, porte=False, taille=(1100, 1100))
    plan("sous_porte_50", (48, -18, -218), (24, 12, -218), 40, etat=.5, porte=False, taille=(1400, 900), sol=(.8, -.3, .3))
elif lot in ("jours", "dos"):
    m = bpy.data.materials.new("JUGE"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); so = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(em.outputs[0], so.inputs[0])
    SC.view_settings.view_transform = "Standard"; SC.view_settings.look = "None"; SC.view_settings.exposure = 0
    nw = SC.world.node_tree; nw.nodes.clear(); ow = nw.nodes.new("ShaderNodeOutputWorld"); bg = nw.nodes.new("ShaderNodeBackground"); nw.links.new(bg.outputs[0], ow.inputs[0]); bg.inputs[0].default_value = (1, 0, 1, 1); bg.inputs[1].default_value = 1.0
    so_.data.energy = 0
    if lot == "jours":
        em.inputs[0].default_value = (0, 0, 0, 1)
    else:
        g = nt.nodes.new("ShaderNodeNewGeometry"); lw = nt.nodes.new("ShaderNodeLayerWeight"); ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs[3].default_value = .5; ramp.inputs[4].default_value = .05; nt.links.new(lw.outputs["Facing"], ramp.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; ins = [x for x in mix.inputs if x.type == "RGBA"]; nt.links.new(g.outputs["Backfacing"], mix.inputs[0]); nt.links.new(ramp.outputs[0], ins[0]); ins[1].default_value = (1, 0, 0, 1); nt.links.new(next(x for x in mix.outputs if x.type == "RGBA"), em.inputs[0])
        bg.inputs[0].default_value = (.5, .65, .9, 1)
    SC.view_layers[0].material_override = m; SC.cycles.samples = 8; SC.cycles.use_denoising = False; SC.cycles.filter_width = .8
    if lot == "jours":
        for n, o, c in (("milieu", (-6, 6, -218), (22, 4, -218)), ("avant", (-2, 8, -236), (22, 2, -204)), ("arriere", (-2, 8, -200), (22, 2, -232)), ("haut", (0, -8, -218), (17, 24, -218)), ("bas", (2, 18, -218), (22, -12, -218))):
            plan("jour_" + n, o, c, 18, etat=0.0, porte=False, taille=(1600, 1600))
    else:
        plan("dos_930_dedans", (-32, 4, -218), (22, 4, -218), 32, taille=(1400, 1400))
        plan("dos_bas", (-12, -28, -202), (21, -6, -218), 35, taille=(1400, 1100))
        plan("dos_dehors_av", (52, 8, -172), (21, 4, -213), 45, taille=(1400, 1100))
        plan("dos_dehors_ar", (52, 0, -268), (21, 2, -222), 45, taille=(1400, 1100))
        plan("dos_cadre", (55, 10, -218), (20, 4, -218), 35, porte=False, taille=(1400, 1400))
        plan("dos_karman", (48, -40, -190), (23, -19, -204), 45, porte=False)
# noms gardes
base_ = lambda n: n[:-4] if len(n) > 4 and n[-4] == "." and n[-3:].isdigit() else n
if lot == "etats" and "contexte" in O:
    pre = ("PORTE_CABINE", "PC_", "VERIN_CAB", "CABLE_CAB", "AXE_PORTE_CABINE", "AXE_PC", "AXE_VERIN_CAB")
    a_ = {base_(o.name) for o in N if base_(o.name).startswith(pre)}; b_ = {base_(o.name) for o in bpy.data.objects if o not in N and base_(o.name).startswith(pre)}
    print("NOMS avant", len(a_), "essai", len(b_), "manquent", sorted(a_ - b_), "nouveaux", sorted(b_ - a_))
