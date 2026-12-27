# -*- coding: utf-8 -*-
"""Mode d'emploi et liste de verification pour la 0.5.0 (helice en marche, plans). Remplace ou s'arrete. python doc_050.py  (depuis TBM projet tempo)"""
import os

def charge(p): return open(p, "rb").read().decode("utf-8").replace("\r\n", "\n")
def ecrit(p, s):
    with open(p + ".neuf", "wb") as f: f.write(s.encode("utf-8"))
    os.replace(p + ".neuf", p)
def r(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:100]); return s.replace(a, b)

L = "avion/LISEZMOI_modele.md"; s = charge(L)
s = r(s, "Tout est assemblé et animé. Le poste", "Tout est assemblé et animé, et l'hélice suit le moteur : drapeau à l'arrêt, départ, régime, inversion et arrêt sont réglés sur des films de l'avion. Le poste")
i = s.index("| Calage des pales | inversion au sol"); j = s.index("\n", i)
s = s[:i] + """| Démarrage du moteur | Ctrl+E. Le démarreur tourne seul pendant 9,5 s, pales en drapeau, puis viennent le carburant et la flamme. Les pales quittent le drapeau vers 32 s et sont au petit pas vers 48 s. Ralenti vers 1 100 tr/min |
| Manette des gaz | l'hélice prend 1 925 tr/min, puis le pas s'ouvre avec la puissance ; à fond, 100 % de couple. Il n'y a pas de levier d'hélice, comme sur l'avion : ces commandes du simulateur sont coupées |
| Inversion | au sol, manette sous le ralenti : les pales passent à -9,3° et soulèvent poussière, neige ou eau selon le sol |
| Arrêt du moteur | Ctrl+Maj+E : pales en drapeau en 3 à 4 s, hélice arrêtée en 40 s environ |
| Drapeau au sol (GND FEATHER) | au sol, moteur au ralenti depuis 5 s : commande `TOGGLE_FEATHER_SWITCHES` à associer à une touche, en attendant le bouton du poste |
| Air chaud | moteur en marche, l'air tremble à la sortie des deux échappements. Pas de fumée, comme sur l'avion |""" + s[j:]
s = r(s, "| Portes du capot | au sol, moteur arrêté (Ctrl+Maj+E) : clic sur une porte |", "| Portes du capot | au sol, moteur arrêté (Ctrl+Maj+E) et hélice immobile : clic sur une porte |")
s = r(s, "- Le comportement de l'hélice en vol : la documentation n'accepte", """- L'hélice en marche : les temps et les valeurs attendus sont dans la liste de vérification. Le ralenti et le couple dépendent aussi du calcul d'hélice du simulateur ; un écart d'une centaine de tours se règle dans `common\\config\\engines.cfg` (`minimum_on_ground_beta` pour le ralenti, `n1_to_shaft_torque_table` pour le couple).
- Si l'hélice reste en drapeau moteur en marche, ou si le moteur ne prend pas : retirer le composant `HELICE_REGIME` de `TBM960_HELICE.xml`, puis recompiler. Le simulateur gère alors l'hélice tout seul, sans les temps du vrai avion.
- La documentation n'accepte""")
s = r(s, "| visionneur 3D : un seul fichier, à ouvrir dans un navigateur, sans connexion |", """| visionneur 3D : un seul fichier, à ouvrir dans un navigateur, sans connexion. On peut y démarrer le moteur, pousser la manette et couper |
| `PLAN_COCKPIT.html` | plan du cockpit : dessin à l'échelle, chaque commande et ce qu'elle fera, étapes et durées |
| `PLAN_STUDY_LEVEL.html` | plan de l'avion « study level » : systèmes à simuler, étapes, durées, essais en vol |""")
s = r(s, "| Boudins de dégivrage | dessinés,", """| Ralenti | un seul, à 58 % de Ng. L'avion en garde 70 % en vol : c'est prévu avec le « study level » |
| Départ moteur froid | le film d'un moteur froid quitte le drapeau 6 s plus tard ; le modèle suit toujours le moteur tiède |
| Boudins de dégivrage | dessinés,""")
s = r(s, "- **Placard d'huile du capot**", """- **Moteur et hélice en marche** : temps, régimes, couples et températures viennent de films de l'avion. Estimés : le moment d'inertie de l'hélice, l'angle des pales au ralenti (11°), la puissance en inversion et sa vitesse d'entrée.
- **Placard d'huile du capot**""")
s = r(s, "| Calage | les pales suivent `PROP BETA` : petit pas, drapeau, inversion |", """| Calage | les pales suivent `PROP BETA` : petit pas, puissance, inversion. En drapeau et pendant la sortie du drapeau, elles suivent `L:1:TBM960_BETA` |
| Départ, régime et arrêt de l'hélice | composant `HELICE_REGIME` de `TBM960_HELICE.xml`. Il retient le carburant pendant les 9,5 premières secondes du démarreur (vanne n° 1), puis impose l'angle des pales tant qu'il dépasse 11° ; ensuite, le régulateur du simulateur prend la main. `L:1:TBM960_GND_FEATHER_DEMANDE` à 1 demande le drapeau au sol |
| Couple, température, huile | tables de `common\\config\\engines.cfg`, tirées des mêmes films |
| Air chaud, projections au sol | composants `ECHAPPEMENT_CHALEUR` du capot et `INVERSION_SOL` de `common\\model\\exterior.xml` |""")
s = r(s, "| Portes du capot | clic sur la porte, au sol et moteur arrêté ;", "| Portes du capot | clic sur la porte, au sol, moteur arrêté et hélice sous 10 tr/min ;")
s = r(s, "Chaque valeur y est marquée officielle, calculée ou à régler.", "Chaque valeur y est marquée officielle, calculée ou à régler. L'hélice pilote aussi la vanne de carburant n° 1 : sur l'autre avion, ce doit être la coupure du moteur, sinon retirer de `HELICE_REGIME` les deux lignes `FUELSYSTEM_VALVE`.")
s = r(s, "`TIGE_G`, `TIGE_D` ; animations `CAPOT_PORTE_G`", "`TIGE_G`, `TIGE_D`, `FX_ECH_G` et `FX_ECH_D` (sortie des échappements, pour l'air chaud) ; animations `CAPOT_PORTE_G`")
s = r(s, "Ensuite : `assembler.py`, `visionneur_donnees.py` puis `visionneur.py`,", "Après un export du capot : `noeuds_effets.py`, qui replace les deux repères des échappements. Le moteur en marche du visionneur vient de `marche_visionneur.py`, avec les relevés de `releves_films.json` et les tables de `engines.cfg`.\n\nEnsuite : `assembler.py`, `visionneur_donnees.py` puis `visionneur.py`,")
s = r(s, "Contrôles : `verifier_accord_textures.py` (les textures vont-elles avec les modèles ?),", "Contrôles : `essai_regime.py` (l'hélice et les tables du moteur contre les films, hors simulateur), `essai_marche.mjs` (la même chose pour le visionneur, avec Node), `verifier_accord_textures.py` (les textures vont-elles avec les modèles ?),")
s = r(s, "- Vidéos : [portes et escaliers]", "- Moteur et hélice en marche : films du TBM 960, [démarrage](https://www.youtube.com/watch?v=WNnnKuvnjEw), [vol complet](https://www.youtube.com/watch?v=Gt0LAkOTWjw), [hélice vue de l'extérieur](https://www.youtube.com/watch?v=uPAzKxq-JRY), [départ à chaud et arrêt](https://www.youtube.com/watch?v=R0ANsPfTNiI) ; [formules du moteur dans MSFS](https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/engines/engines.cfg-additional-information/)\n- Vidéos : [portes et escaliers]")
ecrit(L, s)

V = "avion/A_VERIFIER_DANS_MSFS.md"; s = charge(V)
s = r(s, "Version 0.4.0.", "Version 0.5.0."); s = r(s, "Compter un quart d'heure.", "Compter vingt minutes.")
i = s.index("| 12 | Démarrer le moteur |"); j = s.index("## Fluidité")
s = s[:i] + """| 12 | Au sol, ouvrir la trappe de la prise de parc, puis cliquer sur la prise | le chariot arrive, le câble se branche, l'avion est alimenté |
| 13 | Cliquer au pied de la roue avant | les trois paires de cales se posent et restent en place ; un clic sur une cale les enlève |

## Moteur et hélice

Avion sur un parking, moteur arrêté, vue extérieure de face. Les temps partent de l'appui sur Ctrl+E.

| N° | À faire | Ce qui est attendu |
|---|---|---|
| 14 | Regarder l'hélice avant de démarrer | pales en drapeau : la tranche face au vent |
| 15 | Démarrer (Ctrl+E) | l'hélice part lentement, pales en drapeau ; elle les quitte vers 32 s, puis accélère. Pales au petit pas vers 48 s, ralenti entre 1 000 et 1 200 tr/min. Elle tourne dans le sens des aiguilles d'une montre vue du poste |
| 16 | Freins serrés, pousser la manette doucement, puis à fond | le régime monte à 1 925 tr/min et n'en bouge plus ; à fond, le couple est entre 97 et 103 % |
| 17 | Ramener au ralenti, puis passer en inversion | le régime reste sous 2 000 tr/min ; la poussière, la neige ou l'eau se soulève devant l'avion |
| 18 | Regarder derrière les échappements | l'air tremble un peu, sans fumée |
| 19 | Arrêter (Ctrl+Maj+E) | pales en drapeau en 3 à 4 s, hélice arrêtée en 40 s environ. Les portes du capot ne s'ouvrent qu'ensuite |
| 20 | Recommencer un vol depuis une piste | moteur déjà en marche, pales au petit pas dès le début |

Pour lire les chiffres sans cockpit : mode développeur, fenêtre des moteurs (`Debug`, `Aircraft`, `Engines`). Si un temps ou un chiffre s'écarte, le noter tel quel suffit.

""" + s[j:]
s = r(s, "| 15 | Images par seconde,", "| 21 | Images par seconde,"); s = r(s, "| 16 | Facultatif, mode développeur", "| 22 | Facultatif, mode développeur")
ecrit(V, s); print("mode d'emploi et liste de verification ecrits")
