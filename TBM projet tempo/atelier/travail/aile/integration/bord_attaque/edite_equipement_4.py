import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
# bout de queue : coins arrondis, pour un maillage propre
r('return np.maximum((n - 1) / np.maximum(g, .05), A_QUEUE - a)', 'return _i((n - 1) / np.maximum(g, .05), A_QUEUE - a, .22)')
# cordon : hauteur bornee la ou le corps rase la peau, pour garder la meme largeur
r('H = .17 * k; C1 = contour_mastic(H); i = stations(', 'H = .17 * k; e = np.linalg.norm(contour_mastic(H) - C, axis=1); H = H * np.minimum(1, .10 / np.maximum(e, 1e-6)); C1 = contour_mastic(H); i = stations(')
r('.042 * k[:, 0]), PEAU.point(.45 * C + .55 * C1 + .042 * k * N, .58 * H)', 'np.minimum(.042 * k[:, 0], .45 * H)), PEAU.point(.45 * C + .55 * C1 + .042 * k * N, .58 * H)')
r('p, n = sur_corps(y, av, s)', 'p, n = sur_corps(y, av, s)')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok")
