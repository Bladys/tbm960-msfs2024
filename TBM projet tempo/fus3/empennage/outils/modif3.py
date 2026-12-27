import io
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/src/pieces_fus_empennage.py"; t = io.open(f, encoding="utf-8", newline="").read()
def r(a, b):
    global t; a, b = (z.replace("\n", "\r\n") for z in (a, b))
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("(1, 52.18, -357.35), (1, 52.93, -357.85)", "(1, 52.16, -357.35, 99, .6764), (1, 52.91, -357.85, 99, .6764)"); r("(1, 92.82, -385.2)]", "(1, 92.80, -385.2, 99, .6764)]")
r("un troisième nombre : rang en biais devant ce a, bord d'une encoche de charnière (à mi-hauteur, et sous la corne) [M N14NX]", "un troisième nombre : rang en biais devant ce a, bord d'une encoche de charnière (à mi-hauteur, et sous la corne), d'équerre avec l'axe : .90 in de large [M N14NX]")
r("def rang_dir(w, Y, a1=None, m=99.0): return", "def rang_dir(w, Y, a1=None, m=99.0, p=.6): return"); r("Y + .6 * np.clip(np.asarray(a, float) - a1, 0, m)", "Y + p * np.clip(np.asarray(a, float) - a1, 0, m)")
r("np.interp(y, [55, 92.9], [.14, .19])", "np.interp(y, [55, 92.9], [.08, .19])"); r("(-.27, .29), (-.27, -.29), (.75 * u - .5, -b)], [0, 0, .5 * b, .27, .27, .5 * b]", "(-.24, .26), (-.24, -.26), (.75 * u - .5, -b)], [0, 0, .5 * b, .24, .24, .5 * b]"); r("tige(-h - .08, h + .08, .22, 12", "tige(-h - .08, h + .08, .21, 12")
io.open(f, "w", encoding="utf-8", newline="").write(t); print("fait")
