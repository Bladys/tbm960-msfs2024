import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
    from mes17 import coupe
import numpy as np
np.set_printoptions(precision=2, suppress=True, linewidth=200)
P = dict(vert_haut_g=(1210, 842), vert_haut_d=(1350, 845), vert_bas=(1330, 935), anneau_hg=(1352, 845), anneau_hd=(1408, 842), anneau_bg=(1348, 935), anneau_bd=(1405, 925), noir_h=(1430, 800), noir_d=(1455, 790), beige_hg=(1292, 750), beige_hd=(1380, 800), beige_bg=(1290, 850), beige_bd=(1378, 845), courroie_h=(1215, 830), courroie_b=(1330, 930))
for x in (3.0, 5.0, 7.0, 8.5):
    print("plan x", x, {n: tuple(np.round(coupe("877", p, 0, x)[0][1:], 1).tolist()) for n, p in P.items()})
D = lambda a, b, X: M.diametre("877", a, b, np.array(X, float))
print("poulie doree : ventilateur", "%.2f" % D((1125, 750), (1205, 925), (13.35, 3.5, 59)), "fut dore %.2f" % D((1190, 745), (1235, 810), (13.35, 4.5, 61.5)))
Q = dict(vent_bord_haut=(1048, 755), vent_bord_bas=(1140, 933), ailette1=(1042, 853), ailette1b=(1070, 855), ailette2=(1095, 915), carter_av=(995, 765), carter_ar_bas=(1090, 935), jante1=(1118, 745), gorge1=(1140, 750), jante2=(1155, 747), courroie_av=(1162, 747), courroie_ar=(1185, 745), jante3=(1190, 745), bout=(1280, 745))
for y in (2.4, 3.4): print("plan y", y, {n: tuple(np.round(coupe("877", p, 1, y)[0], 1).tolist()) for n, p in Q.items()})
for x in (13.35, 14.5, 15.5): print("plan x", x, {n: tuple(np.round(coupe("877", p, 0, x)[0][1:], 1).tolist()) for n, p in Q.items()})
