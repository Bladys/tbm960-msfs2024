# Remplace la table DJ de donnees_faits.py par la relecture sur les images nettes de la vidéo de référence (41:30 à 41:39), et range ces images.
import re, os, shutil
from PIL import Image
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos"
R = "C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/mcp-Claude_Browser-blob-"
src = {  # captures faites dans cette session (image native de la vidéo, agrandie)
 "disj_2493s.jpg": "1798052081862-2lsdb6.jpg", "disj_2495s.jpg": "1798051950604-w5gfe4.jpg", "disj_2499s.jpg": "1798051950605-ovokm2.jpg",
 "disj_2499s_a.jpg": "1798051966146-lpl1ym.jpg", "disj_2499s_b.jpg": "1798051966146-k5oqgy.jpg", "disj_2499s_c.jpg": "1798051966146-g8c1qd.jpg",
 "disj_2499s_d.jpg": "1798051966146-5i562e.jpg", "disj_2499s_e.jpg": "1798051966146-o68g1g.jpg", "disj_2499s_f.jpg": "1798051966146-de3phl.jpg",
 "disj_2490s_haut_gauche.jpg": "1798052081861-jzh20k.jpg", "disj_2164s_bas_droit.jpg": "1798051875302-4xk0o6.jpg",
 "tetes_2493s_deux_chiffres.jpg": "1798052103976-uite7h.jpg", "tetes_train_quatre_images.jpg": "1798052210618-k20yk3.jpg"}
os.makedirs(D + "/brouillon/disj_net", exist_ok=True)
for n, s in src.items():
    im = Image.open(R + s).convert("RGB"); w = min(im.width, round(im.width * 1008 / 1024) if im.width > 1010 else im.width)
    im.crop((0, 0, w, im.height)).save(D + "/brouillon/disj_net/" + n, quality=95)
    print(n, im.size)
for vieux, neuf, s in (("07a_disjoncteurs.png", "07a_disjoncteurs.jpg", "disj_2493s.jpg"), ("07b_disjoncteurs_bloc_haut.png", "07b_disjoncteurs_bloc_haut.jpg", "disj_2499s.jpg")):
    if os.path.exists(D + "/images/" + vieux): shutil.move(D + "/images/" + vieux, D + "/brouillon/disj_net/ancienne_" + vieux)
    shutil.copyfile(D + "/brouillon/disj_net/" + s, D + "/images/" + neuf)

L = []
def r(rangee, barre_defaut, *places):
    for i, x in enumerate(places, 1):
        g, v, w, a = x[:4]; barre = x[4] if len(x) > 4 and x[4] else barre_defaut; etat = x[5] if len(x) > 5 and x[5] else "monté"; note = x[6] if len(x) > 6 else ""
        L.append((rangee, i, g, barre, v, w, a, etat, note))
K = "caché par le casque"
r("Bandeau", "BUS 1", ("AP SERVOS", "caché", "7½", "7½", "", K), ("FLAPS", "caché", "20", "20", "", K), ("AIL TRIM", "caché", "3", "3", "", K), ("RUD TRIM", "3", "3", "3", "", "monté, collerette BLEUE"),
  ("LDG GEAR", "35 (probable)", "25 ou 35", "35 (probable)", "BUS 2", "monté, collerette BLANCHE fendue", "second signe 5 sûr ; premier signe 3 sur quatre images, un 2 n'est pas tout à fait exclu"),
  ("(sans gravure au manuel) MASTER", "1", "hors image", "1", "BUS 4 sur l'avion de 2025", "monté, collerette VERTE", "place nue et sans trou sur F-HAHF"))
r("1", "ESS BUS 1", ("ESS BUS 1", "caché", "illisible (deux signes)", "illisible", "", K, "deux signes, le premier est un 1 ; ESS BUS 2 vaut 10"), ("PFD 1", "caché", "5 (peu net)", "5", "", K, "même valeur que PFD 2"), ("COM 1", "caché", "7½", "7½", "", K, "même valeur que COM 2"),
  ("GPS/NAV 1", "caché", "5 (peu net)", "5", "", K, "même valeur que GPS/NAV 2"), ("ADC 1", "3", "3", "3"), ("ENGINE AIRFRAME 1", "5", "5", "5"), ("ENGINE AIRFRAME 2", "5", "5", "5"), ("FUEL GAGE 1", "3", "3", "3"), ("FUEL GAGE 2", "3", "3", "3"),
  ("FADEC CH.A", "7½", "7½", "7½", "", "monté, collerette ROUGE", "gravé EEC CH A sur F-WWRJ, sans collerette"))
r("2", "ESS BUS 2", ("ESS BUS 2", "10", "10", "10"), ("PASS MASKS", "3", "3", "3"), ("STBY INSTR", "3 (flou)", "3", "3"), ("AUDIO", "5", "5", "5"), ("TOUCH CTRL 1", "3", "3", "3"), ("XPDR 1", "3", "3", "3"), ("AHRS 1", "3", "3", "3"), ("LDG SIG", "3", "3", "3"), ("CPCS PWR1", "2", "2", "2"), ("CAB BLEED", "5", "5", "5"))
r("3", "BUS 1", ("AP CTRL", "5", "5", "5"), ("PFD 2", "5", "5", "5"), ("COM 2", "7½", "7½", "7½"), ("GPS/NAV 2", "5", "5", "5"), ("ADC 2", "3", "3", "3"), ("XPDR 2", "3", "3", "3", "", "monté (option)"), ("VDL", "10", "10", "10", "", "monté (option)", "dessiné vide au manuel"),
  ("(sans gravure)", "—", "—", "—", "ESS BUS 2", "plaque nue, SANS trou"), ("(sans gravure)", "—", "—", "—", "ESS BUS 2", "plaque nue, SANS trou", "gravé TORQUE sur F-WWRJ : propre à l'avion d'essai"), ("IGNITION", "7½", "7½", "7½", "ESS BUS 2"))
r("4", "BUS 1", ("AIRFRAME DE ICE", "5", "5", "5"), ("INERT DE ICE", "2", "2", "2"), ("R WS DE ICE", "10", "10", "10"), ("PITOT L", "10", "10", "10"), ("TOUCH CTRL 2", "3", "3", "3"), ("STORM", "bouché", "3", "bouché", "", "trou bouché : disque noir plat à fin cercle gris", "3 A si l'option est montée (F-WWRJ)"),
  ("AHRS 2", "3", "3", "3"), ("STROBE LIGHT", "7½", "7½", "7½"), ("SHAKER", "2", "2", "2", "", "", "dessiné vide au manuel"), ("HOME SAFE", "5", "5", "5", "", "", "dessiné vide au manuel"))
r("5", "BUS 2", ("ICE DETEC", "15", "illisible (deux signes)", "15", "", "", "dessiné vide au manuel"), ("PROP DE ICE", "15", "illisible (deux signes)", "15"), ("ICE LIGHT", "3", "3", "3"), ("FLAPS SIG", "3", "3", "3"), ("AIR COND", "5", "5", "5"), ("CPCS PWR2", "2", "2", "2"),
  ("A/C COMP", "5", "2", "5"), ("NAV/RECOG LIGHT", "3", "3", "3"), ("CABIN DOORS", "3", "3", "3"), ("FADEC CH.B", "7½", "3", "7½", "", "monté, collerette ROUGE", "F-WWRJ : sans collerette"))
r("6", "BUS 2", ("MFD", "5 (flou)", "5", "5"), ("CABIN", "3", "5", "3"), ("PANEL LIGHT", "3", "3", "3"), ("TAS", "7½", "7½", "7½", "", "monté (option)"), ("WXR", "5", "5", "5"), ("DATA LINK", "5", "5", "5", "", "monté (option)", "dessiné vide au manuel"),
  ("LDG CONT", "3", "5", "3"), ("SATCOM", "3", "3", "3", "", "monté (option)", "dessiné vide au manuel"), ("SATCOM HEATER", "illisible", "hors image", "illisible", "", "monté (option), vu flou à 36:04"))
r("7", "BUS 3", ("OXYGEN PRESS", "3 (flou)", "3 (flou)", "3"), ("L WS DE ICE", "10", "10 (flou)", "10"), ("PITOT R & STALL", "15", "illisible (deux signes)", "15"), ("AOA", "2", "2", "2", "", "", "dessiné vide au manuel"), ("RADIO ALTI", "3", "3", "3", "", "monté (option)"),
  ("DME", "3", "3", "3", "", "monté (option)", "dessiné vide au manuel"), ("FUEL SEL", "3", "coupé par le bord", "3"), ("AUX BP", "5", "hors image", "5"), ("ADF", "bouché", "hors image", "bouché", "", "gravure présente, trou bouché comme STORM ; vu flou à 36:04"))
r("8", "BATT BUS", ("EMER LIGHT", "3", "3", "3"), ("GND CLR", "3", "3", "3"), ("ACCESS", "5", "5", "5"), ("EPS", "7½", "7½", "7½"), ("(sans gravure)", "—", "7½", "—", "", "plaque nue, SANS trou", "un disjoncteur de 7½ y est monté sur F-WWRJ : propre à l'avion d'essai"),
  ("TAXI LIGHT", "3", "hors image", "3", "BUS 3"), ("LH LDG LIGHT", "3", "hors image", "3", "BUS 3"), ("RH LDG LIGHT", "caché", "hors image", "illisible", "BUS 3", "monté (vu aussi sur F-HAHF)", "chiffre caché par la jambe ; le gauche vaut 3"), ("PULSE SYST", "illisible", "hors image", "illisible", "BUS 3", "monté, vu flou à 36:04"))
assert len(L) == 83, len(L)
p = D + "/scripts/donnees_faits.py"; s = open(p, encoding="utf-8").read()
a, b = s.index("ILL = "), s.index("# --- Avions vus")
s = s[:a] + "# Relu sur les images nettes de la vidéo de référence (41:30, 41:33, 41:35, 41:39) ; voir maj_disjoncteurs.py.\nDJ = [\n" + "".join(" %r,\n" % (x,) for x in L) + "]\n\n" + s[b:]
s = s.replace("41:32-42:00 flanc droit, disjoncteurs, porte", "41:33 et 41:39 DISJONCTEURS (images les plus nettes) ; 41:32-42:00 flanc droit, porte")
open(p, "w", encoding="utf-8").write(s); print("table écrite", len(L))
