F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
# joints peints autour de la poche de roue, places par rapport au bord de la poche et de la dent sur la photo XO125 redressee (ref/zoom_puits.jpg)
rem('P=_seg(y_bas, 50.8, -166.9, 33.7, -168.0))', 'P=_seg(y_bas, 50.35, -166.55, 33.4, -167.9))')
rem('P=_seg(y_bas, 37.1, -146.0, 30.2, -146.0))]', 'P=_seg(y_bas, 37.2, -145.4, 29.9, -145.8))]')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
