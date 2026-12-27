# -*- coding: utf-8 -*-
"""lisezmoi.py : remplit sortie/LISEZMOI.md avec les chiffres des controles qui viennent d'etre passes (controle.json, livraison.json, cartes)."""
import json, os, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/"
X = json.load(open(Z + "sortie/controle.json", encoding="utf-8")); L = json.load(open(Z + "brouillon/livraison.json", encoding="utf-8")); c = X["collisions"]; f = lambda x, n=1: ("%." + str(n) + "f") % x
f = lambda x, n=1: (("%." + str(n) + "f") % x).replace(".", ","); s = lambda d: sum(d.values()) if isinstance(d, dict) else d
A, C = (np.asarray(Image.open(Z + "sortie/texture/CKP_CONSOLE_%s.png" % q).convert("RGB")) for q in ("ALBD", "COMP")); tri = f"{X['triangles']:,}".replace(",", " ")
# finesse par finition : pixels de la passe NUM rapportes a l'aire vraie de la forme basse
P = np.load(Z + "brouillon/pieces_0.npz"); aire = {}
for k, par, fins in json.loads(bytes(P["__j"]).decode()):
    v = P[k + "|v"]; n = P[k + "|n"]; F = P[k + "|f"]; m = P[k + "|m"]; o = np.r_[0, np.cumsum(n)]
    for i in range(len(n)): q = v[F[o[i]:o[i + 1]]]; aire[fins[m[i]]] = aire.get(fins[m[i]], 0) + np.linalg.norm(np.cross(q[1:-1] - q[0], q[2:] - q[0]).sum(0)) / 2
N = sum(np.bincount(np.asarray(Image.open(Z + "travail/cuisson/NUM_%d.png" % q).convert("RGB"))[..., 0].ravel(), minlength=256) for q in range(4)); num = json.load(open(Z + "travail/cuisson/cuisson.json", encoding="utf-8"))["finitions"]; G = {'pommeau': ('plastique_pommeau', 'cuir_pommeau', 'fil_noir')}; d = {k: (sum(N[num[x]] for x in G.get(k, (k,)) if x in num) / sum(aire.get(x, 0) for x in G.get(k, (k,)))) ** .5 for k in [*num, 'pommeau'] if sum(aire.get(x, 0) for x in G.get(k, (k,))) > 50}
ctl = f"""## Contrôles passés

| Contrôle | Résultat |
|---|---|
| Triangles de la forme basse | {tri} pour un plafond de 30 000 ; {X['noeuds']} nœuds |
| Faces à plus de 4 côtés, retournées, en double, nulles | {s(X['ngones'])}, {s(X['sens_contraire'])}, {s(X['doublons'])}, {s(X['faces_nulles'])} |
| Contrôle de livraison du socle | {len(L)} défaut |
| Coordonnées de texture | hors du carré : {len(X['textures']['hors_carre'])} ; recouvrement : {f(100 * X['textures']['part'], 3)} % ; carré rempli à {f(100 * X['textures']['remplie'], 0)} % |
| Finesse des textures | en pixels par mm : dessus {f(d['console_neutre'])} ; pommeau {f(d['pommeau'])} ; palette des volets {f(d['blanc_casse'])} ; basculeur {f(d['gris_bascule'])} ; moquette de la trappe {f(d['moquette_commune'])} ; sélecteur {f(d['noir_brillant'])} ; face avant {f(d.get('simili_avant', 0))} ; volant de profondeur {f(d['volant_noir'])} ; flancs {f(d['simili'])} |
| Couleur (sRVB) | de {A.min()} à {A.max()}, pour 18 à 235 demandés |
| Trajets réels des 18 mouvements (`outils/trajets.py`) | rien ne se touche |
| Forme basse contre forme haute (`outils/ecart_bas_haut.py`) | coins arrière resserrés le 25/12 ; la forme haute ne dépasse plus la distance de départ des rayons (0,8 mm) que sous le surplomb des joues, partie cachée, et sur 9 mm² de fil (`outils/depasse.py`) |

Le contrôle commun signale {len(c['en_mouvement'])} contacts « en mouvement » (0 au repos). Ils viennent de sa façon de tester, pas de la forme :

- `CON_005` contre `CONSOLE_DESSUS` : il tourne le levier de volets sans l'écart de côté de la grille en zigzag (clé `suit`) ;
- `SOL_001` contre `CONSOLE_PUITS` : il fait glisser la trappe sans la lever d'abord de 12° ;
- `SOL_004` contre `SOL_001` et `SOL_002` : il lève le levier de pompe sous la trappe fermée. **Dans l'avion, la trappe ne doit se refermer que tirette `SOL_003` à 0 et levier `SOL_004` couché.**

Il signale aussi des faces de `CONSOLE_PUITS` « vues de dos » : le plancher de `coque` n'est pas dans ma scène, les rayons passent par le joint de 0,5 mm.
"""
reste = """## Ce qui reste limité

- Couture du cuir, plis du cuir, trame de la toile et grain sont dans la carte de normales, pas dans la forme basse : de très près et de profil, le contour reste lisse. Le moletage du volant de profondeur, lui aussi, est dans la carte.
- Flancs, volant de profondeur et trappe du plancher ont des textures plus larges que les 8 pixels par mm visés (voir le tableau), pour laisser la place au dessus et aux commandes.
- Le bord du plancher et le bas de la planche dépendent des zones `coque` et `planche_cotes` : contre l'export d'`integration` du 25/12 à 9 h 36, aucun croisement au repos ni sur le trajet complet de la trappe (`outils/trappe_coque.py`) ; dans celui de 6 h 30, avec ma forme du 24, aucun croisement avec les zones voisines et aucun jour autour du pylône (3 yeux, 4 256 regards chacun, `outils/bords_avion.py`) ; à refaire si ces zones changent leurs bords.
- Rien n'a été essayé dans le jeu par moi.
"""
t = open(Z + "sortie/LISEZMOI.md.neuf", encoding="utf-8").read() if os.path.exists(Z + "sortie/LISEZMOI.md.neuf") else open(Z + "brouillon/LISEZMOI_modele.md", encoding="utf-8").read()
open(Z + "brouillon/LISEZMOI_modele.md", "w", encoding="utf-8").write(t); t = t.replace("@@CONTROLES@@\n", ctl).replace("@@RESTE@@\n", reste).replace("@@RESTE@@", reste); assert "@@" not in t; open(Z + "sortie/LISEZMOI.md", "w", encoding="utf-8").write(t); print(ctl)
print({k: round(v, 1) for k, v in d.items()})
