P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# parois de trous et de lamages : normale exacte, inclinee comme la paroi
r("            e = c - V[i]; e -= (e @ u) * u; e /= max(np.linalg.norm(e), 1e-9)\n", "            e = c - V[i]; e -= (e @ u) * u; e /= max(np.linalg.norm(e), 1e-9)\n")
r("                if abs(G[l // 3] @ u) < .5: R[l] = e; continue\n", "                h = float(G[l // 3] @ u)\n                if abs(h) < .9: R[l] = e * math.sqrt(1 - h * h) + u * h; continue\n")
r("R_TROU = .105\n", "R_TROU = .105; R_LAMAGE = .254                      # trou, et lamage peu profond qui l'entoure devant le compas inferieur : anneau clair en bas, sombre en haut sur la photo de face [P], profondeur estimee [E]\n")
r("fin=\"train_blanc\"), prisme(c, np.eye(4), -.45, .45, 0))]\n    return T + [(extrusion(o,", """fin="train_blanc"), prisme(c, np.eye(4), -.45, .45, 0))]
    if not haut:
        z = np.linspace(.30, .02, 561); f = champ_bas()[0](np.c_[np.full(561, TROU[0] + R_TROU + .03), np.full(561, TROU[1]), z]); z = float(z[(f < 0).argmax()]); T.append(foret([(z - .016, 0), (z - .016, R_LAMAGE - .022), (z + .032, R_LAMAGE + .044), (z + .032, 0)], repere((*TROU, 0), UZ, UX), 22))
    return T + [(extrusion(o,""")
r("trous=[((w * TROU[0], TROU[1], 0), (0, 0, 1), R_TROU)] + ([((1.5, .43, .82), (1, 0, 0), .115)] if haut else [])", "trous=[((w * TROU[0], TROU[1], 0), (0, 0, 1), R_TROU), ((1.5, .43, .82), (1, 0, 0), .115) if haut else ((*TROU, 0), (0, 0, 1), R_LAMAGE - .008)]")
# boucles de tresse plus rondes, torons un peu plus minces a l'entree du ruban
r("def tresse(points, l=.12, e=.045, tol=.010, n=6, k=None):", "def tresse(points, l=.12, e=.045, tol=.0065, n=6, k=None):")
r("[.12, .12, .125, .13, .11], [.045, .045, .044, .040, .024], .06)", "[.12, .12, .122, .124, .10], [.045, .045, .042, .036, .022], .06)")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj77 ok")
