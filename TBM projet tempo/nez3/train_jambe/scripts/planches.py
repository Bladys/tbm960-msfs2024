# -*- coding: utf-8 -*-
"""planches.py <version> : planches comparees du lot (photo | avant | apres), une par constat, dans apres/."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; V = W + "nez3/train_jambe/"; N = sys.argv[1]; F = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18); G = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 24)
PH, AV, AP, AS = (lambda v: W + "train/vues/%s.jpg" % v), (lambda v: W + "final/travail/p_%s.png" % v), (lambda v: V + "vues/%s/r_%s.png" % (N, v)), (lambda v: V + "vues/%s/r_%s.png" % (N, v)); D = lambda n: V + "vues/%s/%s.png" % (N, n)


def case(f, b, w, etiquette, base=1172):
    """b en pixels de la vue 1172 x 938 (toutes les images d'une meme camera ont ce cadre), ou None pour l'image entiere."""
    im = Image.open(f).convert("RGB"); k = im.width / base if b else 1; im = im.crop([round(v * k) for v in b]) if b else im; im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    o = Image.new("RGB", (w, im.height + 28), (24, 24, 24)); o.paste(im, (0, 28)); ImageDraw.Draw(o).text((6, 2), etiquette, fill=(255, 255, 255), font=F); return o


def planche(nom, titre, lignes):
    R = []
    for l in lignes:
        l = [case(*c) for c in l]; o = Image.new("RGB", (sum(c.width for c in l) + 8 * (len(l) - 1), max(c.height for c in l)), (24, 24, 24)); x = 0
        for c in l: o.paste(c, (x, 0)); x += c.width + 8
        R.append(o)
    o = Image.new("RGB", (max(r.width for r in R), sum(r.height + 8 for r in R) + 40), (24, 24, 24)); ImageDraw.Draw(o).text((8, 4), titre, fill=(255, 220, 120), font=G); y = 40
    for r in R: o.paste(r, (0, y)); y += r.height + 8
    f = V + "apres/" + nom + ".png"; o.save(f); print(f, o.size)


def trio(v, vm, b, w=620, sans=False, avant=True):
    """photo, avant (rendu livre), apres (matieres d'apercu, avant patine)."""
    L = [(PH(v), b, w, "photo TBM 960 (%s)" % v)]
    if avant: L.append((AV(vm), b, w, "avant"))
    return L + [((AS if sans else AP)(vm), b, w, "apres (matieres d'apercu, avant patine%s)" % (", glace retiree" if sans else ""))]


T = W + "train/photos/"; RN = W + "relecture_nez/train/"; IM = W + "final/images/"
planche("c4_raccord_jupe_collier", "Constat 4 : raccord du corps et du collier tournant", [trio("6prd11", "6prd11", (690, 280, 930, 470)), trio("6prd11", "6prd11", (180, 280, 420, 470)),
        [(PH("ydy4d3"), (470, 190, 800, 420), 620, "photo F-HAHF, cote gauche"), (IM + "t01_gauche.png", (640, 330, 970, 560), 620, "avant (image livree, cote gauche)", 1600), (AP("ydy4d3"), (470, 190, 800, 420), 620, "apres, camera de la photo F-HAHF")],
        [(D("raccord_g"), None, 620, "apres : cote gauche"), (D("raccord_ar"), None, 620, "apres : arriere gauche, plus de bloc noir"), (D("dessous"), None, 620, "apres : par-dessous, compas et fourche masques")]])
planche("c5_puits_du_phare", "Constat 5 : les deux puits du bas du phare", [trio("28kemb", "28kembv", (640, 800, 860, 938), sans=True), trio("3l95vt", "3l95vtv", (560, 560, 740, 690), sans=True), trio("7b222a", "7b222a", (640, 150, 860, 270), sans=True)])
planche("c7_roue_gauche_et_axes", "Constat 7 : roue du cote gauche, bout d'essieu, trous d'axes", [[(PH("ydy4d3"), (250, 640, 620, 930), 620, "photo F-HAHF"), (IM + "t07_fourche.png", (450, 640, 1000, 1190), 486, "avant (image livree)", 1600), (AP("ydy4d3"), (250, 640, 620, 930), 620, "apres, camera de la photo F-HAHF")],
        [(D("essieu_g"), None, 620, "apres : bout d'essieu de 1,0 in en retrait, jeu sombre"), (D("essieu_axe"), None, 620, "apres : dans l'axe, le jour passe au travers"), (D("axes"), None, 620, "apres : trou d'axe du compas, fond noir")]])
planche("c8_galet", "Constat 8 : galet du bras arriere", [trio("6prd11", "6prd11", (760, 560, 1000, 790)), [(D("galet"), None, 620, "apres : de face"), (D("galet_d"), None, 620, "apres : de dessous")]])
planche("c12_nylon_plaque_vis", "Constat 12 : colliers de nylon, plaque sous la tete de fourche, vis et fente du phare", [trio("6prd11", "6prd11", (660, 440, 860, 560)), trio("q49cpv", "q49cpv", (225, 340, 385, 440)), trio("ia07gt", "ia07gt", (330, 0, 580, 110)), trio("3l95vt", "3l95vtv", (598, 700, 704, 762))])
