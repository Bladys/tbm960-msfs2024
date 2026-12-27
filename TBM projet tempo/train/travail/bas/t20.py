import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas"); from rayon import *
f = lambda px, py: (.2 + .6 * px / 660, .55 * (py - 493) / 484)
print("etat photo", C[V["a08_f"]["photo"]]["compression"], C[V["a08_f"]["photo"]]["braquage"])
for nom, px, py in (("bas de la tresse au col", 322, 638), ("milieu", 350, 600), ("haut sous le genou", 388, 562)):
    x, y = f(px, py)
    for w in (-.2, -.4, -.6): print(nom, "compas bas w", w, np.round(coupe("a08_f", x, y, "COMPAS_BAS", MB, 2, w), 3))
    for w in (.35, .5, .7): print(nom, "compas haut w", w, np.round(coupe("a08_f", x, y, "COMPAS_HAUT", MH, 2, w), 3))
print("verif genou", image("a08_f", "COMPAS_HAUT", MH, (0, np.linalg.norm(np.array(K.COMPAS_GENOU_T) - np.array(K.COMPAS_HAUT_T)), 0)))
