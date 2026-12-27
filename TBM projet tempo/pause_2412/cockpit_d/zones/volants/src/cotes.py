# -*- coding: utf-8 -*-
"""Cotes de la zone volants, une seule fois. mm dans le repere local du volant (x gauche, y haut, a nez) sauf mention. [M] mesure sur photo, [D] manuel, [E] estime."""
import math
import numpy as np
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def nrm(elev, ext): e, x = math.radians(elev), math.radians(ext); return np.array([math.sin(x), math.sin(e) * math.cos(x), -math.cos(e) * math.cos(x)])
# --- place des volants dans H (pouces) : origine locale, axe du tube
XV, YV, AV = 12.55, 8.152, -120.0                       # [M] origine locale du volant gauche ; le droit est en miroir
TROU = (12.55, 7.57, -114.25)                             # [M] centre de l'ouverture de la planche, 56,0 mm
AXE = unit((0, (TROU[1] - YV) / (TROU[2] - AV), 1.0))      # vers le nez, dans H (et dans le repere local)
R_TUBE, R_COL, R_BAG_I, R_BAG_E = 19.0, 22.5, 23.35, 34.0  # [M] tube 38, collier 45, bague de guidage 46,7
POUSSE, TIRE, ROULIS = 36.0, 132.0, 75.0                   # tire et roulis du poste actuel ; poussee ramenee de 56 a 36 mm : au-dela le moyeu, tourne, touche la commande de PARK BRAKE (mm, mm, degres)
# --- platines (centre, normale, diametre), corne exterieure x > 0 ; l'interieure en miroir. [M] +/- 1 mm
DISC = (np.array([133.35, 102.9, 1.0]), nrm(38.4, -4.0), 22.4); CWS = (np.array([125.9, 84.35, -15.6]), nrm(43.4, -5.2), 19.6)
CHECK = (np.array([101.15, 112.9, 25.65]), nrm(15.5, 1.0), 22.4); TRIM = (np.array([100.85, 113.2, 25.8]), nrm(13.5, 0.0), 30.0)
# --- ecusson [M]
BADGE_C, BADGE_N, BADGE_L, BADGE_H = np.array([0.0, 9.8, -2.45]), unit((0, .281, -.960)), 90.6, 42.8
# --- palonniers, H en pouces [M sur 09a, echelle E]
PX, PDX, PY, PA = 11.35, 4.5, -10.4, -105.2                # milieu des pedales, demi-ecart, axe de bascule (y, a)
PIVOT = (-3.4, -105.2); PAL, FREIN = 16.0, 15.0            # pendule (y, a), angles du poste actuel
COL_X, COL_L, COL_A, COL_Y = 11.35, 99.0, -107.6, -9.25    # caisson central : axe, largeur mm, face avant (a), arete haute (y)
PLANCHER = -15.6
