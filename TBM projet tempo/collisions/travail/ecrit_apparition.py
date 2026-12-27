# ecrit integration/navigation_graph_pilot.cfg a partir de deux points du repere H (pouces), et remesure leur degagement
import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, controle as c, dessin, volumes as v
sol = lambda a: -54.0 + (a + 46.3) * (-.005345); pi = lambda x, a: (0. - x * .0254 / .3048 if x else 0., sol(a) * .0254 / .3048, (a * .0254 - 1.10) / .3048)
(P, N, L), (K, M, LK) = dessin.assemble(c.MOD("ouvert"), c.ETATS["ouvert"]); V = K.reshape(-1, 3); V, F = v.affine(V, np.arange(len(V)).reshape(-1, 3), 3.); h = V[:, 1] - sol(V[:, 2]); B = V[(h > 2) & (h < 79)][:, [0, 2]]
libre = lambda x, a: np.sqrt(((B - [x, a]) ** 2).sum(1).min()) * 2.54
G, R = (100., -265.), (0., 101.); g, r = libre(*G), libre(*R); print("degagement : porte cabine %.0f cm, devant le nez %.0f cm" % (g, r)); assert g > 180 and r > 180
T = """; TBM 960 - points d'apparition du personnage a pied (PROPOSITION, jamais essayee dans le jeu)
; Place prevue : common\\navigation_graph\\navigation_graph_pilot.cfg
; [D] Spawn Pilot (Transversal) : fichier charge par son nom ; un noeud remplace celui du graphe par defaut qui porte la meme etiquette, les autres (PILOT_SEAT) restent.
; [D] pos en pieds depuis la reference de l'avion ; [E] ordre droite, haut, avant et cap 90 = regard vers la droite, deduits de l'exemple du fil devsupport 11904.
; [M] degagement au sol, portes ouvertes et groupe de parc arrive : %.0f cm autour du premier point, %.0f cm autour du second.

[Version]
major = 1
minor = 0

[MainGraph.0]
nodes = SPAWN_EXTERIOR, SPAWN_EXTERIOR_RTC

; a gauche, derriere l'aile, a 2 m du pied de l'escalier, tourne vers l'avion
[Node.0]
name = SPAWN_EXTERIOR
tag = SPAWN_EXTERIOR
pos = %.2f, %.2f, %.2f
pbh = 0, 0, 90
projectOnGround = 1

; a 2 m devant le cone d'helice, tourne vers l'avion
[Node.1]
name = SPAWN_EXTERIOR_RTC
tag = SPAWN_EXTERIOR_RTC
pos = %.2f, %.2f, %.2f
pbh = 0, 0, 180
projectOnGround = 1
""" % (g, r, *pi(*G), *pi(*R))
open("H:/TBM 980/TBM 960/TBM projet tempo/collisions/integration/navigation_graph_pilot.cfg", "w", encoding="utf-8", newline="\r\n").write(T); print(T)
