# pourquoi les six triangles du trou du pilote etaient dits « jamais vus » : pixels recus depuis chacune des 72 places de l'analyse (exporter_fus.places), vers le trou
from zoom import *
r, n, rm = scenes("ferme"); C = [(.615,.144,-3.737),(.614,.203,-3.752),(.618,.203,-3.722),(.622,.229,-3.722),(.656,.212,-3.726),(.657,.195,-3.733)]; c = r.X.mean(1); T = [int(np.abs(c - p).sum(1).argmin()) for p in C]
cible = np.array((.614, .203, -3.752)); L = []
for a in (-118, -135, -160, -185, -205, -220, -240, -262):
    for x in (-13, 0, 13):
        for y in (4, 16, 27):
            e = np.array((x, y, a)) * .0254; z, i = render(r, e, cible - e, .5, 700, 700, mask=~r.blend); L.append((int(np.isin(i, T).sum()), (x, y, a)))
print("places de la grille d'ou l'on voit le trou :", sorted([l for l in L if l[0]], reverse=True), "sur", len(L))
g = lambda X: L
P = [(x, y, a) for a in range(-262, -108, 9) for x in (-15, -9, 0, 9, 15) for y in (2, 10, 18, 25, 29)]; K = []
for p in P:
    e = np.array(p) * .0254
    if abs(e[2] + 3.7) > 1.2: continue
    z, i = render(r, e, cible - e, .5, 500, 500, mask=~r.blend); K.append((int(np.isin(i, T).sum()), p))
print("faces_vues.py :", sorted([l for l in K if l[0]], reverse=True)[:12], "sur", len(K))
