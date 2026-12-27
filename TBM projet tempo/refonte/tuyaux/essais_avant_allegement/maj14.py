p = "refonte/tuyaux/essais/neuf4.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
r('montee jusqu\'a 1,1 in vers s = 63 ; la feuille reste plaquee autour de la mise a l\'air."""\n    b0, b1, h0, h1 = _talus_caisson(s); y = np.asarray(y, float); v = np.clip((np.hypot(y + .35, s - 58.52) - .90) / .55, 0, 1); return np.interp(s, S_RELIEF, B_RELIEF) * np.clip((h1 - y) / (h1 - h0), 0, 1) * np.clip((y - b0) / (b1 - b0), 0, 1) * v * v * (3 - 2 * v)',
  'montee jusqu\'a 1,1 in vers s = 63."""\n    b0, b1, h0, h1 = _talus_caisson(s); return np.interp(s, S_RELIEF, B_RELIEF) * np.clip((h1 - y) / (h1 - h0), 0, 1) * np.clip((y - b0) / (b1 - b0), 0, 1)')
r("        bo = .035 if s < 56.12 else 0; z = s + .021 * (1.6 - q[:, 1]) * max(0.0, min(1.0, (58.1 - s) / 2.1));", "        ct = np.zeros(m); ct[:nf] = .47 * np.sqrt(np.clip(1 - ((ys + .35) / 1.02) ** 2, 0, 1)) * np.interp(s, (58.3, 58.95, 59.7, 60.8), (0, 1, 1, 0))      # [V] le pli contourne la bride de la mise a l'air\n        bo = .035 if s < 56.12 else 0; z = s + ct + .021 * (1.6 - q[:, 1]) * max(0.0, min(1.0, (58.1 - s) / 2.1));")
r("for t in (.28, .50, .66, .78, .88)]", "for t in (.28, .50, .65, .77, .88)]")
open(p, "w", encoding="utf-8", newline="\n").write(s)
p = "refonte/tuyaux/essais/neuf2.py"; s = open(p, encoding="utf-8").read()
r('p = p + collier(q, t, .27, tuple(u), "gaine_noire", "cadmium_jaune", l=.62, lp=.75, ep=.13); a = w + np.array([.0, .02, -.16]); b = V(17.30, -5.10, 56.1)', 'p = p + _collier_ferme(q, t, .27, tuple(u), "gaine_noire", "cadmium_jaune", l=.62, lp=.75, ep=.13, vis=False); a = w + np.array([.10, .03, -.12]); b = V(22.46, -4.05, 55.80)')
r("+ balaye(droite(a, b), .095, 10, \"champagne\")", "+ balaye(droite(a, b), .095, 12, \"champagne\")")
r("[V] rondelle (16,97 ; -5,45 ; s 50,6) et tige champagne de 0,19 in vers le caisson", "[V] rondelle (16,97 ; -5,45 ; s 50,6) et tige champagne de 0,19 in, devant la grosse gaine, jusqu'a l'arete avant du caisson (906)")
r("repere(a + norme(b - a) * .62, b - a))", "repere(a + norme(b - a) * .45, b - a))")
open(p, "w", encoding="utf-8", newline="\n").write(s)
p = "refonte/tuyaux/essais/neuf1.py"; s = open(p, encoding="utf-8").read()
r("# <<< fin", '''def _collier_ferme(p, d, r, patte=(0, 1, 0), fin="gaine_noire", acier="inox", l=.5, lp=.55, vis=True, ep=.11, n=18):
    """Collier coussine FERME : bande de caoutchouc, feuillard, patte de fixation tournee vers 'patte' et son boulon."""
    b = r + ep; q = revolution([(-l / 2, r - .03), (-l / 2, b - .02), (-l / 2 + .02, b), (l / 2 - .02, b), (l / 2, b - .02), (l / 2, r - .03)], n, fin, ferme=True, seuil=50) + revolution([(-l * .19, b - .02), (-l * .19, b + .03), (l * .19, b + .03), (l * .19, b - .02)], n, acier, ferme=True)
    q = q + bloc(rect(lp + .10, .13, .02, b + lp / 2 - .05), -l * .30, l * .30, .015, acier, bas=.015)
    if vis: q = q + (_ecrou_f(.14, tige_=.07) + _vis_c(.13).T(tra(0, 0, -.13) @ rot("X", 180))).T(repere((b + lp * .62, .065, 0), (0, 1, 0)))
    return q.T(repere(p, d, patte))
# <<< fin''')
if "manchon_rose" in s: s = s.replace('"manchon_rose"', '"vernis_rose"')
open(p, "w", encoding="utf-8", newline="\n").write(s)
p = "refonte/tuyaux/essais/neuf3.py"; s = open(p, encoding="utf-8").read()
r('n_ = n_ + collier(a, t, R, (0, .68, -1), "gaine_noire", l=.7, lp=.66, ep=.12)', 'n_ = n_ + _collier_ferme(a, t, R, (0, .68, -1), "gaine_noire", l=.7, lp=.66, ep=.12)')
r("V(19.8, -9.3, 52.8), V(19.95, -7.0, 53.42), V(19.95, -5.15, 54.12), V(19.95, -4.15, 54.62), V(19.95, -3.45, 55.15), V(19.95, -3.20, 55.60)]", "V(19.75, -9.3, 52.85), V(19.80, -7.0, 53.45), V(19.72, -5.15, 54.20), V(19.70, -4.25, 54.68), V(19.70, -3.60, 55.18), V(19.70, -3.28, 55.70)]")
open(p, "w", encoding="utf-8", newline="\n").write(s)
