from plans import *
def tg(i, p, j, q): P, e = tri(CAMS[i], np.array(p, float), CAMS[j], np.array(q, float)); return H(P)[0], e
q, e = tg("D", (3228, 2436), "A", (4007, 2451)); print("EMERGENCY RAM AIR (poignee grise) D x A : x %.2f y %.2f a %.2f ecart %.2f" % (*q, e))
P = Pinv(q)[0]; c = CAMS["D"]; z = abs((P - c[:3]) @ rayon(c, [np.array([c[7], c[8]])])[0]); print("  cote du carre %.1f mm, bouton rond %.1f mm (profondeur %.1f)" % (56 * z / c[6] * 25.4, 41 * z / c[6] * 25.4, z))
q, e = tg("D", (3249, 2320), "A", (4007, 2300)); print("ecart de controle (rien) ", e)
# bouton de prise statique : lu dans D, plan du bas, tete a ~1.2 in de la plaque ; axe
for h in (.4, .8, 1.2): p = sur_plan(CAMS["D"], [np.array([3249., 2316.])], *plan("bas", h))[0]; print("prise statique h %.1f : x %.2f yP %.2f -> H y %.2f a %.2f" % (h, p[0], p[1], *H(p)[0][1:]))
for n, a, b in (("frein de parc", None, None),): pass
