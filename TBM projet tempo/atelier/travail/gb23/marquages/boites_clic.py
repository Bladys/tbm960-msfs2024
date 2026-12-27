# -*- coding: utf-8 -*-
"""Boites de clic invisibles du groupe Guinault GB2/3 : proposition pour CLICS dans famille.py (l'assembleur les reporte).
Une boite par commande, dans le repere du chariot, chariot arrive et sol plat (elles sont accrochees au noeud fixe GROUPE_PARC_PLACE : elles ne suivent ni l'approche, ni le capot, ni le timon, ni la pente du sol ; comportements_gb23.py ne les montre donc que lorsque la piece est a cette place).
python boites_clic.py : verifie qu'elles entourent bien la piece, qu'elles ne se recouvrent pas dans un meme etat, et imprime le texte a coller."""
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "gb23")]
import numpy as np
import cotes_gb23 as G

# nom : (x, h, a) en millimetres ; bords choisis a la main d'apres les cotes, 8 a 15 mm de marge autour de la piece
MM = {
    "CLIC_CAPOT_G": ((205, 232), (240, 505), (100, 345)), "CLIC_CAPOT_D": ((-232, -205), (240, 505), (100, 345)), "CLIC_CAPOT_DESSUS": ((-125, 125), (590, 606), (100, 340)),
    "CLIC_CAPOT_LEVE": ((-222, 222), (650, 950), (100, 560)),
    "CLIC_TIMON_DRESSE": ((-60, 60), (610, 830), (345, 480)), "CLIC_TIMON_BAISSE": ((-60, 60), (440, 600), (900, 1110)),
    "CLIC_CLE": ((-330, -284), (448, 500), (-176, -124)),
    "CLIC_DC": ((-275, -222), (515, 567), (-206, -152)), "CLIC_AC": ((-275, -222), (515, 567), (-25, 29)),
    "CLIC_RESET": ((-200, -161), (575, 612), (-136, -100)), "CLIC_ARRET": ((-45, 27), (662, 720), (-31, 41)),
    "CLIC_CABLE": ((-185, -85), (480, 620), (-760, -633)),
}
# etats ou chaque boite est montree (comportements_gb23.CLICS) : F capot ferme, O ouvert ; H timon dresse, B baisse
ETATS = {"CLIC_CAPOT_G": "FH FB", "CLIC_CAPOT_D": "FH FB", "CLIC_CAPOT_DESSUS": "FH FB", "CLIC_CAPOT_LEVE": "OB", "CLIC_TIMON_DRESSE": "FH", "CLIC_TIMON_BAISSE": "FB OB"}
CLICS = {n: [tuple((round(p / G.IN, 3), round(q / G.IN, 3)) for p, q in b)] for n, b in MM.items()}


def coins(b): return np.array([(x, h, a) for x in b[0] for h in b[1] for a in b[2]], float)
def recouvre(p, q): return all(min(p[i][1], q[i][1]) - max(p[i][0], q[i][0]) > 1e-6 for i in range(3))
def dedans(p, b, marge=0.0): return all(b[i][0] - marge <= p[i] <= b[i][1] + marge for i in range(3))


if __name__ == "__main__":
    faux = []; aff = lambda t, v: print("  %-20s %s" % (t, v))
    # places d'apres les cotes communes
    ouvert = dict(capot=1.0, timon=1.0, approche=0.0); C1 = G.etat(ouvert)
    pieces = {"CLIC_DC": G.face(G.BOUTON_DC["u"], G.BOUTON_DC["v"]) * G.IN, "CLIC_AC": G.face(G.BOUTON_AC["u"], G.BOUTON_AC["v"]) * G.IN, "CLIC_RESET": G.face(G.BOUTON_RESET["u"], G.BOUTON_RESET["v"]) * G.IN,
              "CLIC_CLE": np.array([G.FACE_BAS[0], G.CLE["h"], G.CLE["a"]]), "CLIC_ARRET": np.array([G.ARRET["x"], G.ARRET["h"] + 20, G.ARRET["a"]]), "CLIC_CABLE": np.array([G.SORTIE["x"], G.SORTIE["h"], G.SORTIE["a"] - 5]),
              "CLIC_CAPOT_G": np.array([G.CAPOT["demi"], 400.0, 220.0]), "CLIC_CAPOT_D": np.array([-G.CAPOT["demi"], 400.0, 220.0]), "CLIC_CAPOT_DESSUS": np.array([0.0, G.CAPOT["h_haut"], 220.0])}
    haut_timon = np.array([G.pt(s * G.TIMON["haut"][2], G.TIMON["h"][1], a) for s in (-1, 1) for a in G.TIMON["haut"][:2]]) * G.IN; poignee = np.array([G.pt(s * 60, h, a) for s in (-1, 1) for h in G.POIGNEE["h"] for a in G.POIGNEE["a"]]) * G.IN
    bas = np.vstack([G.applique(C1["TIMON"], p / G.IN) * G.IN for p in np.vstack([haut_timon, poignee])]); leve = np.vstack([G.applique(C1["CAPOT"], G.pt(*G.C_CAPOT[n])) * G.IN for n in "ABCDEFGHI"]); leve = np.vstack([leve, leve * (-1, 1, 1)])
    aff("timon baisse", "haut et poignee : x %.0f a %.0f, h %.0f a %.0f, a %.0f a %.0f" % tuple(v for i in range(3) for v in (bas[:, i].min(), bas[:, i].max())))
    aff("capot leve", "x %.0f a %.0f, h %.0f a %.0f, a %.0f a %.0f" % tuple(v for i in range(3) for v in (leve[:, i].min(), leve[:, i].max())))
    aff("timon dresse", "haut : h %.0f, a %.0f a %.0f ; poignee h %s a %s" % (G.TIMON["h"][1], *G.TIMON["haut"][:2], G.POIGNEE["h"], G.POIGNEE["a"]))
    for n, p in pieces.items():
        if not dedans(p, MM[n], 3.0): faux.append("%s ne contient pas %s" % (n, np.round(p, 1)))
    if not (dedans(bas.mean(0), MM["CLIC_TIMON_BAISSE"], 5)): faux.append("timon baisse hors de sa boite %s" % np.round(bas.mean(0), 1))
    if not dedans(poignee.mean(0), MM["CLIC_TIMON_DRESSE"], 5): faux.append("poignee hors de la boite du timon dresse")
    for n in MM:
        for m in MM:
            if n < m and recouvre(MM[n], MM[m]) and set(ETATS.get(n, "FH FB OB").split()) & set(ETATS.get(m, "FH FB OB").split()): faux.append("%s et %s se recouvrent" % (n, m))
    for q, b in MM.items(): aff(q, "x %5.0f a %5.0f, h %4.0f a %4.0f, a %5.0f a %5.0f mm" % tuple(v for r in b for v in r))
    print("FAUTES :", faux or "aucune"); print("\nCLICS = {\"TBM960_GROUPE_PARC\": {"); print(",\n".join("    \"%s\": [%s]" % (n, ", ".join("((%g, %g), (%g, %g), (%g, %g))" % tuple(v for r in b for v in r) for b in B)) for n, B in CLICS.items()) + "}}")
