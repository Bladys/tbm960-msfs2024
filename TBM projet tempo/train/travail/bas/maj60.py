p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("COINS = ((OEIL_B[0] - .028, OEIL_B[0] - .006, -.30), (OEIL_B[1] + .010, OEIL_B[1] + .002, .50))      # coins ouverts : x de la pointe, x du bord cote oeil, pente du bord cote fourche [P]",
  "COINS = ((OEIL_B[0] - .030, OEIL_B[0] - .006, -.245, -.495), (OEIL_B[1] + .012, OEIL_B[1] + .002, .40, -.480))      # coins ouverts : x de la pointe, x du bord cote oeil, pente du bord cote fourche, s - LB du fond [P]")
r("[([(x, LB - .525), (e, LB - .525), (e, LB + .7), (x + 1.225 * k, LB + .7)], .12, .95) for x, e, k in COINS]", "[([(x, LB + f), (e, LB + f), (e, LB + .7), (x + (.7 - f) * k, LB + .7)], .12, .95) for x, e, k, f in COINS]")
i = s.index("    Sections successives (s - LB ; x et w au bord cote fourche"); j = s.index("        m, n = 7, len(A); F = [(k * m + i")
s = s[:i] + '''    Sections successives (s - LB, x et w au bord cote fourche ; s - LB, x et w au bord cote oeil ; bombe), de la pointe vers le cordon ; le dessous est noye dans le metal."""
    T = []
    for A in ([(-.505, -.670, .385, -.485, -.646, .385, .002), (-.470, -.685, .398, -.375, -.622, .506, .016), (-.420, -.698, .398, -.320, -.613, .518, .020), (-.350, -.711, .395, -.270, -.607, .512, .020), (-.250, -.705, .420, -.210, -.612, .480, .010)],
              [(-.485, -.106, .390, -.485, -.120, .390, .001), (-.430, -.093, .418, -.425, -.128, .430, .006), (-.385, -.078, .420, -.380, -.139, .442, .012), (-.325, -.050, .405, -.315, -.160, .452, .018), (-.260, -.070, .390, -.245, -.152, .470, .008)]):
        V = []
        for sf, xf, wf, so, xo, wo, b in A:
            V += [(xf, LB + sf, math.sqrt(max(.25 - sf * sf, .0225)))] + [(xf + (xo - xf) * t, LB + sf + (so - sf) * t, wf + (wo - wf) * t + 4 * b * t * (1 - t)) for t in (0, .25, .5, .75, 1)] + [(xo, LB + so, math.sqrt(max(.25 - so * so, .0225)))]
''' + s[j:]
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
