# regarde.py en entier (photos calees), puis mes vues avec focale 35
import os, sys, bpy
J = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(os.path.dirname(os.path.dirname(J)), "outils", "regarde.py")
g = dict(__file__=R, __name__="regarde_bis"); src = open(R, encoding="utf8").read(); k = src.index('\ntoles()\nif "etat"'); exec(compile(src[:k], R, "exec"), g)
# aux memes reglages que regarde.py, avec en plus les ailes et le capot moteur autour
P_ = os.path.join(os.path.dirname(os.path.dirname(J)), "avion", "projet")
for nom in ("TBM960_AILES.blend", "TBM960_MOTEUR.blend"):
    with bpy.data.libraries.load(os.path.join(P_, nom), link=False) as (x, y): y.objects = x.objects
    N = [o for o in y.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]
    for o in N: g["SC"].collection.objects.link(o)
    g["groupe"](N); print("contexte", nom, len(N))
exec(compile(src[k:], R, "exec"), g)
SC, vue, O = g["SC"], g["vue"], g["O"]
OUT = O["sortie"]; os.makedirs(OUT, exist_ok=True)
def rend(n, c, d, l, f=35, taille=(1400, 1000)):
    SC.render.resolution_x, SC.render.resolution_y = taille; vue(os.path.join(OUT, n + ".png"), c, d, l, f)
# a 2 m (78 in), joueur debout
for n, c, d in (("j_avg", "22,8,-112", ".72,.14,.68"), ("j_avd", "-22,8,-112", "-.72,.14,.68"), ("j_arg", "22,6,-262", "1,.14,-.35"), ("j_ard", "-22,6,-262", "-1,.14,-.35"),
                ("j_flg", "26,4,-178", "1,.2,.1"), ("j_fld", "-26,4,-178", "-1,.2,.1")):
    rend(n, c, d, "80", 35, (1600, 1100))
# cadrages user_1 (profil gauche, portes ouvertes) et user_2 (poste vers l'avant gauche)
g["pose_etat"]({"cabine": 1, "pilote": 1}); rend("u1_profil", "0,18,-155", "1,.04,.03", "500", 50, (2000, 880))
rend("u1_pres_portes", "26,6,-190", "1,.12,.25", "130", 45, (1600, 1100))
g["pose_etat"]({}); rend("u2_poste", "9,19,-100", ".12,.28,-1", "46", 26, (900, 1140))
# gros plans a 30 cm (12 in : largeur 12.3)
P = dict(g_joint_toit="13.2,34,-170.5;.4,.85,.3", g_joint_flanc="26,2,-146;1,.1,.15", g_coin_pb_g="23.5,15.8,-126.5;.85,.45,.25", g_coin_pb_d="-23.5,15.8,-126.5;-.85,.45,.25",
         g_pb_bas_c="0,20.8,-97.5;.1,.65,.75", g_pb_haut_c="0,31.5,-120;.1,.95,.3", g_hub_f1="25,23,-156;1,.1,.12", g_hub_r3="-25,21,-204;-1,.1,-.15",
         g_kar_nez_g="25,-13,-126;.7,.25,.68", g_kar_nez_d="-25,-13,-126;-.7,.25,.68", g_kar_joint_g="28,-12,-165;1,.45,.1", g_kar_ar_g="22,-17,-228;.85,.3,-.45",
         g_kar_oxy="-27.5,-18,-202;-1,.15,.1", g_ventre="0,-27.6,-171;.35,-1,.25", g_ventre_av="5,-27.5,-100;.35,-1,.25", g_capot="15,30,-74;.55,.75,.35",
         g_fen_pil_ar="25,11.5,-140;1,.2,-.1", g_issue="-21,29,-178;-.75,.65,.05")
for n, v in P.items():
    c, d = v.split(";"); rend(n, c, d, "12.3")
# un peu plus larges (60 cm)
for n, v in dict(m_pb_g="20,20,-122;.8,.5,.35", m_pb_d="-20,20,-122;-.8,.5,.35", m_pb_face="0,25,-108;0,.75,.65", m_pann_d="-25.5,-3,-84;-1,.1,.25", m_kar_nez_g="25,-16,-135;.8,.15,.6",
                  m_kar_dessous_d="-22,-27,-160;-.45,-1,.25", m_cone="8,8,-350;.9,.3,-.3", m_hub_g="25,19,-185;1,.15,.1", m_kar_ar_d="-24,-18,-215;-1,.2,-.25").items():
    c, d = v.split(";"); rend(n, c, d, "26")
