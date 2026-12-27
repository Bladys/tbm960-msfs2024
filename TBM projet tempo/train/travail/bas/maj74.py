P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


r("deux morceaux voisins suivent le meme arc, centre sur l'axe : elle reste continue sur toute la course.", "deux morceaux voisins suivent le meme arc, centre sur l'axe, le fixe un peu plus mince et loge dans le mobile : elle reste continue sur toute la course.")
r("+ arc_n((YH, ZH), 1.07, -14, -62, .02, 7), [.115, .125, .15, .175, .19, .19, .19, .19, .19])", "+ arc_n((YH, ZH), 1.085, -14, -18, .04, 2) + arc_n((YH, ZH), 1.085, -24, -62, .04, 6), [.115, .125, .15, .165] + [.14] * 6, [.045] * 4 + [.030] * 6)")
r("(-.07, .685, -1.01), (-.03, .635, -.895))]", "(-.055, .685, -1.01), (-.005, .635, -.895))]")
r("[pb(x_, 1.018 * math.cos(t), -1.018 * math.sin(t)) for x_, t in zip(np.linspace(0, .03, 5), np.radians(np.linspace(50.3, 22.3, 5)))]", "[pb(.03, 1.018 * math.cos(t), -1.018 * math.sin(t)) for t in np.radians(np.linspace(50.3, 19.3, 5))]")
r("return q + tresse(F, e=.036) + balaye(", "return q + tresse(F, e=.036, k=[1.0] * 5 + [1.06, 1.14] + [1.22] * 5) + balaye(")
r("((.03, 9.532, 3.088), (0, .1, 1.0))] + arc_n((YB, ZB), 1.0, 50, 86, .03, 6), [.12] * 8)", "((.03, 9.55, 3.115), (0, .1, 1.0))] + arc_n((YB, ZB), 1.018, 49, 52, .03, 2) + arc_n((YB, ZB), 1.018, 57, 83, .03, 4), [.12, .12, .125, .115] + [.10] * 4, [.045, .045, .042, .030] + [.024] * 4)")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj74 ok")
