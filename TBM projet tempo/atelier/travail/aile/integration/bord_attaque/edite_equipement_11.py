import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r('''    x, av = PI_["x"], PI_["a"]; a = av - .99; o = PEAU.point(uv(x, a, "b"))[0]''', '''    # la cote a est le PIED du mât (milieu de l'embase), pas son bord avant : la fiche dit « mast base, a -166,2 » (TBM 940 et 960, estimé) et N850BN met le milieu de l'embase 3,45 in devant la fente du volet, soit a -165,9 [M] à .4 in près
    x, a = PI_["x"], PI_["a"]; o = PEAU.point(uv(x, a, "b"))[0]''')
r('''e("eq_pitot", G.PITOT["x"] - 1.9, G.PITOT["a"] - 1.0, "b"''', '''e("eq_pitot", G.PITOT["x"] - 1.9, G.PITOT["a"], "b"''')
i = s.index("def pitot():"); j = s.index("\ndef ", i + 5); assert "av" not in s[i:j].replace("avant", "").replace("gravé", "").replace("travers", ""), "av encore utilisé"
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok equipement 11")
