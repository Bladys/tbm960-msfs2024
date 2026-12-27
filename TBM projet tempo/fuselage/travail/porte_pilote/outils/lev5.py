from lev3 import *
f = lambda P: "(%.2f %.2f %.2f)" % tuple(P)
cst = lambda v: (lambda a: np.full(np.shape(a), v))
B = np.array([[23.6, 6.1, -124.4], [23.9, 6.1, -124.4]]); print("bouton n330", p330(B), "photo (168,768) ; 980", p980(B), "hls", phc(B), "photo 861,686")
print("bague n330 r", [np.round(p330(np.array([[23.6, 6.1 + r, -124.4], [23.6, 6.1, -124.4 + r]])) - p330(B[:1]), 1).tolist() for r in (.575, .9)])
for x0 in (23.4, 23.7, 24.0): print("n330 mur x", x0, "HOLD", *[f(surx(r330, p, cst(x0))) for p in [(100, 772), (115, 722), (170, 692), (225, 712), (245, 770), (128, 772), (170, 716), (215, 768)]], "\n   PULL", *[f(surx(r330, p, cst(x0))) for p in [(120, 705), (98, 722), (60, 655), (40, 682), (0, 655), (0, 688)]], "\n  bague", *[f(surx(r330, p, cst(x0))) for p in [(177, 772), (137, 775), (217, 772), (177, 737), (177, 822), (168, 768)]])
# levier : hls (leve = non, horizontal) et t980 (leve)
for x0 in (21.9, 22.2, 22.5, 22.8, 23.1, 23.4): print("levier x", x0, "hls", *[f(surx(rhc, p, cst(x0))) for p in [(470, 905), (800, 688), (832, 700), (420, 940), (500, 978), (732, 792)]], " 980", *[f(surx(r980, p, cst(x0))) for p in [(365, 598), (393, 757), (380, 585), (400, 757), (370, 583), (402, 765), (408, 740), (388, 600)]])
