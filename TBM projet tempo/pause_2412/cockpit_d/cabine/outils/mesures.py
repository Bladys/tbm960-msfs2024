# Mesures par rayon : photos N960MR (M1, M2) et F-HAHF (653), sur des plans connus. Repere H, pouces.
import json, sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
C = json.load(open(K.W + "mr_cam.json")); CF = json.load(open(K.W + "cabine_cam.json")); S = 1.9
def plan(c, uv, n, p):
    c = np.array(c); d = K.rayon(c, uv)[0]; n = np.array(n, float); return c[:3] + d * (np.dot(np.array(p) - c[:3], n) / np.dot(d, n))
def L(k, uv): return np.array(C[k]), np.array(uv, float) / S
def surA(k, uv, a): c, u = L(k, uv); return plan(c, u, [0, 0, 1], [0, 0, a])
def surX(k, uv, x): c, u = L(k, uv); return plan(c, u, [1, 0, 0], [x, 0, 0])
def surY(k, uv, y): c, u = L(k, uv); return plan(c, u, [0, 1, 0], [0, y, 0])
P1 = np.array([0, 10.1, -169.3]); P2 = np.array([0, -.62, -175.3]); D = P2 - P1; Ndos = np.cross([1, 0, 0], D); Ndos /= np.linalg.norm(Ndos)
def dos(k, uv, dec=0.): c, u = L(k, uv); return plan(c, u, Ndos, P1 + dec * Ndos)
if __name__ == "__main__":
    print("siege intermediaire, plan du dossier de F-HAHF (incline %.0f deg)" % np.degrees(np.arctan2(6.0, 10.72)))
    for nom, pts in {"gauche": {"dossier bord ext y600": (721, 600), "dossier bord couloir y600": (917, 600), "couture haute ext": (757, 513), "couture haute coul": (878, 513), "epaule ext": (727, 480), "epaule coul": (918, 480), "haut dossier": (770, 452),
                     "appuie-tete ext": (768, 455), "appuie-tete coul": (866, 455), "appuie-tete haut": (815, 420), "appuie-tete bas": (817, 487), "couture basse": (820, 655), "bas dossier": (820, 690)},
                     "droite": {"dossier bord coul y600": (1003, 600), "dossier bord ext y600": (1196, 600), "couture haute coul": (1038, 515), "couture haute ext": (1162, 515), "appuie-tete coul": (1045, 455), "appuie-tete ext": (1146, 455), "appuie-tete haut": (1095, 420), "appuie-tete bas": (1095, 487), "couture basse": (1095, 655), "boucle bretelle": (1160, 487)}}.items():
        for n, uv in pts.items(): print("  %-7s %-26s" % (nom, n), dos("M1", uv).round(1))
    print("coussins interm. (nez du coussin, a = -192.7)")
    for n, uv in {"G ext": (648, 750), "G coul": (912, 720), "G dessus": (780, 738), "G dessous": (770, 850), "D coul": (1000, 720), "D ext": (1272, 750), "D dessus": (1140, 738), "D dessous": (1140, 850)}.items(): print("  %-10s" % n, surA("M1", uv, -192.7).round(1))
    print("sieges avant vus de derriere : haut", surA("M1", (822, 337), -146).round(1), surA("M1", (1082, 352), -146).round(1))
    print("coussin arriere (dessus y -3) :")
    for n, uv in {"D bord coul": (975, 1100), "G bord coul": (962, 1100), "nez D": (1200, 970), "nez G": (750, 978), "travers D": (1235, 1105), "travers G": (700, 1124)}.items(): print("  %-12s" % n, surY("M1", uv, -3.).round(1))
    print("poignee de porte (x 21) :", surX("M1", (248, 850), 21.5).round(1), surX("M1", (470, 660), 21.5).round(1), "bouton CLOSE", surX("M1", (150, 930), 22).round(1), surX("M1", (585, 502), 21.5).round(1))
    print("etiquette PULL&TURN", surX("M1", (450, 640), 21.5).round(1), "HOLD", surX("M1", (240, 975), 22.5).round(1))
    print("M2 sieges arriere, plan a :")
    for a in (-232, -236, -240):
        print("  a", a, {n: surA("M2", uv, a).round(1)[:2].tolist() for n, uv in {"D dossier ext": (755, 600), "D dossier coul": (927, 600), "G dossier coul": (962, 600), "G dossier ext": (1141, 600), "appui D haut": (848, 470), "appui D bas": (848, 520), "appui D g": (808, 495), "appui D d": (888, 495), "couture h": (840, 561), "couture b": (840, 683), "bas dossier": (840, 727), "acc centre g": (927, 580), "acc centre d": (962, 580), "acc centre h": (944, 515), "acc centre b": (944, 650)}.items()})
    print("  nez du coussin a -214 :", {n: surA("M2", uv, -214.).round(1)[:2].tolist() for n, uv in {"D ext": (712, 760), "D coul": (942, 760), "G coul": (946, 760), "G ext": (1182, 760), "dessus": (830, 765), "dessous": (830, 830), "chauffe D": (916, 822), "chauffe G": (975, 814)}.items()})
    print("M2 dos des interm. (sommet de l'appuie-tete a -166) :", {n: surA("M2", uv, -165.).round(1)[:2].tolist() for n, uv in {"D g": (300, 900), "D d": (662, 850), "D haut": (500, 783), "G g": (1225, 800), "G d": (1550, 800), "G haut": (1390, 757), "D bas dossier haut": (500, 978), "G": (1300, 962)}.items()})
    print("M2 couloir entre assises (nez a -192.7, y -3) :", surA("M2", (885, 920), -190).round(1), surA("M2", (1007, 910), -190).round(1))
