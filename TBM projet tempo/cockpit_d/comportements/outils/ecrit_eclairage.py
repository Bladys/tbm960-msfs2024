# -*- coding: utf-8 -*-
"""Lampes du poste : écrit, d'après l'export du jour,
    lampes.json        nœuds sans maille à ajouter au modèle (le +Z du nœud est l'axe du faisceau, comme les feux extérieurs déjà vus dans le jeu)
    eclairage.cfg      les lignes [LIGHTS] à mettre dans config/systems.cfg de la pièce du poste
    effects/*.fx       un effet par sorte de lampe
    eclairage.md       l'explication, avec les mêmes lignes
puis contrôle : circuit et rang, rhéostat commandé, premier objet touché par chaque faisceau, éclairement au point visé.

    python outils/ecrit_eclairage.py"""
import json, math, os, re, sys
from collections import OrderedDict as O
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"; COCKPIT = os.path.dirname(ICI[:-1]).replace("\\", "/") + "/"
lit = lambda f: json.load(open(f, encoding="utf-8"))
def ecrit(f, t): os.makedirs(os.path.dirname(f), exist_ok=True); open(f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(f + ".neuf", f)


TYPES = {"LIGHT_STROBE": 2, "LIGHT_NAV": 3, "LIGHT_PANEL": 4, "LIGHT_LANDING": 5, "LIGHT_TAXI": 6, "LIGHT_RECOGNITION": 7, "LIGHT_WING": 8, "LIGHT_LOGO": 9, "LIGHT_CABIN": 10, "LIGHT_PEDESTAL": 11, "LIGHT_GLARESHIELD": 12}
BLANC, CHAUD, NEUTRE, ECRAN = (255, 236, 210), (255, 226, 190), (245, 247, 255), (150, 190, 255)
# effet : (texte, sorte, portée m, force cd, douceur, angle plein, angle bord, couleur)
EFFETS = O([
    ("TBM960_POSTE_LISEUSE", ("Liseuse avant du plafond ; force estimée, celle des lampes de cabine déjà vues dans le jeu", "spot", 3, 60, .6, 18, 50, BLANC)),
    ("TBM960_POSTE_SECOURS", ("Projecteur de secours du plafond, dirigé vers la planche ; force estimée : 40 lux sur la planche", "spot", 3, 55, .5, 16, 40, BLANC)),
    ("TBM960_POSTE_ACCES", ("Lampe d'accès du poste ; force estimée", "spot", 3, 30, .7, 35, 75, NEUTRE)),
    ("TBM960_POSTE_DISJONCTEURS", ("Réglette du panneau de disjoncteurs ; force estimée", "spot", 1, 3, .7, 45, 85, NEUTRE)),
    ("TBM960_POSTE_CASQUETTE", ("Tube sous la casquette, vers la planche ; force estimée, faible : les inscriptions brillent d'elles-mêmes", "spot", 1.2, 1.2, .8, 50, 95, CHAUD)),
    ("TBM960_POSTE_PUPITRE", ("Lampe du pupitre, sous la casquette ; force estimée", "spot", 1.5, 3, .7, 22, 48, CHAUD)),
    ("TBM960_POSTE_ECRAN", ("Lueur d'un grand écran dans le poste, la nuit : surface 0,043 m², image éclairée à 12 % ; force calculée pour la pleine valeur du rhéostat", "spot", 1.8, 1, .9, 70, 150, ECRAN)),
    ("TBM960_POSTE_RENVOI", ("Lumière renvoyée par les parois, à mi-chemin d'une liseuse ou d'un projecteur ; très faible (conseil de la documentation)", "omni", 1.6, 1.5, .9, 0, 0, BLANC)),
])


def lampes(P):
    """P(nœud) -> pivot en mètres. Repère du modèle : x vers la gauche, y vers le haut, z vers l'avant."""
    L = []
    def lampe(nom, circuit, pot, effet, place, vise, parent="COCKPIT_VIB_Y", attendu=None, dit="", hors=0.0):
        L.append(O(nom=nom, circuit=circuit, potentiometre=pot, effet=effet, place=[float(x) for x in place], vise=[float(x) for x in vise], parent=parent, attendu=attendu, dit=dit, avance=hors))
    planche = lambda k: P({"G": "GAU_009_VERRE", "C": "CEN_029_VERRE", "D": "DRO_001_VERRE"}[k]); pup = P("CON_001")
    for c, s, q in (("G", 1, "pilote"), ("D", -1, "place droite")):
        a = P("SUP_028_LUM" if c == "G" else "SUP_029_LUM"); lampe("LUM_POSTE_LISEUSE_" + c, "Circuit_PLAFONNIER_" + c, 5 if c == "G" else 6, "TBM960_POSTE_LISEUSE", (a[0], a[1] - .012, a[2]), (s * .20, .30, -3.10), dit="Plafonnier %s : par-dessus l'appuie-tête, le volant et les genoux" % q)
        lampe("LUM_POSTE_RENVOI_" + c, "Circuit_PLAFONNIER_" + c, 5 if c == "G" else 6, "TBM960_POSTE_RENVOI", (s * .24, .42, -3.88), (s * .24, .0, -3.88), dit="Lumière renvoyée du plafonnier %s" % q)
        a = P("SUP_024" if c == "G" else "SUP_025"); e = planche(c); lampe("LUM_POSTE_SECOURS_" + c, "Circuit_EMER_LIGHT", 7, "TBM960_POSTE_SECOURS", a, (e[0] * .85, e[1] - .02, e[2]), parent="SUP_024" if c == "G" else "SUP_025", dit="Projecteur de secours %s : la planche ; le faisceau suit la tête orientable" % q, hors=.022)
    lampe("LUM_POSTE_RENVOI_SECOURS", "Circuit_EMER_LIGHT", 7, "TBM960_POSTE_RENVOI", (0, .50, -3.40), (0, 0, -3.40), dit="Lumière renvoyée des projecteurs de secours")
    lampe("LUM_POSTE_ACCES", "Circuit_ACCESS", 0, "TBM960_POSTE_ACCES", (0, .80, -4.05), (0, -.38, -4.02), dit="Lampe d'accès : le plancher entre les sièges et l'entrée du poste")
    a = P("DRO_010_LUM"); d = [np.mean([P(n)[k] for n in P.tous if n.startswith("DIS_") and P.taille(n) < 40]) for k in range(3)]; lampe("LUM_POSTE_DISJONCTEURS", "Circuit_CB_LIGHT", 8, "TBM960_POSTE_DISJONCTEURS", (a[0] + .02, a[1] - .01, a[2] - .03), d, dit="Réglette CB LIGHT : le panneau de disjoncteurs")
    for c in "GCD": e = planche(c); lampe("LUM_POSTE_CASQUETTE_" + c, "Circuit_PANEL_LIGHT", 3, "TBM960_POSTE_CASQUETTE", (e[0], .512, -2.985), (e[0], e[1] - .06, e[2]), dit="Tube sous la casquette, %s" % {"G": "à gauche", "C": "au centre", "D": "à droite"}[c])
    lampe("LUM_POSTE_PUPITRE", "Circuit_PEDESTAL", 3, "TBM960_POSTE_PUPITRE", (0, .515, -3.0), (0, pup[1], pup[2] - .02), dit="Pupitre et manettes")
    for c in "GCD": e = planche(c); lampe("LUM_POSTE_ECRAN_" + c, None, {"G": 9, "C": 10, "D": 11}[c], "TBM960_POSTE_ECRAN", (e[0], e[1], e[2] - .02), (e[0] * .9, e[1] + .15, e[2] - .6), dit="Lueur de l'écran %s" % {"G": "gauche", "C": "central", "D": "droit"}[c])
    return L


class Pivots:
    def __init__(s): s.n = lit(COCKPIT + "socle/jeu/noeuds.json"); s.tous = list(s.n)
    def __call__(s, k): return s.n[k]["pivot_m"]
    def taille(s, k): return s.n[k]["taille_mm"]


def quaternion(v):
    """rotation qui mène +Z sur v, le haut du nœud restant vers le haut"""
    z = np.array(v, float); z /= np.linalg.norm(z); h = np.array([0, 1.0, 0]) if abs(z[1]) < .999 else np.array([0, 0, 1.0]); x = np.cross(h, z); x /= np.linalg.norm(x); y = np.cross(z, x); R = np.stack([x, y, z], 1); w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-3: q = [(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w]
    else:
        k = int(np.argmax(np.diag(R))); i, j = (k + 1) % 3, (k + 2) % 3; t = math.sqrt(1 + R[k, k] - R[i, i] - R[j, j]) * 2; q = [0, 0, 0, (R[j, i] - R[i, j]) / t]; q[k] = t / 4; q[i] = (R[i, k] + R[k, i]) / t; q[j] = (R[j, k] + R[k, j]) / t
    return [float(x) for x in q]


def rang(circuit):
    """type et rang de la lampe, d'après la liste des circuits que g3000 écrit"""
    t = open(COCKPIT + "g3000/config/systems_extrait.cfg", encoding="utf-8").read(); L = re.findall(r"^circuit\.\d+ = Name:(\S+) #Type:CIRCUIT_(\S+)", t, re.M); g = dict(L)[circuit]
    return TYPES[g], [n for n, x in L if x == g].index(circuit) + 1


FX = """; %s
[Particle.0]
X Scale=1.00,1.00
Y Scale=1.00,1.00
Fade In=0.20,0.20
Fade Out=0.20,0.20

[ParticleAttributes.0]
Blend Mode=2
Color Start=%d,%d,%d
Color End=%d,%d,%d

[LightAttributes.0]
Type=%s
Size=0.03
Range=%s
Intensity=%s
Softness=%s
%sVolumetric=0
ChannelInterior=1
ChannelExterior=0
"""


def principal(muet=False):
    P = Pivots(); L = lampes(P); fautes = []; N, D = [], ["; Lampes du poste, écrites par cockpit_d/comportements/outils/ecrit_eclairage.py : ne pas corriger à la main.", "; À mettre dans config/systems.cfg de la pièce du poste. Les nœuds LUM_POSTE_… viennent de lampes.json ; le +Z du nœud est l'axe du faisceau.", "; EmMesh reste vide : pour une lampe d'intérieur commandée par les comportements, un maillage cité ici éteint l'émissif du verre (documentation « Implementing lights »).", "[LIGHTS]"]
    for k, l in enumerate(L):
        v = np.array(l["vise"]) - np.array(l["place"]); u = v / np.linalg.norm(v); l["place"] = [float(x) for x in np.array(l["place"]) + u * l["avance"]]; t, r = rang(l["circuit"]) if l["circuit"] else (13, 0); l["type"], l["rang"] = t, r
        if l["parent"] not in P.n: fautes.append("%s : parent %s absent de l'export" % (l["nom"], l["parent"]))
        N.append(O(nom=l["nom"], parent=l["parent"], position_m=[round(x, 5) for x in l["place"]], quaternion=[round(x, 6) for x in quaternion(v)], vise_m=[round(x, 4) for x in l["vise"]], role=l["dit"]))
        D += ["; " + l["dit"] + (" (%s, rhéostat %s)" % (l["circuit"] or "sans circuit : lampe d'ambiance", l["potentiometre"] or "aucun")), "lightdef.%d = Name:%s #Type:%d #Index:%d #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:%s #Node:%s #PotentiometerIndex:%d #EmMesh:\"\" #EmMeshMaterialName:LIGHTS" % (k, l["nom"].replace("LUM_", ""), t, r, l["effet"], l["nom"], l["potentiometre"])]
    ecrit(ICI + "lampes.json", json.dumps(O(repere="modèle glTF, mètres : x vers la gauche, y vers le haut, z vers l'avant ; positions et quaternions (x, y, z, w) absolus, au repos", noeuds=N), ensure_ascii=False, indent=1) + "\n"); ecrit(ICI + "eclairage.cfg", "\n".join(D) + "\n")
    for n, (txt, s, po, f, do, a, b, c) in EFFETS.items():
        ecrit(ICI + "effects/%s.fx" % n, FX % ((txt,) + c + c + (s, ("%g" % po), "%g" % f, "%g" % do, "" if s == "omni" else "SpotInner=%d\nSpotOuter=%d\n" % (a, b))))
    COMMANDE = {"Circuit_PLAFONNIER_G": "toucher `SUP_028` ; CABIN coupe tout", "Circuit_PLAFONNIER_D": "toucher `SUP_029` ; CABIN coupe tout", "Circuit_EMER_LIGHT": "molette `SUP_027`", "Circuit_ACCESS": "ACCESS `SUP_008`", "Circuit_CB_LIGHT": "CB LIGHT `GAU_012`", "Circuit_PANEL_LIGHT": "PANEL `SUP_006`", "Circuit_PEDESTAL": "PANEL `SUP_006`", None: "aucune : suit l'écran"}
    elec = lit(ICI + "electricite.json"); circ = {c: dict(d, code=k) for k, d in elec["disjoncteurs"].items() for c in d["circuits"]}
    lig = lambda l: "| `%s` | %s | %s | %s | %s | %s | %s |" % (l["nom"], l["dit"], COMMANDE[l["circuit"]], "`%s`" % l["circuit"] if l["circuit"] else "aucun", ("%s, `%s`" % (circ[l["circuit"]].get("barre", ""), circ[l["circuit"]].get("code", ""))) if l["circuit"] in circ else "", l["potentiometre"] or "aucun", "%g cd, %s" % (EFFETS[l["effet"]][3], "ronde" if EFFETS[l["effet"]][1] == "omni" else "%d à %d°" % EFFETS[l["effet"]][5:7]))
    ecrit(ICI + "eclairage.md", open(ICI + "outils/eclairage_modele.md", encoding="utf-8").read().replace("{LAMPES}", "\n".join(lig(l) for l in L)).replace("{LIGNES}", "\n".join(D)).replace("{NOMBRE}", str(len(L))).replace("{EFFETS}", str(len(EFFETS))))
    # contrôles
    A = [a["code"] for a in lit(ICI + "commandes.json")["automatismes"] if a["id"] == "AUTO_ECLAIRAGE"][0]; pots = set(re.findall(r"LIGHT POTENTIOMETER:(\d+)", A)) | set(re.findall(r"(\d+) \(>K:2:LIGHT_POTENTIOMETER_SET\)", A))
    for l in L:
        if l["potentiometre"] and str(l["potentiometre"]) not in pots: fautes.append("%s : le rhéostat %d n'est commandé par personne" % (l["nom"], l["potentiometre"]))
        if l["effet"] not in EFFETS: fautes.append("%s : effet %s absent" % (l["nom"], l["effet"]))
    tri = ICI + "essai/triangles.npz"
    if os.path.exists(tri):
        Z = np.load(tri); T, nom = Z["T"], Z["N"]
        for l in L:
            o = np.array(l["place"]); v = np.array(l["vise"]) - o; dist = np.linalg.norm(v); h = touche(T, nom, o + v / dist * .004, v / dist); l["touche"] = h; s, po, f = EFFETS[l["effet"]][1:4]; lux = f / dist ** 2
            if not muet: print("%-26s type %2d rang %d rhéostat %d | vise à %.2f m, %5.1f lux | premier objet : %s à %s m" % (l["nom"], l["type"], l["rang"], l["potentiometre"], dist, lux, h[1] if h else "rien", "%.2f" % h[0] if h else "-"))
            if s == "spot" and h and h[0] < min(.75 * dist, dist - .12) and "ECRAN" not in l["nom"]: fautes.append("%s : le faisceau est coupé à %.2f m par %s (vise à %.2f m)" % (l["nom"], h[0], h[1], dist))
            if dist > po: fautes.append("%s : vise à %.2f m, portée %.1f m" % (l["nom"], dist, po))
    if not muet: print("%d lampes, %d effets, fautes : %d%s" % (len(L), len(EFFETS), len(fautes), "".join("\n  " + f for f in fautes)))
    return L, fautes


def touche(T, nom, o, d, tmax=3.0):
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = abs(det) > 1e-14; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - a; u = f * (s * h).sum(1); q = np.cross(s, e1); w = f * (q @ d); t = f * (e2 * q).sum(1); k = ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (t > 1e-4) & (t < tmax)
    k &= ~np.char.startswith(nom, "COCKPIT_OCCULTEUR") & ~np.array(["COLLISION" in n for n in nom])
    if not k.any(): return None
    j = np.where(k)[0][np.argmin(t[k])]; return round(float(t[j]), 3), str(nom[j])


if __name__ == "__main__": sys.exit(1 if principal()[1] else 0)
