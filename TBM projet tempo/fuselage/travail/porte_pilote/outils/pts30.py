import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
montre("coin bas av de la poche", _980=(530, 876), _330=(81, 1067)); montre("coin bas av de la poche (bord ext)", _980=(533, 880), _330=(82, 1068)); montre("poche bord av milieu", _980=(526, 860), _330=(82, 1040))
for x in (20.5, 20.8, 21.1): print("arche, x", x, " ".join("(%.2f, %.2f)" % tuple(plan(p, x, "980")[[2, 1]]) for p in ((470, 832), (486, 822), (500, 818), (514, 826), (522, 838), (542, 847))))
for x in (20.5, 20.8): print("poche, x", x, " ".join("(%.2f, %.2f)" % tuple(plan(p, x, "980")[[2, 1]]) for p in ((533, 880), (515, 892), (492, 915), (480, 935), (475, 975), (455, 1003), (430, 1010), (400, 1000), (385, 985), (365, 965), (350, 940), (330, 905))))
x = np.arange(17.0, 26.0, .01)
print("modele : joue x a y 3 :", [(a, round(float(x[np.where(f_acc(np.stack([x, np.full(len(x), 2.6), np.full(len(x), a)], 1)) < 0)[0][0]]), 2)) for a in (-138., -135., -131., -128., -126., -124., -122., -120.)])
print("modele : face principale x :", [(a, y, round(float(x[np.where(f_bas(np.stack([x, np.full(len(x), y), np.full(len(x), a)], 1)) < 0)[0][0]]), 2)) for a, y in ((-137., -3.5), (-134., -4.), (-130., -4.), (-127., -3.), (-127., -8.), (-140., 2.))])
