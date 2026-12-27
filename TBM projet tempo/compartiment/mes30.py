import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
Z = lambda X, Y: ((300 + X / 2.7125 - 310) * 2.249, (620 + Y / 2.714 - 330) * 2.249)
P = dict(bouche=(715, 430), bouche_g=(675, 410), bouche_d=(752, 445), bouche_h=(700, 398), bouche_b=(735, 465), tresse1_h=(640, 395), tresse1_b=(790, 560), tube_vert_h=(715, 555), tube_brun=(745, 570), tube_vert2=(785, 605), tube_rouge=(860, 625), collier_noir=(640, 262), tige_g=(332, 378), tige_ecrou=(432, 375), tige_hex_d=(490, 372))
for x in (12.5, 13.5, 14.5, 16, 18.9): print("plan x", x, {n: tuple(np.round(coupe("874", Z(*p), 0, x)[0][1:], 1).tolist()) for n, p in P.items()})
print("bouche diametre", M.diametre("874", Z(675, 410), Z(752, 447), np.array([13.5, -3.8, 41])), "tige doree", M.diametre("874", Z(650, 361), Z(650, 379), np.array([18.9, -3.4, 41])))
