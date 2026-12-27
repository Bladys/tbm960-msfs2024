"""Superpose les lignes de la livree du capot (s, y) a la photo calibree de F-HAHF (cote gauche)."""
import sys, re
sys.argv = [sys.argv[0]] + sys.argv[1:]
from joint_droit import *
src = open(os.path.join(ICI, "src/peindre_moteur.py"), encoding="utf-8").read(); L = {}
for n in ("ROUGE_HAUT", "ROUGE_BAS", "BLANC_ARGENT", "CRETE", "COIN_ROUGE"):
    L[n] = eval(re.search(r"^%s = (\[.*?\])\s*$" % n, src, re.M).group(1))
if __name__ == "__main__":
    from scipy.interpolate import PchipInterpolator
    C = dict(ROUGE_HAUT="#00ff00", ROUGE_BAS="#00ffff", BLANC_ARGENT="#ffff00", CRETE="#ff00ff", COIN_ROUGE="#ff8800"); O = []
    for n, P in L.items():
        f = PchipInterpolator(*zip(*P)); s = np.linspace(max(5.0, P[0][0]), min(73.4, P[-1][0]), 60); y = f(s)
        O.append((np.array([PC.pt(a, PC.abscisse(a, y=float(b)), 1) for a, b in zip(s, y)]), C[n]))
    x0, y0, w, h = map(int, sys.argv[2:6]); calque(sys.argv[1], O, (x0, y0, w, h), sys.argv[6], taille=1600, gamma=1.2, ep=2)
