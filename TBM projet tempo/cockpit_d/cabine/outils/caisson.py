# Caisson garni de cuir sous le bord avant des sieges arriere : lu sur le guide p. 17, avec la camera calee sur la p. 11 (meme point de vue).
import json, sys, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/outils")
import cale as K
g = np.array(json.load(open(K.W + "g11_cam.json")))
px = lambda x, y: (470 + x / 2, 540 + (y - 530) / 2)      # lu sur l'agrandissement x2 de la page 17
def sur_y(uv, y): d = K.rayon(g, [uv])[0]; return g[:3] + d * (y - g[1]) / d[1]
def sur_a(uv, a): d = K.rayon(g, [uv])[0]; return g[:3] + d * (a - g[2]) / d[2]
# controle du point de vue commun : bords des deux assises, lus sur chaque page (agrandissement x2)
for n, p11, p17 in (("bord droit de l'avion", 70, 62), ("bord gauche de l'avion", 1092, 1092), ("jour entre les assises", 582, 584)): print(f"{n} : p. 11 {p11}, p. 17 {p17}, ecart {abs(p11 - p17) / 2:.1f} px")
for n, bas, g0, d0, h in (("droit", (325, 916), (163, 860), (488, 860), (330, 813)), ("gauche", (863, 912), (708, 860), (1018, 860), (860, 810))):
    B = sur_y(px(*bas), -15.6); a = B[2]; G, D, H = (sur_a(px(*q), a) for q in (g0, d0, h))
    print(f"caisson {n} : pose au sol -> face avant a {a:.1f} ; x {D[0]:.1f} a {G[0]:.1f} (largeur {abs(D[0] - G[0]) * 25.4:.0f} mm) ; haut y {H[1]:.1f} (hauteur {(H[1] + 15.6) * 25.4:.0f} mm)")
    for a2 in (-216., -220., -224.):
        G, D, H, b = (sur_a(px(*q), a2) for q in (g0, d0, h, bas)); print(f"    si a {a2:.0f} : x {D[0]:.1f} a {G[0]:.1f}, largeur {abs(D[0] - G[0]) * 25.4:.0f} mm, y {b[1]:.1f} a {H[1]:.1f}")
# second critere : les glissieres du caisson tombent sur les rails de plancher du modele
v = K.Z["CABINE_RAILS|v"]; xs = np.sort(v[:, 0]); grp = np.split(xs, np.where(np.diff(xs) > .8)[0] + 1); rails = [(round(float(q.min()), 1), round(float(q.max()), 1)) for q in grp]; print("rails x", rails, "y", v[:, 1].min().round(1), v[:, 1].max().round(1), "a", v[:, 2].min().round(1), v[:, 2].max().round(1))
C = [np.mean(q) for q in rails]
for n, u in (("droit", (195, 463)), ("gauche", (733, 990))):
    for a2 in np.arange(-214., -231., -2.):
        P = [sur_a(px(q, 860), a2) for q in u]; print(f"  {n} a {a2:.0f} : glissieres x {P[0][0]:.1f} et {P[1][0]:.1f}, ecartement {abs(P[0][0] - P[1][0]):.1f} in")
mur = K.Z["CABINE_MUR_BAS_D|v"]; s = mur[(mur[:, 2] < -214) & (mur[:, 2] > -232)]
for y0, y1 in ((-15.7, -13), (-13, -10), (-10, -6)): q = s[(s[:, 1] >= y0) & (s[:, 1] < y1)]; print("  paroi droite, y", y0, y1, ": x le plus proche de l'axe", q[:, 0].max().round(1) if len(q) else "-")
