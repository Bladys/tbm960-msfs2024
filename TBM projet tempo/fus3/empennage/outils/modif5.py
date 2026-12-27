import io
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/src/pieces_fus_empennage.py"; t = io.open(f, encoding="utf-8", newline="").read()
def r(a, b):
    global t; a, b = (z.replace("\n", "\r\n") for z in (a, b))
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("a = lie(-344.4, -344.47, -348,", "a = lie(-344.2, -344.27, -348,"); r("np.where((a > -344.45) | (a < -367.97), .07, 0)", "np.where((a > -344.25) | (a < -367.97), .07, 0)")
r("a = np.r_[-302.15, np.linspace(-304, -341, 13), -343.45]; x, y = pied_derive(a)", "a = np.r_[-302.15, np.linspace(-304, -341, 13), -343.6]; x, y = pied_derive(a)")
r(".9 * np.interp(-a, [273.95, 275.35, 330.2, 330.9], [.10, 1, 1, .55])", ".9 * np.interp(-a, [273.95, 275.35, 326, 330.9], [.10, 1, 1, .15])")
io.open(f, "w", encoding="utf-8", newline="").write(t); print("fait")
