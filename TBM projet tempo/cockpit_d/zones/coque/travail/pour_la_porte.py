# -*- coding: utf-8 -*-
"""pour_la_porte.py : ecrit ../POUR_LA_PORTE.md et ../sortie/bord_porte.json (arete du montant, normale, profondeurs) pour le correcteur de la porte pilote"""
import json, time
from levre_essai import *
S, JEU, EP, AIR = porte.S_ARETE, 2.5 * IN, 3.5 * IN, 1.5 * IN
u = np.linspace(.13, 1.22, 2200); q, t = arete(u); X = peau(*q.T); y = X[:, 1]; i, e, d = loc(q)
tg = np.gradient(X, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; ts = peau(*(q + t * .05).T) - X; ts -= (ts * tg).sum(1)[:, None] * tg; ts /= np.linalg.norm(ts, axis=1)[:, None]; n = np.cross(tg, ts); n *= np.sign((n * (np.array([0, 16, -130.]) - X)).sum(1))[:, None]
habd = np.array([np.interp(a - JEU, h[::-1, 0] if h[0, 0] > h[-1, 0] else h[:, 0], h[::-1, 1] if h[0, 0] > h[-1, 0] else h[:, 1]) for a, h in zip(e, L.H[i][:, 2:9])])      # habillage actuel a 2,5 mm en deca de l'arete
bas = d + EP + AIR; o = lambda v, f: " | ".join(f % x for x in v)
def lig(k): return "| %.2f | %.2f | %.2f | %s | %s | %.2f | %.2f | %.2f |" % (*X[k], o(n[k], "%.3f"), o(-ts[k], "%.3f"), -d[k], -habd[k], -bas[k])
ky = [int(np.abs(y - v)[u < .97].argmin()) for v in np.arange(16, 26.51, .5)]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; k0 = ky[-1]; kh = [int(np.abs(l - l[k0] - v).argmin()) for v in np.arange(.5, l[-1] - l[k0], 1.0)]
G = nuage("PP_GACHES"); r = []; Gi, Ge, Gd = loc(sad(G))
for nom, m in (("basse", G[:, 1] < 20.5), ("haute", G[:, 1] >= 20.5)):
    j = np.nonzero(m)[0]; j = j[(Ge[j] > -.45)]; a = j[Gd[j].argmin()]; ka = int(np.linalg.norm(X - G[a], axis=1).argmin()); r.append((nom, G[a], Ge[a], Gd[a], Ge[j].max(), d[ka], bas[ka], (bas[ka] - Gd[a]) * 25.4)); print(r[-1])
json.dump(dict(repere="H, pouces", jeu_mm=2.5, y=[round(float(v), 3) for v in y[::4]], arete=X[::4].round(4).tolist(), normale=n[::4].round(4).tolist(), vers_la_porte=(-ts[::4]).round(4).tolist(), prof_arete=(-d[::4]).round(4).tolist(), prof_bande_actuelle=(-habd[::4]).round(4).tolist(), prof_bande_voulue=(-bas[::4]).round(4).tolist()), open("../sortie/bord_porte.json", "w"))
tet = "| x | y | a | nx | ny | nz | px | py | pz | prof. arête | bande aujourd'hui | bande voulue |\n|" + "---|" * 12
T = f"""# Pour la porte pilote : le raccord avec le montant de la coque (`coque`, 25/12, {time.strftime('%H h %M')})

**Ce fichier remplace ma note de 13 h 34** (« garde ta garniture où elle est ») : la porte avance maintenant son chant jusqu'à l'arête du montant.
Principe (photo `930_montant_bande_en_retrait.webp`, sans en copier la forme) : joint noir du cadre, bande claire en retrait avec l'échancrure de la gâche, arête moulée nette, surface du montant.

## Qui fait quoi
- **Coque** (`COQ_PAROI_G`) : l'arête, la surface du montant après elle, et une paroi claire de {porte.H_PAROI * 25.4:.1f} mm qui descend de l'arête vers la peau. Le joint noir à lèvre est retiré.
- **Porte** (`PP_HABILLAGE_CLAIR`, fonction `habillage()`) : la bande en retrait, de la joue du cadre jusqu'à ma paroi. Je n'y touche pas. La limite entre les deux est l'arête du tableau ; ce qui est au-delà est caché sous ma garniture.
- **Porte** (`PP_GARNITURE_HAUT`) : la lèvre qui se pose devant la bande et cache les gâches.

## L'arête, du bas du montant au coin haut
Repère H, pouces, un point tous les 0,5 po de hauteur. n = normale du montant, vers la cabine. p = direction vers la porte, dans la surface. Profondeurs mesurées sous la peau.
Courbe fine (tous les ~2 mm) : `sortie/bord_porte.json`.

{tet}
""" + "\n".join(lig(k) for k in ky) + f"""

## La suite, dans le coin puis le long du haut du cadre
Un point tous les 1 po le long de l'arête. Ici la garniture de la porte recouvre déjà l'arête : ne pas la reculer, seulement garder le même bord régulier.

{tet}
""" + "\n".join(lig(k) for k in kh) + f"""

## La lèvre de la porte, de y 16,5 à y 26,5
- Bout de la lèvre : à **2,5 mm** de l'arête (2 à 3), en suivant p. Bord arrondi de 1 à 1,5 mm, régulier, sans dents.
- Face cabine de la lèvre : à la profondeur « prof. arête », donc à fleur du montant. Aujourd'hui la garniture de porte est à 3,2 ou 3,3 po, soit environ 10 mm plus haut que le montant : la faire descendre en pente douce sur les 20 derniers mm avant le bord.
- Épaisseur de la lèvre : **3,5 mm** au plus près du bord.
- Bande : le fond doit être au moins à « bande voulue » (3,5 mm de lèvre + 1,5 mm d'air). « Bande aujourd'hui » est ta joue actuelle, 2,5 mm avant l'arête : elle est déjà un peu plus en retrait, sur toute la hauteur. **Rien à creuser** ; ne la remonte pas.
- Matière de la bande : la même garniture claire. Du noir seulement au ras du joint du cadre et au fond de l'échancrure.

## Les gâches dépassent : à reculer, ou à loger dans le dos de la lèvre
Mesuré sur la porte assemblée à 12 h 50.
""" + "\n".join("- Gâche %s : bout le plus haut en (%.2f ; %.2f ; %.2f), profondeur %.2f po ; la bande voulue y est à %.2f po. Recul pour passer dessous, porte fermée : %.1f mm." % (a, *g, -gd, -b, rc) for a, g, ge, gd, gm, da, b, rc in r) + """
- **Pour que la porte s'ouvre aussi sans toucher, il faut plus : 17 mm pour la basse, 9 mm pour la haute**, tout droit vers la peau (essayé de 0 à 3° avec la lèvre ci-dessous ; 15 mm ne suffit pas pour la basse).
- Les 7 à 8 mm prévus pour la basse ne suffisent donc pas : elle traverserait la lèvre porte fermée. Donner la même course au pêne.
- Autre solution, non essayée : garder un recul plus faible et creuser le dos de la lèvre devant chaque gâche.
- Je n'ai pas vérifié la place derrière les gâches reculées (platine, cadre).

## Ouverture : la lèvre passe
Essai d'une lèvre virtuelle (3,5 mm d'épaisseur, 16 mm de large, à 2,5 mm de l'arête, de y 16,5 à y 26,5), tournée autour de `AXES["PORTE_PILOTE"]`, triangles contre triangles, à 13 angles de 0 à 119° :
- Aucun croisement avec la bande, le cadre, son joint et le tube, à aucun angle.
- Les gâches, là où elles sont aujourd'hui, traversent la lèvre de 0 à 3° : voir le recul ci-dessus.
- L'écart à l'arête grandit au premier degré de 2 mm à y 17, 4 mm à y 20, 8 mm à y 26.
- De y 16 à y 16,5 : lèvre de 2 mm d'épaisseur, à 4 mm de l'arête. Elle passe aussi, et la casquette cache cet endroit.

Contrôle à refaire chez toi avec la vraie garniture : porte à 0, 1°, 2°, 5°, 0,5 et 1.
"""
open("../POUR_LA_PORTE.md", "w", encoding="utf8").write(T)
