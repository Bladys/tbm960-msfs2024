import io
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/src/pieces_fus_empennage.py"; t = io.open(f, encoding="utf-8", newline="").read()
def r(a, b):
    global t; a, b = (z.replace("\n", "\r\n") for z in (a, b))
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("a = lie(-344.2, -344.27, -348,", "a = lie(-344.25, -344.32, -348,"); r("np.where((a > -344.25) | (a < -367.97), .07, 0)", "np.where((a > -344.3) | (a < -367.97), .07, 0)")
r("y = Y_TAB(a); e = np.where(", "y = Y_TAB(a) - np.where(a > -344.4, .14, 0); e = np.where(")
r("# bout à a = -368 et largeurs [M cinq photos]", "# bout à a = -368 et largeurs [M cinq photos] ; devant, contre le pied de la dérive, le dessus s'abaisse un peu : passage du bas de la gouverne braquée à fond [M N14NX]")
io.open(f, "w", encoding="utf-8", newline="").write(t); print("fait")
