# -*- coding: utf-8 -*-
"""Pose une echelle graduee (abscisse et rayon, pouces) le long d'un axe sur une image de la video : on y lit le profil d'un raccord."""
from atelier import *
import pieces_alentour as PA
S = lambda P: H2S(np.atleast_2d(P))


def echelle(vue, P0, axe, t0, t1, rmax, sortie, cadre, zoom, pas=.5, clair=.8, pr=.25):
    im = Image.open(VD + "v%s.png" % vue).convert("RGB").crop(cadre); im = im.resize((int(im.width * zoom), int(im.height * zoom)), Image.LANCZOS); im = im.point(lambda v: int(255 * (v / 255) ** clair)); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 13); o = mire.oeil(vue); b = np.array(cadre[:2]); axe = norme(axe)
    px = lambda P: [tuple((q - b) * zoom) for q in pix(vue, S(P))[0]]
    for t in np.arange(t0, t1 + 1e-6, pas):
        c = np.asarray(P0) + axe * t; cs = S(c)[0]; v = cs - o; v = np.array([v[0], v[1], -v[2]]); n = norme(np.cross(axe, v)); n = n if n[1] > 0 else -n; ent = abs(t - round(t)) < 1e-6
        # rayon tangent : point de la silhouette d'un cylindre de rayon r = c + r * n (n perpendiculaire a l'axe et au regard)
        q = px([c - n * rmax, c + n * rmax]); d.line(q, fill=(0, 255, 255) if ent else (0, 150, 160), width=1)
        for r in np.arange(-rmax, rmax + 1e-6, pr):
            w = norme(axe) * (.10 if abs(r - round(r)) < 1e-6 else .05); d.line(px([c + n * r - w, c + n * r + w]), fill=(255, 0, 255) if abs(r - round(r)) < 1e-6 else (255, 160, 0), width=1)
        if ent: d.text((q[1][0] + 2, q[1][1] - 16), "%g" % round(t, 2), fill=(255, 255, 0), font=f)
    im.save(sortie); return im.size


if __name__ == "__main__":
    Q = PA._q2(); C2, Z = Q[:3, 3], Q[:3, 2]
    print(echelle("906", C2, Z, -11, 0, 1.5, REF + "e_q_906a.png", (560, 520, 1100, 900), 3.0))
    print(echelle("906", C2, Z, -3, 9.5, 1.5, REF + "e_q_906b.png", (960, 430, 1640, 880), 2.4))
    print(echelle("906", PA.C1, PA.D1, -4, 7, 1.5, REF + "e_c_906.png", (150, 290, 480, 960), 2.4))
    print(echelle("874", C2, Z, -11, 0, 1.5, REF + "e_q_874a.png", (420, 680, 900, 1000), 3.2))
