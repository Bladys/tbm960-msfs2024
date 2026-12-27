from lignes import *
C = json.load(open(ICI + "/cams.json")); print({k: v for k, v in C["hegm"].items() if k in ("tau", "radome", "pos", "f")})
print("a_ba(178) %.2f a_ba(184) %.2f y_ba %.2f / %.2f ; BOUDIN_H(184) %.2f BOUDIN_B(184) %.2f" % (G.a_ba(178.), G.a_ba(184.), G.y_haut(np.array([178.]), np.array([G.a_ba(178.) - 1e-4]))[0], G.y_haut(np.array([184.]), np.array([G.a_ba(184.) - 1e-4]))[0], G.BOUDIN_H(184.), G.BOUDIN_B(184.)))
# directions de vue au radar, dans le repere local
for k in CA: d = OR - CA[k]["pos"]; d = d / np.linalg.norm(d); print(k, "vue X %.2f Y %.2f Z %.2f" % (d @ EX, d @ EY, d @ UR), "H", d.round(2))
# anneau et vis : ecart entre le modele et hegm
hv = [(45, (3073, 1424)), (90, (3290, 1876)), (135, (3184, 2377)), (0, (2674, 1291)), (180, (2830, 2608))]
for f, q in hv: print("vis hegm", f, (pix("hegm", (6.02 * math.sin(math.radians(f)), 6.02 * math.cos(math.radians(f)), 0.0)) - np.array(q)).round(1))
# bords du boudin sur hegm : le modele decale de (da, dy) minimise l'ecart aux lignes relevees
BH = [(3180 + x / 2.4, 1150 + y / 2.4) for x, y in [(1210, 518), (1400, 497), (1600, 477), (1800, 455), (1915, 443)]] + [(4204, 1290), (4540, 1255), (4887, 1218)]
BB = [(3150 + x / 1.5, 1650 + y / 1.5) for x, y in [(705, 395), (900, 377), (1100, 357), (1400, 331), (1700, 304), (1945, 281)]]
xs = np.linspace(180, 235, 400)
def ec(p, tout=False):
    PH = G.peau(xs, G.BOUDIN_H(xs), "h", .06) + np.array([0, p[1], p[0]]); PB = G.peau(xs, G.BOUDIN_B(xs), "b", .06) + np.array([0, p[1], p[0]]); qh, qb = proj(CA["hegm"], PH), proj(CA["hegm"], PB)
    def v(q, L): L = np.array(L); return np.interp(L[:, 0], q[:, 0], q[:, 1]) - L[:, 1]
    return np.r_[v(qh, BH[:5]), v(qb, BB)]
print("ecart vertical px (modele - photo) haut/bas du boudin, tel quel", ec([0, 0]).round(1))
s = least_squares(ec, [0, 0]); print("decalage de l'aile qui annule l'ecart : da %.2f dy %.2f" % tuple(s.x), ec(s.x).round(1))
