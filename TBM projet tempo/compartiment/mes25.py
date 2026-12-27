import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
np.set_printoptions(precision=2, suppress=True, linewidth=160)
Z = lambda X, Y: ((300 + X / 2.7125 - 310) * 2.249, (620 + Y / 2.714 - 330) * 2.249)      # pixels de p1.jpg -> agrandissement 874
pts = dict(boulon_haut=(200, 225), boulon_bas=(165, 380), plaque_hg=(150, 165), plaque_hd=(228, 158), plaque_bg=(120, 385), creme_hg=(178, 205), creme_hd=(245, 190), creme_marche_h=(190, 335), creme_marche_d=(285, 330), creme_bd=(290, 470), bouton_noir=(120, 280), joint_int_haut=(92, 60), joint_int_coin=(98, 400))
for x in (18.0, 19.0, 20.0):
    print("plan x", x); print("   ", {n: tuple(np.round(coupe("874", Z(*p), 0, x)[0][1:], 2)) for n, p in pts.items()})
pts2 = dict(etiquette=(585, 240), trou_bas=(462, 150), trou_haut=(410, 60), ferrure_g=(385, 130), ferrure_d=(520, 90), ferrure_bas=(450, 300), tube_creme=(555, 280), collier_noir=(660, 270))
for x in (11.5, 12.7, 14.0, 15.5):
    print("plan x", x); print("   ", {n: tuple(np.round(coupe("874", Z(*p), 0, x)[0][1:], 2)) for n, p in pts2.items()})
# memes points vus sur 865g
Z5 = lambda X, Y: (X * 1.0475 * 1.649, (Y * 1.0475 - 250) * 1.649)
p5 = dict(trou=(128, 715), ferrure_hg=(100, 680), ferrure_hd=(168, 672), bas=(110, 760))
for x in (11.5, 12.7, 14.0, 15.5):
    print("865 plan x", x, {n: tuple(np.round(coupe("865g", Z5(*p), 0, x)[0][1:], 2)) for n, p in p5.items()})
