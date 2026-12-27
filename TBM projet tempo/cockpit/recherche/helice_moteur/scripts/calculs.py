# Corrige les lignes a colonnes manquantes, ajoute les colonnes calculees, ajuste la loi de couple, ecrit le JSON. Quelques secondes.
import sys, os, json, re
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, D + '/scripts'); sys.argv = [sys.argv[0]] + sys.argv[1:]
import tableaux as T
from bemt import perf
from scipy.optimize import least_squares
F = os.path.abspath(D + '/../../faits/faits_helice_moteur.json')
# --- lignes a trous
raw = {}
for p in T.L[T.i].split(' | '):
    c = [x.strip() for x in p.split(';')]; raw[T.nb(c[0])[0]] = c
for d in T.v1d:
    if d['video_s'] >= 265:
        c = raw[d['video_s']]; r = c[3:]; d.update(itt_c=None, np_affiche=None, huile_psi=None, remarque=None)
        v = []
        for x in r:
            if 'cadran' in x: d['remarque'] = "cadran central passe d'ITT à couple"; continue
            if 'ITT' in x: d['itt_c'] = T.nb(x.replace('ITT', ''))[0]; continue
            v.append((T.nb(x)[0], '~' in x))
        if len(v) == 3: d['itt_c'] = v[0][0]; d['remarque'] = 'itt_c : approché'; v = v[1:]
        d['np_affiche'] = v[0][0]
        if v[0][1]: d['remarque'] = 'np_affiche : approché'
        if len(v) > 1: d['huile_psi'] = v[1][0]
for d in T.v4d:
    if d['itt_c'] is None and d['np_affiche']: d['itt_c'], d['np_affiche'] = d['np_affiche'], None
# --- regime estime, angle
v2 = np.array(T.v2); v3 = np.array(T.v3); vb = np.array(T.v3b); v4n = np.array(T.v4_pales if hasattr(T, 'v4_pales') else T.v4n)
MV = dict(v1=230.9, v4=30.7)                                    # premier mouvement de l'helice : V1 = chrono + 2,9 s comme V4
def np_v2(dt): return float(np.interp(dt, np.r_[0, v2[:, 0] - 125.3], np.r_[0, v2[:, 1]]))
def beta_np(n):
    if n is None: return None
    if n <= 262: return 86.0
    if n >= 960: return 11.0
    t = np.interp(n, v3[:, 1], v3[:, 0]); return float(np.interp(t, vb[:, 0], vb[:, 1]))
for k, S in (('v1', T.v1d), ('v4', T.v4d)):
    for d in S:
        dt = d['video_s'] - MV[k]; a = d['np_affiche']
        if a: d['np_retenu'], d['np_source'] = a, 'M afficheur'
        elif dt <= 0: d['np_retenu'], d['np_source'] = 0.0, 'M image'
        else: d['np_retenu'], d['np_source'] = round(min(np_v2(dt), 259)), 'E reporté de V2'
        b = beta_np(d['np_retenu']); d['calage_deg'] = round(b); d['calage_source'] = 'D+M drapeau' if b == 86 else ('M V3 ±5' if b == 11 else 'E V3 reporté par Np')
# --- theta
TH = np.sqrt((273.15 + 7) / 288.15)
for d in T.v1d + T.v1p: d['ng_corrige_7C'] = round(d['ng_pct'] / TH, 1)
# --- angle pendant la mise en puissance : couple statique (element de pale), + 1,8 deg de recalage sur la butee 19,5
B = np.array([-2, 2, 4, 6, 8, 10, 12, 14, 16.9, 19.5, 23, 26, 29.]); Q1 = np.array([perf(b, 1100, 0.0, 1.255)[0] for b in B]) / 3311 * 100
print('couple statique a 1100 tr/min', dict(zip(B.tolist(), np.round(Q1, 1).tolist())))
tp = np.array([d['video_s'] for d in T.v1p]); npp = np.array([d['np_affiche'] for d in T.v1p])
for j, d in enumerate(T.v1p):
    if d['video_s'] > 580: d['calage_deg'] = {590: 28, 600: 30, 640: 31, 860: 33}.get(int(d['video_s'])); d['calage_source'] = 'E calcul (vitesse supposée)'; continue
    a, b = max(j - 1, 0), min(j + 1, len(tp) - 1); acc = (npp[b] - npp[a]) / (tp[b] - tp[a]) * np.pi / 30; q = d['couple_pct'] - 10 * acc / 3311 * 100
    x = max(q, .3) * (1100 / d['np_affiche']) ** 2; d['couple_helice_pct'] = round(float(q), 1); k = B >= 4; d['calage_deg'] = round(float(np.interp(x, Q1[k], B[k])) + 1.8); d['calage_source'] = 'E calcul ±4' if x > Q1[k][0] else 'E calcul, 6 au plus ; V3 mesure 11 ±5 au ralenti'
for d in T.v1r:
    s = d['video_s']; d['calage_deg'], d['calage_source'] = (19.5, 'D butée petit pas, E sur le moment') if s <= 1758 else (None, 'inconnu : de 19,5 vers le ralenti sol')
T0 = 2234.15
for d in T.v4a:
    t = d['video_s'] - T0; d['t_coupure_s'] = round(t, 2); s = d['video_s']
    d['np_retenu'] = d['np_affiche'] if s < 2236.4 else round(float(np.interp(s, v4n[:, 0], v4n[:, 1]))); d['np_source'] = 'M afficheur (retard 0,3 s)' if s < 2236.4 else 'M pales'
    if s > 2245: d['np_retenu'] = 63
    d['calage_deg'] = round(float(np.interp(t, [0.6, 3.3], [11, 86.1]))); d['calage_source'] = 'E rampe 0,6 à 3,3 s'
# --- loi de couple f(Ng corrige) x g(Np)
pts = []
def add(ng, n, q, w, ou, tc=7.0):
    pts.append((ng / np.sqrt((273.15 + tc) / 288.15), n, q, w, ou))
for d in T.v1d:
    if d['video_s'] >= 244: add(d['ng_pct'], d['np_retenu'], d['couple_pct'], 1.0, 'démarrage')
for ng, n, q in ((71.8, 1545, 6), (70.1, 1500, 5), (62.8, 1245, 3), (60.5, 1235, 2), (57.9, 1110, 3)): add(ng, n, q, 1.0, 'roulage')
for d in T.v1p:
    if d['video_s'] <= 640 and d['video_s'] not in (567.0,): add(d['ng_pct'], d['np_affiche'], d['couple_pct'], 1.5 if d['video_s'] >= 567.5 else .7, 'mise en puissance')
for ng, n, q in ((83.8, 1920, 16), (85.3, 1925, 24), (84.6, 1925, 19), (83.5, 1925, 15), (84.0, 1925, 20)): add(ng, n, q, .7, 'approche (température inconnue)', 12.0)
P = np.array([p[:4] for p in pts], float)
XF = np.array([42, 58.6, 71, 80.6, 84.9, 88.9, 91.9, 94.4, 96.8]); XG = np.array([370, 475, 615, 780, 1010, 1200, 1480, 1800, 1925])      # interpolation droite, comme dans le simulateur ; 0:0 en tete de f, g constant sous 370
def mod(v, ng, n): return np.interp(ng, np.r_[0, XF], np.r_[0, np.exp(v[:len(XF)])]) * np.interp(n, XG, np.r_[np.exp(v[len(XF):]), 1])
v0 = np.r_[np.log([.007, .017, .028, .08, .16, .40, .59, .80, 1]), np.log([14, 10.6, 8.2, 4.7, 2.35, 1.8, 1.7, 1.15])]
def res(v):
    q = 100 * mod(v, P[:, 0], P[:, 1]); return np.r_[(q - P[:, 2]) / np.sqrt(.6 ** 2 + (.05 * P[:, 2]) ** 2) * np.sqrt(P[:, 3]), .10 * (v - v0), np.maximum(0, -np.diff(v[:len(XF)])) * 5, np.maximum(0, np.diff(np.r_[v[len(XF):], 0])) * 5]
S = least_squares(res, v0); v = S.x; q = 100 * mod(v, P[:, 0], P[:, 1]); e = q - P[:, 2]
f = np.exp(v[:len(XF)]); g = np.r_[np.exp(v[len(XF):]), 1]
print('points ajustés', len(P)); print('f', dict(zip(XF.tolist(), np.round(f, 4).tolist()))); print('g', dict(zip(XG.tolist(), np.round(g, 2).tolist())))
for ng, n, r in ((22.8, 137, 2), (30.8, 180, 4), (40.9, 240, 8), (47.9, 270, 13), (58.6, 370, 24), (58.6, 780, 8), (58.6, 1100, 3), (71.0, 1450, 5.5), (71.0, 1925, 0), (80.6, 1925, 8), (84.9, 1925, 16), (88.9, 1925, 40), (94.4, 1930, 80), (96.8, 1925, 100)): print('   controle Ngc %.1f Np %d : loi %.1f, releve %s' % (ng, n, 100 * mod(v, ng, n), r))
hi = P[:, 2] >= 40; print('ecart moyen quadratique : tous %.1f, couple>=40 %.1f, couple<40 %.1f ; max %.1f' % (np.sqrt((e ** 2).mean()), np.sqrt((e[hi] ** 2).mean()), np.sqrt((e[~hi] ** 2).mean()), abs(e).max()))
for p, a in zip(pts, q):
    if abs(a - p[2]) > 3: print('  ecart > 3 :', [round(x, 1) if isinstance(x, float) else x for x in p], round(a, 1))
act = lambda n: float(np.interp(n, [0, 66, 100, 110], [0, 5, 100, 110]))
print('actuel contre reel (Ng indique, corrige, actuel, reel)'); 
for ng, r in ((58.0, 3), (70, 5), (79.5, 8), (83.5, 15), (85.3, 24), (87.7, 40), (88.8, 45), (90.6, 59), (91.3, 66), (92.3, 74), (93.1, 80), (95.5, 100)): print('  %.1f %.1f %.0f %.0f' % (ng, ng / TH, act(ng / TH), r))
print('manette -> Ng corrige actuel', [(m, round(58.5 + .415 * m, 1), round(act(58.5 + .415 * m))) for m in (0, 18, 28, 45, 61, 87, 100)])
if __name__ == '__main__' and 'json' in sys.argv:
    J = dict(titre='TBM 960 : hélice et moteur, tableaux relevés et réglages proposés', date='2026-12-23',
        legende=dict(D='document officiel', M='mesuré sur vidéo', E='estimé', null='non lu ou non affiché', vitesse_ng='pour cent de 37 468 tr/min', ng_corrige_7C='Ng / racine(T/288,15), air supposé à 7 °C (ITT avant démarrage)', calage='degrés à la station 30 in'),
        sources=dict(V1='https://www.youtube.com/watch?v=Gt0LAkOTWjw', V2='https://www.youtube.com/watch?v=r_LIsSvm-tE', V3='https://www.youtube.com/watch?v=uPAzKxq-JRY', V4='https://www.youtube.com/watch?v=R0ANsPfTNiI', V5='https://www.youtube.com/watch?v=V0XP2xJzegQ',
            EASA_moteur='https://www.easa.europa.eu/en/downloads/7787/en', EASA_helice='https://www.easa.europa.eu/en/downloads/22165/en', AOPA='https://www.aopa.org/news-and-media/all-news/2022/june/pilot/tbm-960-takes-off', TBM='https://tbm.aero/page/tbm960',
            SDK_engines='https://docs.flightsimulator.com/msfs2024/retail/content-configuration/cfg-files/engines.cfg/', SDK_variables='https://docs.flightsimulator.com/msfs2024/retail/programming-apis/simvars/aircraft-simvars/aircraft-engine-variables/'),
        precision=dict(temps_s=0.1, ng_pct=0.3, itt_c=1, np_affiche=5, huile_psi=1, calage_v3_deg=5, np_v3=1, np_v2='2 %'),
        demarrage_froid_V1=dict(t0_video_s=228.0, premier_mouvement_helice_video_s=230.9, points=T.v1d), demarrage_chaud_V4=dict(t0_video_s=27.75, premier_mouvement_helice_video_s=30.7, points=T.v4d),
        regime_demarrage_V2=[dict(t_depuis_premier_mouvement_s=round(a - 125.3, 2), np=b) for a, b in T.v2], regime_demarrage_V3=[dict(t_depuis_premier_mouvement_s=a, np=b) for a, b in T.v3],
        calage_sortie_drapeau_V3=[dict(t_depuis_premier_mouvement_s=a, t_depuis_coupure_demarreur_s=round(a - 25, 1), calage_deg=b, np=float(np.interp(a, v3[:, 0], v3[:, 1]))) for a, b in T.v3b],
        mise_en_puissance_V1=T.v1p, manette_V1=[dict(video_s=a, manette_pct=b) for a, b in ((560, 0), (562, 18), (564, 28), (566, 42), (568, 47), (570, 61), (572, 87), (577, 100))],
        reduction_atterrissage_V1=T.v1r, arret_V4=dict(t0_video_s=T0, points=T.v4a), arret_regime_pales_V4=[dict(t_coupure_s=round(a - T0, 2), np=b) for a, b in T.v4n], arret_drapeau_V3=[dict(video_s=a, t_coupure_s=round(a - 337.48 + 7.35, 1), np=b) for a, b in T.v3a],
        couple_au_ralenti_selon_np_V1=[dict(np=a, couple_pct=b) for a, b in ((370, 24), (380, 23), (395, 22), (410, 21), (430, 20), (475, 18), (525, 17), (615, 14), (780, 8), (1010, 4), (1100, 3))],
        loi_couple_ajustee=dict(note='E : couple % = 100 f(Ng corrigé) x g(Np)', f=[[float(a), round(float(b), 4)] for a, b in zip(XF, f)], g=[[float(a), round(float(b), 2)] for a, b in zip(XG, g)], ecart_quadratique_pct=round(float(np.sqrt((e ** 2).mean())), 1), nombre_de_points=len(P), points=[[round(float(a), 1), float(b), float(c), o] for (a, b, c, _, o) in pts]))
    json.dump(J, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); K = json.load(open(F, encoding='utf-8')); print('JSON relu', os.path.getsize(F), {a: (len(b) if isinstance(b, list) else len(b.get('points', b))) for a, b in K.items() if isinstance(b, (list, dict))})
