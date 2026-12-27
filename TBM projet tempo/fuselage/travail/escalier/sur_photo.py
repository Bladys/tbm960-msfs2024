# -*- coding: utf-8 -*-
"""trace des lignes 3D (H) sur une vue calee : outil de verification sans Blender"""
import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import calage as C, cotes_fuselage as F, surface_fuselage as S
from PIL import Image, ImageDraw
def dessine(vue, lignes, sortie, z=None, e=1.0):
    im = Image.open(C.W + "/fuselage/vues_fus/%s.jpg" % vue).convert("RGB"); z = z or (0, 0, im.width, im.height); im = im.crop(tuple(int(v) for v in z)); im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS); d = ImageDraw.Draw(im)
    for P, col in lignes: U = (C.projv(vue, np.asarray(P, float)) - np.array(z[:2])) * e; d.line([tuple(p) for p in U], fill=col, width=2)
    im.save(sortie, quality=90); print(sortie, im.size)
if __name__ == "__main__":
    k, Ct = F.contour("cabine"); P = k.point(Ct); P = np.concatenate([P, P[:1]]); L = [(P, (0, 255, 0))]
    for y in (-17.0, -13.8): L.append(([(24.5, y, -197), (24.5, y, -238)], (255, 255, 0)))
    for n in ("F2", "F3"): k2, C2 = F.contour(n); Q = k2.point(C2); L.append((np.concatenate([Q, Q[:1]]), (0, 200, 255)))
    dessine("ho_cabine", L, "ref/v_ho_cabine.jpg"); dessine("dh_cabine", L, "ref/v_dh_cabine.jpg")
