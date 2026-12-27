# -*- coding: utf-8 -*-
"""Module roue_princ (train principal gauche) : pneu 18 x 5.5 a 10 plis, jante Parker 40-489 en deux moities, roulements, ecrou et bouchon d'essieu, disque 159-02700, frein Parker 30-311.

Repere de la roue : origine sur l'axe, dans le plan de joint des deux demi-jantes ; X vers l'arriere, Y vers le haut, Z vers l'exterieur (fourche et frein). Vu de l'exterieur de l'avion, les angles sont ceux d'un dessin ordinaire.
Les demi-jantes sont decrites dans le repere du dessin Parker (tirants a 15 degres + 60 k), tourne ensuite de CALE autour de Z.
Repere d'une face (p, q, s), pour les lettres et les marques : p vers le haut, q vers la gauche de l'observateur, s vers lui ; angle horaire phi, 0 = haut.

Sources : [O] plans Parker AWBPC0001 et SB7109, vues isometriques redressees puis mesurees au trait (rayons et profondeurs) ; [P] photo Daher « trappe basse » b, vrai 960, camera calee ; N961PG et N11MA, cote fuselage ; N101NX, frein et cles d'une jambe deposee."""
import math, os, hashlib, inspect
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan as demi_espace, union, moins, inter, coule
import cotes_aile as G

XJ, YE, AE = float(G.ROUE_X["joint"]), float(G.ESSIEU[1]), float(G.ESSIEU[2])
ROUE = repere((XJ, YE, AE), (1, 0, 0), (0, 0, -1))       # repere de la roue -> H
CALE = 52.0                                              # angle du dessin Parker, roue au repos : met la valve a 264 deg de la photo b, en face d'une petite fenetre [P]
JANTE = ROUE @ rot("Z", CALE)
FACE = {1: np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]]), -1: np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]])}      # repere d'une face -> repere de la roue ; 1 : exterieur, -1 : fuselage
ZR = (1.86 - 2.39) / 2                                   # milieu des faces de rebord = milieu du pneu : x 76,435 [O]
JEU = .012                                               # entre deux pieces posees l'une contre l'autre
RT, T_TIRANTS = 3.0, [15.0 + 60 * k for k in range(6)]   # cercle de 6,0 in [O]
T_CLES = [5.1 + 40 * k for k in range(9)]                # milieu des neuf encoches de la couronne [O]


