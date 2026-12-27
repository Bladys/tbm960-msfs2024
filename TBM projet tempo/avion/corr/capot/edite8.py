f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/articulations.py"; b = open(f, "rb").read(); a = b"((-2.565, -.26, .145), (86, 99))]"; n = b"((-2.565, -.26, .145), (86, 98))]"
assert b.count(a) == 1, b.count(a); open(f, "wb").write(b.replace(a, n)); print("fait")
