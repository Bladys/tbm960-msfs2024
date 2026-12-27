# -*- coding: utf-8 -*-
"""Accorde l'animation des jambes aux ressorts de flight_model.cfg, sans rien retoucher a la main.

GEAR ANIMATION POSITION : 0 a 50 % = rentre a sorti, 50 a 100 % = amortisseur detendu a « enfoncement maximal », c'est-a-dire enfoncement au repos x rapport (valeurs 8 et 9 de point.N) [D].
Nos animations s'arretent a la vraie course de la jambe (7,30 in devant, 6,50 in sur les cotes). Si le ressort du jeu va plus loin que la jambe, le pour cent du jeu doit etre multiplie
par (course du jeu / course de la jambe) ; sinon, au repos, la jambe parait trop detendue et la roue s'enfonce dans le sol.
Usage : ressorts.py <projet>  (reecrit le code dans les trois xml ; relancable)."""
import os
import re
import sys

COURSE = {0: 7.30, 1: 6.50, 2: 6.50}                                              # pouces, course dessinee de chaque jambe
FICHIERS = {0: ("TBM960_TRAIN", "TRAIN_AVANT"), 1: ("TBM960_TRAIN_GAUCHE", "AMORTISSEUR_PRINCIPAL_G"), 2: ("TBM960_TRAIN_DROIT", "AMORTISSEUR_PRINCIPAL_D")}
BRAQUAGE = 20.                                                                    # degres dessines, pedales a fond [O PIM 7.5.9] ; le jeu demande un angle simule plus grand pour tourner aussi court que l'avion
CFG = "paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/flight_model.cfg"


def points(cfg):
    """{indice: liste des valeurs de point.N} pour les trois roues"""
    t = open(cfg, encoding="utf-8").read(); r = {}
    for n, v in re.findall(r"(?m)^\s*point\.(\d+)\s*=\s*Name:\w+\s*#Properties:\s*([^;\r\n]+)", t):
        v = [float(x) for x in v.split(",")]
        if v[0] == 1: r[int(n)] = v
    assert sorted(r) == [0, 1, 2], "trois roues attendues dans " + cfg
    return r


def rapports(cfg):
    """course du jeu / course de la jambe"""
    return {n: v[8] * 12 * v[9] / COURSE[n] for n, v in points(cfg).items()}


def code(n, k):
    if n == 0: return "(A:GEAR ANIMATION POSITION:0, percent) sp0 l0 50 min l0 50 - 0 max %.4f * + 0 max 100 min" % k
    return "(A:GEAR ANIMATION POSITION:%d, percent) 50 - %.4f * 0 max 100 min" % (n, 2 * k)


def direction(cfg):
    """code de la roue avant : angle simule ramene a l'angle reel, remis droit pendant la rentree du train"""
    v = points(cfg)[0][7]; k = min(1., BRAQUAGE / v) if v else 1.
    return "(A:GEAR CENTER STEER ANGLE, degrees) %s(A:GEAR CENTER POSITION, percent) 70 - 30 / 0 max 1 min * dnor 360 / 100 *" % ("" if k == 1 else "%.4f * " % k), k


def tout(projet, cfg=None, muet=False):
    cfg = cfg or os.path.join(projet, CFG); K = rapports(cfg); fait = []
    for n, (f, anim) in FICHIERS.items():
        p = os.path.join(projet, "model", f + ".xml"); t = open(p, encoding="utf-8", newline="").read(); fin = "\r\n" if "\r\n" in t else "\n"
        m = re.search(r"([ \t]*)<ANIM_NAME>%s</ANIM_NAME>[ \t]*\r?\n(?:[ \t]*<ANIM_CODE>[^<]*</ANIM_CODE>[ \t]*\r?\n)?" % anim, t); assert m, (f, anim)
        neuf = "%s<ANIM_NAME>%s</ANIM_NAME>%s%s<ANIM_CODE>%s</ANIM_CODE>%s" % (m.group(1), anim, fin, m.group(1), code(n, K[n]), fin)
        if neuf != m.group(0):
            t = t[:m.start()] + neuf + t[m.end():]; open(p + ".neuf", "w", encoding="utf-8", newline="").write(t); os.replace(p + ".neuf", p); fait.append(f)
        if not muet: print("%-22s course du jeu %.2f in, jambe %.2f in : rapport %.4f%s" % (f, COURSE[n] * K[n], COURSE[n], K[n], "  (reecrit)" if f in fait else "  (deja fait)"))
    p = os.path.join(projet, "model", "TBM960_TRAIN.xml"); t = open(p, encoding="utf-8", newline="").read(); c, k = direction(cfg)
    m = re.search(r"(<ANIM_NAME>TRAIN_AVANT_DIRECTION</ANIM_NAME>\s*<ANIM_CODE>)([^<]*)(</ANIM_CODE>)", t); assert m, "direction de la roue avant"
    if m.group(2) != c:
        t = t[:m.start(2)] + c + t[m.end(2):]; open(p + ".neuf", "w", encoding="utf-8", newline="").write(t); os.replace(p + ".neuf", p); fait.append("direction")
    if not muet: print("%-22s angle dessine = angle simule x %.4f%s" % ("roue avant", k, "  (reecrit)" if "direction" in fait else "  (deja fait)"))
    return fait


if __name__ == "__main__":
    tout(sys.argv[1])
