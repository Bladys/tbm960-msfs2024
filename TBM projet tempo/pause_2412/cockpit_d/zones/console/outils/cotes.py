# -*- coding: utf-8 -*-
"""cotes.py : reperes et cotes du pylone, mesures sur les photos calees (E eb656, D dash, B ao8, G guide 2025, video V0XP). mm sauf mention."""
import json, math, os
import numpy as np
from scipy.interpolate import PchipInterpolator
MM = 25.4; ICI = os.path.dirname(os.path.abspath(__file__)) + "/"


def cadre(o, u, v, n): M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.asarray(u, float) / MM, np.asarray(v, float) / MM, np.asarray(n, float) / MM, o; return M


def app(M, P): P = np.asarray(P, float); return (np.c_[P.reshape(-1, 3), np.ones(P.size // 3)] @ M.T)[:, :3].reshape(P.shape)


# ---- dessus : u a droite (= -x), v vers l'avant le long de la pente, n sort
NP = math.hypot(1, .1642); EU = np.array([-1., 0, 0]); EV = np.array([0, .1642, 1]) / NP; EN = np.array([0, 1, -.1642]) / NP; OP = np.array([0, 2.24, -120.]); M_PONT = cadre(OP, EU, EV, EN); I_PONT = np.linalg.inv(M_PONT)
BETA = math.atan(1.2898) - math.atan(.1642); VF = 81.39                             # angle entre dessus et pan avant ; abscisse du pli
PF = app(M_PONT, np.array([[0, VF, 0]]))[0]; NA = math.hypot(1, 1.2898); M_AVANT = cadre(PF, EU, np.array([0, 1.2898, 1]) / NA, np.array([0, 1, -1.2898]) / NA)       # pan avant : v = distance depuis le pli
L_AVANT = (4.21 - PF[1]) * MM * NA / 1.2898           # longueur du pan avant, jusqu'a y = 4,21 sous la levre de la planche (accord avec planche_cotes)
# ---- dos d'ane : arc de cercle d'axe x
PIV = np.array([0, -1.24, -120.03]); RA = 119.8; VC, NC = (app(I_PONT, PIV[None])[0][1:]); PENTE = math.degrees(math.atan(.1642))
def th_v(v): return np.degrees(np.arcsin(np.clip((VC - np.asarray(v, float)) / RA, -1, 1))) + PENTE     # angle (0 = vertical, + vers l'arriere) a l'abscisse v
def n_v(v): return np.sqrt(np.maximum(RA ** 2 - (np.asarray(v, float) - VC) ** 2, 0)) + NC              # hauteur de l'arc au-dessus du dessus
V_AV = VC + math.sqrt(RA ** 2 - NC ** 2)             # la ou l'arc rejoint le dessus, a l'avant
LDOS = 31.7; LFENTE = 17.3; TH_F0, TH_F1 = -32.0, 46.58; R_F = 6.5                                       # demi-largeurs du dos et de la fente ; bouts de la fente ; rayon de ses coins arriere
TH_MAX, TH_IDLE, TH_REV = -15.9, 15.0, 38.4
def m_levier(th):
    """repere de la manette : X a droite, Y le long de la tige, Z vers l'arriere, en mm depuis l'axe -> H"""
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th)); return cadre(PIV, EU, (0, c, -s), (0, -s, -c))
# ---- contour du dessus (demi-largeur, v) et joint sous le couvercle
_C = np.array([(100.6, 81.4), (100.6, 40), (100.6, -8), (99.8, -27), (96.4, -45.5), (91.2, -60), (84.9, -71.5), (76.9, -81.4), (67, -88.6), (57.5, -91.7), (50, -92.), (0, -92.)])
_L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_C, axis=0), axis=1))]; _fx, _fv = PchipInterpolator(_L, _C[:, 0]), PchipInterpolator(_L, _C[:, 1]); _d = np.linspace(0, _L[-1], 6001); CD = np.stack([_fx(_d), _fv(_d)], 1)
_t = np.gradient(CD, axis=0); _t /= np.linalg.norm(_t, axis=1)[:, None]; ND = np.stack([-_t[:, 1], _t[:, 0]], 1); ND *= np.sign((ND * (CD - [0, 0])).sum(1).mean()) if False else 1.0
if ND[0, 0] < 0: ND = -ND
R_BORD = 3.0; CI = CD - ND * R_BORD                  # contour rentre du rayon d'arete
_k = CI[:, 1] < 81.0
def bord(v):
    """a l'abscisse v du bord rentre (cote) : demi-largeur rentree, normale sortante (nu, nv)"""
    v = np.asarray(v, float); k_ = CI[:, 0] >= 50.; o = np.argsort(CI[k_][:, 1], kind="stable"); vv, w = CI[k_][o, 1], CI[k_][o, 0]; o = np.nonzero(k_)[0][o]; return np.interp(v, vv, w), np.stack([np.interp(v, vv, ND[o, 0]), np.interp(v, vv, ND[o, 1])], -1)
V_AR = -92. + R_BORD                                 # rangee arriere du dessus
_h = PchipInterpolator([-125, -123.6, -122.8, -121.5, -119.7, -117.7, -115.6, -114.4, -109], [8.8, 8.8, 9.2, 9.2, 7.3, 5.2, 5.0, 5.2, 5.2])
def y_joint(a): a = np.asarray(a, float); return 2.24 + .1642 * (a + 120) - _h(a) / MM            # joint couvercle / caisse
_b = np.array([(-124.4, -6.80), (-123.3, -6.90), (-122.4, -7.11), (-120.6, -7.54), (-118.8, -8.02), (-117.8, -8.27), (-116.8, -8.11), (-114.6, -7.71), (-112.3, -7.32), (-109.4, -6.78)])
def y_bas(a): return np.interp(a, _b[:, 0], _b[:, 1])                                             # bas des joues
# ---- face arriere : plan qui passe par la ligne haute (a = -123.535, y = 1.3) et la ligne basse (a = -124.28, y = -6.7)
A_H, Y_H, A_B, Y_B = -123.594, 1.30, -124.28, -6.60; _p = (A_B - A_H) / (Y_B - Y_H); NR_ = math.hypot(1, _p); Y_SEL = -2.76
def a_face(y): return A_H + _p * (np.asarray(y, float) - Y_H)
M_FACE = cadre((0, Y_SEL, float(a_face(Y_SEL))), EU, np.array([0, 1, _p]) / NR_, np.array([0, _p, -1]) / NR_); I_FACE = np.linalg.inv(M_FACE)
R_SEL, R_BAGUE, R_BOUTON = 53.5, 51.5, 39.9
# ---- volant de profondeur
PV = np.array([0, -.50, -117.50]); R_VOL = 106.0; X_VOL = 88.6; E_VOL = 11.0; FENTE_V = (-95.8, -81.5, -21.9, 27.0)              # fente : u0, u1, v arriere (dessus), v avant (pan avant)
# ---- basculeur d'ailerons ; plume au sol
AIL = (-57.9, -56.1, 34., 17.); GND = (-37.6, 23.5, 23., 25.6)                                       # u, v, largeur, hauteur
# ---- volets : porte en zigzag (u, v)
PORTE = np.array([(66.2, -1.6), (78.6, -1.6), (78.6, -12.8), (75.0, -21.2), (79.6, -22.6), (79.6, -30.6), (72.6, -43.6), (69.6, -45.8), (66.0, -45.0), (65.9, -40.6), (71.6, -29.2), (66.4, -28.6), (65.6, -24.6), (71.9, -11.6), (66.2, -11.0)]); R_PORTE = [2.4, 2.4, 1.6, .6, 2.6, 2.4, 2.5, 2.2, 2.0, 2.2, .5, 1.9, 1.8, .5, 2.0]
U_TIGE = 69.5; V_VOL = dict(UP=-7.0, TO=-24.9, LDG=-41.9); N_AXE_V = -127.0; V_AXE_V = -24.7
CHEMIN_V = [(69.5, -7.0), (72.8, -7.2), (74.7, -9.6), (75.0, -12.2), (71.7, -20.6), (71.3, -23.2), (69.5, -24.9), (72.6, -24.9), (75.1, -27.2), (75.4, -29.6), (70.4, -39.8), (69.5, -41.9)]      # trajet de la tige dans la porte
def ang_volets(p): return math.degrees(math.atan((V_VOL[p] - V_AXE_V) / N_AXE_V))                   # rotation autour de l'axe u : + = vers l'avant ? (calcule dans pieces)
P_POM = np.array(json.load(open(ICI + "pommeau.json")))[:35] if os.path.exists(ICI + "pommeau.json") else None
if __name__ == "__main__":
    print("VC %.2f NC %.2f V_AV %.2f  crete %.1f  PF %s" % (VC, NC, V_AV, RA + NC, PF.round(3))); print("theta au bord arriere", th_v(-91.).round(2), "hauteur", n_v(-91.).round(2)); print("bord", [(v, bord(v)[0].round(1).tolist()) for v in (60, 0, -21.9, -47.6, -64.6, -80, -87)]); print("pan avant, haut :", app(M_AVANT, np.array([[0, L_AVANT, 0]]))[0].round(3)); print("face", M_FACE[:3, 3].round(3))
