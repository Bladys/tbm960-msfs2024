p = "refonte/tuyaux/essais/neuf2.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
# n138 : raccord 0,4 in plus en arriere
r("(.75, .225, \"champagne\"), (3.35, .225)]", "(.75, .225, \"champagne\"), (3.75, .225)]")
r("_coque(T_, [(3.30, .10), (-.05, .10)]", "_coque(T_, [(3.70, .10), (-.05, .10)]")
r("(3.02, six_pans(.52, .24,", "(3.42, six_pans(.52, .26,"); r("(3.32, six_pans(.56, .56,", "(3.73, six_pans(.56, .58,"); r("_plein([(.54, .20), (.72, .19), (.80, .11)]", "_plein([(.56, .20), (.72, .19), (.80, .11)]")
# sonde : platine, serre-cable, cable
i = s.index("    a, b = V(17.75, -5.0, 43.28)"); j = s.index("    return p\n\n\ndef ferrures_vertes")
s = s[:i] + '''    a, b = V(17.72, -4.86, 43.46), V(15.0, -4.72, 43.60); d = norme(b - a); p = p + (bloc(rect(.92, .92, .12), -.10, -.02, .015, "acier_usine", bas=.015) + _plein([(-.02, .40), (.16, .40), (.20, .34), (1.05, .34), (1.06, .345, "nylon_bleu"), (1.22, .345), (1.23, .30, "acier_sombre"), (1.75, .30), (1.80, .33), (2.05, .33), (2.10, .24), (2.70, .20)], 18, "gaine_noire", 35) + aux(_vis_b(.07), [polaire(.33, a_) for a_ in (40, 140, 220, 320)], .16)).T(repere(a, d, (0, 1, 0)))
    K = repere(a + d * 2.62, d, (0, 1, 0))
    for s_ in (-1, 1): p = p + bloc(adouci([(-.30, .11), (.30, .11), (.24, .24), (-.24, .24)], .04, 45), 0, .20, .02, "acier_usine", bas=.02).T(K @ rot("Z", 0 if s_ > 0 else 180)) + _vis_c(.085, "inox_poli").T(K @ repere((s_ * .21, .22, .10), (0, 1, 0)))
    c = souple([a + d * 2.6, a + d * 3.0, V(14.05, -4.30, 43.72), V(13.50, -3.65, 43.72), V(13.62, -2.95, 43.95), V(14.35, -2.25, 44.6), V(15.2, -1.75, 45.4)], .15); p = p + balaye(allege(c, 10, 3), .085, 8, "gaine_noire") + ligature(c[-2], c[-1] - c[-4], .10, (0, 1, 0), l=.12)
    o, e = _ligne_basse(4.35), norme(_bas(37.4) - _bas(47.2)); u = a - d * .06; K = repere((u + o) / 2, norme(np.cross(e, u - o)), u - o); l_ = float(np.linalg.norm(u - o)); p = p + bloc(adouci([(-l_ / 2 + .80, -.34), (l_ / 2, -.40), (l_ / 2, .40), (-l_ / 2 + .80, .34)], .05, 45), -.05, .05, .015, "acier_usine", bas=.015).T(K) + aux(_ecrou_f(.12), [(l_ / 2 - .45, -.16), (l_ / 2 - .45, .16), (-l_ / 2 + 1.05, 0)], .05).T(K)
''' + s[j:]
# jambe : tete du cote moteur de la plaque, bas decale de 0,15 in, rayon 0,27
r("J = souple([L(1.62, -1.62, 1.12), V(18.02, .0, 51.65), V(17.83, -4.6, 50.75), V(17.78, -8.3, 50.05), V(17.84, -10.9, 49.7), V(17.90, -14.0, 49.35)], .1)", "J = souple([L(1.98, -1.45, 1.38), L(1.96, -2.2, 1.40), V(17.80, -2.3, 51.15), V(17.75, -4.6, 50.66), V(17.68, -8.3, 49.92), V(17.72, -10.9, 49.50), V(17.80, -14.0, 49.05)], .1)")
r("[(0, .16), (.30, .22), (.95, .29), (-.80, .29), (-.45, .22), (-.0, .16)], 18, f, ang=9, lmax=6)", "[(0, .15), (.55, .20), (1.30, .27), (-.80, .27), (-.45, .20), (-.0, .15)], 18, f, ang=9, lmax=7)")
r("p = p + bloc(enveloppe([(-.55, 0, .30), (.35, 0, .30)], 14), -.10, .06, .02, f, bas=.02).T(repere(J[0], u0, t0)) + _ecrou_f(.17, \"cadmium_jaune\").T(repere(J[0] - u0 * .10 + t0 * .30, -u0))", "p = p + bloc(enveloppe([(-.60, 0, .30), (.30, 0, .30)], 14), -.17, .06, .02, f, bas=.02).T(repere(J[0], u0, t0)) + _ecrou_f(.17, \"cadmium_jaune\").T(repere(_l(Q, 1.70, -1.40, 1.38), -e_))")
r("collier(q, t, .29, tuple(u)", "collier(q, t, .27, tuple(u)")
open(p, "w", encoding="utf-8", newline="\n").write(s)
