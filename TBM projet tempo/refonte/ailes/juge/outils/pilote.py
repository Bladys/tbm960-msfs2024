# -*- coding: utf-8 -*-
"""Toutes les vues du juge en un seul Blender : regarde_juge.py puis voir.py plusieurs fois."""
import sys, os, runpy, traceback, math, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI))); os.environ["FAMILLE"] = "aile"
BL = R + "/essais/juge_ailes/projet/TBM960_AILES.blend"; IMG = R + "/ailes/juge/images"; CTX = R + "/avion/projet/TBM960_FUSELAGE.blend"; VOIR = R + "/atelier/commun/voir.py"
quoi = sys.argv[sys.argv.index("--") + 1:] or ["finit", "regarde", "voir", "controle"]

def lance(script, args):
    t = time.time(); sys.argv = ["blender", "--"] + args
    try: runpy.run_path(script, run_name="__main__")
    except SystemExit: pass
    except Exception: traceback.print_exc()
    print("FAIT", os.path.basename(script), args[1][-30:], "%.0f s" % (time.time() - t), flush=True)

def cam(nom, pos, cible, large=None):
    """vue libre : oeil et cible en pouces (repere H) ; focale 70 : large = distance * 36 / 70"""
    d = [p - c for p, c in zip(pos, cible)]; dist = math.sqrt(sum(x * x for x in d)); l = large or dist * 36 / 70
    return "%s/%s.png;%s;%s;%.2f" % (IMG, nom, ",".join("%g" % v for v in cible), ",".join("%g" % (v / dist) for v in d), dist * 36 / 70)

if "finit" in quoi:
    os.environ["ATLAS"] = "2048"
    lance(R + "/atelier/commun/finaliser.py", [R + "/essais/juge_ailes", R + "/essais/juge_ailes/projet"])
    assert os.path.exists(BL), "finition ratee"

if "regarde" in quoi:
    V = []
    # joueur debout a 2 m (79 po), oeil a y = +8
    V.append(cam("g_2m_bout_avant", (262, 12, -66), (232, 4, -140)))
    V.append(cam("g_2m_bout_arriere", (262, 12, -232), (228, 3, -162)))
    V.append(cam("g_2m_dessous", (185, -42, -100), (170, -7, -155)))
    V.append(cam("g_2m_dessus_milieu", (150, 36, -205), (140, -7, -160)))
    V.append(cam("g_2m_racine_dessus", (75, 30, -75), (45, -15, -145)))
    V.append(cam("d_2m_bout_avant", (-262, 12, -66), (-232, 4, -140)))
    V.append(cam("d_2m_dessus", (-190, 36, -90), (-170, -2, -155)))
    # gros plans a 30 cm environ (12 a 20 po), endroits que l'auteur n'a pas montres
    V.append(cam("g_30_racine_boudin", (36, -4, -114), (31.5, -17, -133)))
    V.append(cam("d_30_racine_boudin", (-36, -4, -114), (-31.5, -17, -133)))
    V.append(cam("g_30_racine_dessus_ar", (44, 6, -160), (31, -14, -168)))
    V.append(cam("g_30_fin_boudin", (236, 14, -122), (229.5, 3.5, -135)))
    V.append(cam("g_30_amarrage", (180, -20, -153), (171, -8.5, -163)))
    V.append(cam("g_30_air_oat", (222, -16, -141), (212, -2.5, -152)))
    V.append(cam("g_30_trappe_dessus", (122, 10, -142), (123.5, -5.5, -153.5)))
    V.append(cam("g_30_trappe_dessous", (148, -30, -143), (149.9, -11, -153.5)))
    V.append(cam("g_30_marche", (46, 3, -125), (40, -12.5, -140)))
    V.append(cam("g_30_winglet_pointe", (262, 46, -176), (253, 33, -165)))
    V.append(cam("g_30_winglet_pied_dessous", (246, -13, -143), (240, 2, -156)))
    V.append(cam("g_30_winglet_interieur", (228, 22, -138), (246, 14, -155)))
    V.append(cam("d_30_feux", (-246, 8, -121), (-240, 4, -138)))
    V.append(cam("d_30_palette", (-181, 6, -117), (-174, -3.5, -131)))
    V.append(cam("d_30_bouchon", (-196, 17, -138), (-201, 2.9, -149)))
    V.append(cam("d_30_dessous_trappe", (-118, -32, -143), (-125, -13.5, -153.5)))
    Z = [cam("z_dessus_g", (175, 110, -60), (140, -7, -155)), cam("z_dessous_g", (175, -110, -70), (140, -11, -155)), cam("z_bout_g", (285, 30, -75), (232, 4, -145)), cam("d_z_dessus", (-175, 110, -235), (-140, -7, -160))]
    a = [BL, IMG + "/g_base.png", "contexte=" + CTX, "photos=j961_bout,j961_aile,j961_dessous,j554_bout,j330_racine", "large_photo=1800", "passes=32", "taille=1200x900", "centre=%d,%d,%d" % (140, -8, -155), "dir=.5,.5,.7", "large=250"]
    a += ["vue%02d=%s" % (i + 1, v) for i, v in enumerate(V)] + ["zvue%d=%s" % (i + 1, v) for i, v in enumerate(Z)]
    lance(ICI + "/regarde_juge.py", a)

if "voir" in quoi:
    base = [BL, IMG + "/v0", "vues=DESSUS,DESSOUS,AV,AR,PHOTO,BOUT,FEUX,AILERON,AILERON_BAS,VOLET,VOLET_HAUT,RAIL_I,RAIL_C,RAIL_E", "taille=1200", "ech=32"]
    lance(VOIR, base)
    lance(VOIR, [BL, IMG + "/v1", "vues=VOLET,VOLET_HAUT,RAIL_I,RAIL_C,RAIL_E,AR,PHOTO_AR,PHOTO_BAS", "etat=volet:1", "taille=1200", "ech=32"])
    for i, (nom, c, p) in enumerate((("derriere_volet_2m", (150, -5, -256), (110, -18, -182)), )):
        d = [a - b for a, b in zip(p[:0] or c, p)]
        lance(VOIR, [BL, IMG + "/v1", "centre=%g,%g,%g" % p, "dir=%g,%g,%g" % tuple(a - b for a, b in zip(c, p)), "large=42", "focale=70", "nom=" + nom, "etat=volet:1", "taille=1400", "ech=32"])
    lance(VOIR, [BL, IMG + "/v1", "centre=60,-22,-178", "dir=.1,.25,-1", "large=34", "focale=70", "nom=volet_racine_fente", "etat=volet:1", "taille=1200", "ech=32"])
    lance(VOIR, [BL, IMG + "/v1", "centre=150,-13,-177", "dir=.15,-.8,-.45", "large=16", "focale=60", "nom=volet_sous_fente", "etat=volet:1", "taille=1200", "ech=32"])
    lance(VOIR, [BL, IMG + "/v5", "centre=115,-12,-180", "dir=1,.05,-.05", "large=30", "focale=85", "nom=profil_volet", "etat=volet:0.45", "cache=VOLET_", "taille=1200", "ech=24"])
    lance(VOIR, [BL, IMG + "/va", "vues=AILERON,AILERON_BAS", "etat=aileron:-20", "taille=1200", "ech=24"])
    lance(VOIR, [BL, IMG + "/vb", "vues=AILERON,AILERON_BAS", "etat=aileron:15,tab:14", "taille=1200", "ech=24"])
    lance(VOIR, [BL, IMG + "/vd", "cote=d", "vues=DESSUS,DESSOUS,AILERON,BOUT,FEUX,RAIL_C", "taille=1200", "ech=24"])
    lance(VOIR, [BL, IMG + "/gris", "vues=DESSUS,DESSOUS,PHOTO,BOUT", "gris=1", "taille=1200", "ech=16"])

if "controle" in quoi:
    C = R + "/atelier/commun/"
    lance(ICI + "/controle_juge.py", [BL, "controle"])
    lance(C + "perce.py", [BL, "vues=DESSUS,DESSOUS,AV,AR,PHOTO,PHOTO_BAS,BOUT,VOLET,VOLET_HAUT,AILERON,AILERON_BAS", "W=640", "seuil=6"])
    lance(C + "perce.py", [BL, "vues=VOLET,VOLET_HAUT,AR,PHOTO_AR,PHOTO_BAS", "etat=volet:1", "W=640", "seuil=6"])
