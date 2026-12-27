"""refonte12 : support du relais en toles usinees nettes (plus de fonte), bande d'usure de la came arretee au bout du bras."""
import re
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
i = t.index("def support_relais():"); j = t.index("def _vis_support():")
t = t[:i] + '''def support_relais():
    """Ferrure du pivot du relais, vissee sur la cloison : semelle en equerre, deux oreilles a bout rond, voile exterieur, gousset [E]."""
    x, y, z = (float(v) for v in K.RELAIS_P); a0, a1 = A_CLOISON + .012, A_CLOISON + .17; zi = a1 - .03; f = "soute_blanc"; MZ = repere(O, (-1.0, 0, 0), UZ)
    p = plaque(adouci([(x - 1.85, y - .80), (x - .92, y - .80), (x - .92, y + .30), (x + .90, y + .30), (x + .90, y + 1.62), (x - 1.85, y + 1.62)], [.2, .12, .15, .2, .2, .2], 30), a0, a1, .025, fin=f, trous=[cercle(u, v, .105, 8) for u, v in _vis_support()]).T(repere(O, UZ, UX))
    for b, y0, y1 in ((.76, y + .262, y + .442), (-.95, y - .442, y - .262)):                     # l'oreille du bas ne touche la semelle que sous le voile : le bout du relais passe la, a fond de braquage
        p = p + plaque(enveloppe([(zi, x - 1.10, .02), (zi, x + b, .02), (z, x, .52), (z, x - 1.02, .10)], 14), y0, y1, .03, fin=f, trous=[cercle(z, x, .20, 12)]).T(PXZ)
    p = p + boite((x - 1.11, x - .94), (y - .43, y + .43), (zi, z + .05), fin=f) + plaque([(zi, y + .42), (z - .50, y + .42), (zi, y + 1.32)], -x - .08, -x + .08, .025, fin=f).T(MZ)
    p = p + extrusion([(zi, y + .43), (a1 + .10, y + .43), (zi, y + .555)], -x - .70, -x + 1.06, fin=f).T(MZ) + extrusion([(zi, x - 1.10), (zi, x - 1.235), (a1 + .10, x - 1.10)], y - .42, y + .42, fin=f).T(PXZ)      # cordons
    return lisse(p, 35)


''' + t[j:]
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("q[-1, 1] = min(q[-1, 1], q[-1, 1]); ", "u = (4.88 + dx - s * q[-2, 0]) / (s * q[-1, 0] - s * q[-2, 0]); q[-1] = q[-2] + min(1, u) * (q[-1] - q[-2]); ")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
