# Ecrit faits_helice_moteur.md a partir du JSON (tableaux) et de engines.cfg (valeurs actuelles, lecture seule). Relancer calculs.py json avant.
import json, os, re
import numpy as np
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FA = os.path.abspath(D + '/../../faits')
J = json.load(open(FA + '/faits_helice_moteur.json', encoding='utf-8'))
P = 'H:/TBM 980/TBM 960/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config/engines.cfg'
CFG = {}
for i, l in enumerate(open(P, encoding='utf-8', errors='replace').read().split('\n'), 1):
    m = re.match(r'^\s*([A-Za-z_][\w.]*)\s*=\s*([^;]*)', l)
    if m: CFG[m[1]] = (i, m[2].strip())
def cv(k): return '`%s=%s` (%s)' % (k, act(k), lig(k))
def act(k): return CFG[k][1] if k in CFG else 'absente'
def lig(k): return 'l. %d' % CFG[k][0] if k in CFG else '—'
def fr(x, n=None):
    if x is None: return '–'
    s = ('%.*f' % (n, x)) if n is not None else ('%g' % x); return s.replace('.', ',')
def tab(t, L): return '\n'.join(['| ' + ' | '.join(t) + ' |', '|' + '---|' * len(t)] + ['| ' + ' | '.join(str(c) for c in l) + ' |' for l in L])

# ---------------------------------------------------------------- tables proposees
F1 = [(0, 0), (42, .0012), (58.6, .0041), (71, .019), (80.6, .08), (84.9, .183), (88.9, .39), (91.9, .595), (94.4, .805), (96.8, 1.01)]
F2 = [(0, 0), (42, .0012), (58.6, .0041), (71, .019), (80.6, .08), (84.9, .183), (88.9, .39), (91.9, .595), (96.8, 1.01), (115.7, 2.43)]
G = [(370, 56.5), (475, 43.1), (615, 34.3), (780, 19.2), (1010, 10.2), (1200, 4.36), (1480, 2.45), (1800, 1.15), (1925, 1), (2100, .92)]
H = [(0, 0), (.08, .01), (.13, .20), (.145, .31), (.17, .41), (.19, .49), (.21, .585), (.24, .68), (.275, .77), (.304, .84), (.37, .886), (.453, .92), (.579, .96), (.955, .99), (1, 1)]
def cfg(t): return ', '.join('%g:%g' % p for p in t)
LEV = [0, .08, .16, .24, .40, .60, .80, 1.0]
def inv(F, y): a = np.array(F); return float(np.interp(y, a[:, 1], a[:, 0]))
row1 = [87] + [71] + [round(inv(F1, m), 1) for m in LEV[1:]]
T3 = '-2000, 45000 : 0, 0.8 : -0.25, ' + ', '.join('%g' % m for m in LEV) + ' :: ' + ' : '.join([', '.join('%g' % x for x in row1)] * 4)
def isa(ft):
    h = ft * .3048; T = 288.15 - .0065 * h; p = (T / 288.15) ** 5.2559; return p / (T / 288.15), T / 288.15
ALT = [0, 10000, 20000, 27000, 31000]; RA = []
for a in ALT:
    s, th = isa(a); RA.append((a, s, th, [87] + [71] + [round(inv(F2, m / s), 1) for m in LEV[1:]]))
RB = [(-2000, RA[0][3])] + [(r[0], r[3]) for r in RA] + [(45000, RA[-1][3])]      # lignes de garde : la table n'extrapole pas
T3b = ', '.join(str(a) for a, _ in RB) + ' : 0, 0.8 : -0.25, ' + ', '.join('%g' % m for m in LEV) + ' :: ' + ' : '.join(', '.join('%g' % x for x in q) for _, q in RB for _k in (0, 1))
TD = '0, 1, 2 : -0.25, 0, 0.12, 1 :: 0, -12.4, 0, 0 : 0, -12.4, 0, 0 : 0, 0, 0, 0'
def loi(ng, n): a, b = np.array(F1), np.array(G); return min(100., 100 * float(np.interp(ng, a[:, 0], a[:, 1])) * float(np.interp(n, b[:, 0], b[:, 1])))
def vieux(ng): return float(np.interp(ng, [0, 66, 100, 110], [0, 5, 100, 110]))

# ---------------------------------------------------------------- tableaux de mesures
EV = {228.0: 'STARTER sur ON, le chrono part (±0,3 s)', 229.0: '229,2 s la tension tombe à 15–18 V ; 229,4 s MAIN GEN et STARTER', 231.0: "premier mouvement de l'hélice (chrono 2,9 ±0,3 s, vu sur V4)", 232.5: 'IGNITION s’allume (Ng 9,3 à 10,4)', 239.0: '**allumage** (chrono 10,5 s, Ng 14,8)', 250.0: "pic d'ITT, 639 °C", 260.5: '**démarreur coupé** (Ng 47) ; MAIN GEN s’éteint ; l’hélice quitte le drapeau', 265.0: 'IGNITION et AUX BP ON s’éteignent ; Ng au ralenti', 274.0: 'Np affiché approché', 283.0: "l'hélice est au petit pas", 300.0: 'ralenti sol établi'}
L = []
for d in J['demarrage_froid_V1']['points']:
    v = d['video_s']
    if not (v == int(v) or v in (230.5, 232.5, 260.5)): continue
    np_ = fr(d['np_retenu']) + ('' if d['np_source'].startswith('M a') else (' ²' if d['np_retenu'] else ''))
    b = d['calage_deg']; bs = '86 ᵈ' if b == 86 else ('11 ᵐ' if d['calage_source'].startswith('M') else '%d ³' % b)
    itt = fr(d['itt_c']) + (' ~' if d['remarque'] and 'itt_c : approché' in d['remarque'] else '')
    L.append([fr(v - 228), fr(v), np_, fr(d['ng_pct'], 1) + (' ?' if d['remarque'] and 'douteux' in d['remarque'] else ''), fr(d['couple_pct']), itt, fr(d['huile_psi']), bs, EV.get(v, '')])
T_DEM = tab(['Chrono (s)', 'V1 (s)', 'Np (tr/min)', 'Ng (%)', 'Couple (%)', 'ITT (°C)', 'Huile (psi)', 'Angle (°)', 'Événement'], L)
EV4 = {31.0: "premier mouvement de l'hélice (30,6 à 30,8 s)", 38.0: '**allumage** (37,5 s, Ng 16,5 à 17)', 52.0: "pic d'ITT, 666 °C", 58.0: '**démarreur coupé** (Ng 46,5 à 47)', 59.0: "bosse d'ITT, +31 °C"}
L = []
for d in J['demarrage_chaud_V4']['points']:
    v = d['video_s']
    if v != int(v) and v != 29.5: continue
    np_ = fr(d['np_retenu']) + ('' if d['np_source'].startswith('M a') else (' ²' if d['np_retenu'] else ''))
    b = d['calage_deg']; L.append([fr(round(v - 27.75, 1)), fr(v), np_, fr(d['ng_pct'], 1), fr(d['couple_pct']), fr(d['itt_c']), fr(d['huile_psi']), '86 ᵈ' if b == 86 else '%d ³' % b, EV4.get(v, '')])
T_CHA = tab(['Chrono (s)', 'V4 (s)', 'Np', 'Ng', 'Couple', 'ITT', 'Huile', 'Angle', 'Événement'], L)
mx = [m['video_s'] for m in J['manette_V1']]; my = [m['manette_pct'] for m in J['manette_V1']]
EVP = {561.0: 'la manette commence à avancer', 565.0: 'étiquette P2.5 HI', 567.0: 'dépassement : 1 950 tr/min', 577.0: 'manette en butée avant', 640.0: 'montée initiale', 860.0: 'montée'}
L = [[fr(d['video_s'] - 561), fr(d['video_s']), '%d' % round(np.interp(d['video_s'], mx, my)) if d['video_s'] <= 600 else '100', fr(d['np_affiche']), fr(d['ng_pct'], 1), fr(d['ng_corrige_7C'], 1), fr(d['couple_pct']), fr(d['itt_c']), fr(d['calage_deg']), EVP.get(d['video_s'], '')] for d in J['mise_en_puissance_V1']]
T_PUI = tab(['t (s)', 'V1 (s)', 'Manette (%) ±8', 'Np', 'Ng lu', 'Ng corrigé [E]', 'Couple', 'ITT', 'Angle [E] ±4', 'Événement'], L)
EVR = {1740.0: 'réduction, arrondi', 1743.0: '**ralenti vol** : Ng 70,0', 1759.0: '**toucher** : le ralenti bascule tout seul', 1760.0: '**ralenti sol**, 1,5 à 2 s après le toucher'}
L = [[fr(d['video_s'] - 1740), fr(d['video_s']), fr(d['np_affiche']), fr(d['ng_pct'], 1), fr(d['couple_pct']), fr(d['itt_c']), '19,5 (butée)' if d['calage_deg'] else 'non mesuré', EVR.get(d['video_s'], '')] for d in J['reduction_atterrissage_V1']]
T_RED = tab(['t (s)', 'V1 (s)', 'Np', 'Ng', 'Couple', 'ITT', 'Angle [E]', 'Événement'], L)
EVA = {2234.0: 'ENGINE MODE OFF à 2 234,15 s (étiquette SHUTDOWN) ; 2 min de refroidissement avant', 2234.5: 'message rouge, sans doute PRESSU OFF [E]', 2235.0: "l'hélice part vers le drapeau (Ng ≈ 50)", 2236.0: 'pointe de couple : 16 à 18 %', 2237.5: 'drapeau atteint [E]', 2240.0: 'VACUUM LOW', 2242.0: 'INERT SEP ON s’éteint'}
L = []
for d in J['arret_V4']['points']:
    v = d['video_s']
    if v > 2238 and v != int(v): continue
    if v in (2234.25,): continue
    L.append([fr(d['t_coupure_s'], 1), 'V4 ' + fr(v), fr(d['np_retenu']) + (' ᵖ' if d['np_source'] == 'M pales' else ''), fr(d['ng_pct'], 1), fr(d['couple_pct']), fr(d['itt_c']), fr(d['huile_psi']), fr(d['calage_deg']), EVA.get(v, '')])
for k, d in enumerate(J['arret_drapeau_V3']):
    if d['t_coupure_s'] > 11 and (k % 3 == 1 or k == len(J['arret_drapeau_V3']) - 1):
        L.append([fr(d['t_coupure_s'], 1), 'V3 ' + fr(d['video_s']), fr(d['np']) + ' ᵖ', '–', '–', '–', '–', '86', 'plus de disque : pales séparées' if 24 < d['t_coupure_s'] < 26.5 else ('presque arrêtée ; arrêt complet à 40–41 s' if k == len(J['arret_drapeau_V3']) - 1 else '')])
T_ARR = tab(['t après coupure (s)', 'Source', 'Np', 'Ng', 'Couple', 'ITT', 'Huile', 'Angle [E]', 'Événement'], L)
L = [[fr(d['t_depuis_coupure_demarreur_s']), fr(d['np']), fr(d['calage_deg'])] for d in J['calage_sortie_drapeau_V3']]
T_CAL = tab(['t après coupure du démarreur (s)', 'Np', 'Angle ±5°'], L)
C2 = [(58.0, 1110, 3, 'ralenti sol stabilisé, 540 s', 1), (57.8, 370, 24, 'sortie du drapeau, 265 s', 1), (57.8, 615, 14, 'sortie du drapeau, 278 s', 1), (70.0, 1465, 5, 'arrondi stabilisé, 1 750 s ; hors ajustement', 0), (79.5, 1925, 8, 'descente, 1 385 s ; hors ajustement', 0), (83.5, 1925, 15, 'approche, 1 728 s', 0), (87.7, 1930, 40, 'mise en puissance, 567,5 s', 1), (88.8, 1940, 45, 'mise en puissance, 568 s', 1), (90.6, 1940, 59, 'mise en puissance, 568,5 s', 1), (91.3, 1930, 66, 'mise en puissance, 570 s', 1), (93.1, 1930, 80, 'mise en puissance, 572 s', 1), (95.5, 1925, 100, 'plein avant stabilisé, 577 s', 1)]
TH = float(np.sqrt(280.15 / 288.15))
T_COU = tab(['Moment sur V1', 'Ng lu (%)', 'Ng corrigé', 'Np', 'Couple réel [M]', 'Notre table actuelle', 'Tables proposées'], [[o, fr(a, 1), ('' if k else '~ ') + fr(a / TH, 1), b, fr(c), fr(round(vieux(a / TH))), fr(round(loi(a / TH, b)))] for a, b, c, o, k in C2])
J['cibles_couple'] = [dict(moment=o, temperature_connue=bool(k), ng_lu=a, ng_corrige=round(a / TH, 1), np=b, couple_reel=c, couple_table_actuelle=round(vieux(a / TH)), couple_tables_proposees=round(loi(a / TH, b))) for a, b, c, o, k in C2]

# ---------------------------------------------------------------- reglages, une seule liste pour le .md et le .json
E = 'engines.cfg'; REG = []
def r(et, fi, k, dep, cib, tol, mq, a=None): REG.append(dict(etape=et, fichier=fi, ligne=lig(k) if fi == E else None, cle=k, actuel=act(k) if a is None else a, depart=dep, cible=cib, tolerance=tol, marque=mq))
r('1', E, 'starter_N1_max_pct', '16', 'Ng 14,8 % au chrono 10 s, sans carburant', '±1', 'M V1 15,2 ; V4 17')
r('1', E, 'starter_N1_rate', '0.37', 'Ng 7 % au chrono 3 s, 12,5 % à 6 s', '±1,5', 'E : constante mesurée 2,5 à 3 s')
r('1', E, 'min_n1_for_starter_cutoff', '46.5', 'STARTER s’éteint à Ng 46–47, chrono 30–33 s', '±1 %', 'M V1, V4')
r('1', E, 'n1_start_combustion_max_rate', '1.5', 'Ng de 14,8 à 47 % en 22 s ; 58 % au chrono 37 s', '±3 s', 'E')
r('1', E, 'min_n1_for_combustion', '8 (inchangé) ; corriger le commentaire', 'c’est le Ng qui ENTRETIENT la flamme sans démarreur, pas le seuil d’allumage', '—', 'D SDK')
r('1', E, 'itt_tc', '0.4', 'ITT 350 à 420 °C trois secondes après l’allumage', '±40 °C', 'E')
r('1', E, 'itt_maxcorrection', '350', 'montée jusqu’à 180 °C/s (326 R/s) ; pic 640–665 °C, jamais 850', '±30 °C', 'M V4')
r('1', E, 'N1_to_oil_pressure_table', cfg(H), '48 psi à Ng 17,7 ; 103 à 30,4 ; 113 à 45 ; 118 au ralenti ; 122 à pleine puissance', '±6 psi', 'M V1 montée et V4 descente, moyenne')
r('1', 'flight_model.cfg', 'Trigger.1 DemarrageAuto', 'retirer OpenValve.Coupure', '—', '—', 'D SDK', 'ouvre la vanne Coupure tout de suite')
r('1', 'flight_model.cfg', 'Trigger.3 AllumageAuto', 'Name:AllumageAuto #Condition:Autostart_Enabled #DelayTrue:9.5 #EffectTrue:OpenValve.Coupure', 'ITT décolle au chrono 9,5–10,5 s', '±1 s', 'D SDK pour DelayTrue, E pour l’effet', 'absent')
r('2', E, 'n1_to_shaft_torque_table', cfg(F1), 'tableau 2.3, colonne « réel »', '±3 % de couple', 'M V1, ajusté')
r('2', E, 'RPM_on_TP_torque_table', cfg(G), 'à Ng 58 : 24 % à 370 tr/min, 14 % à 615, 3 % à 1 100', '±2 %', 'M V1, ajusté ; dernier point E')
r('2', E, 'corrected_commanded_Ne_table', T3, 'couple = position de la manette, de 8 à 100 %', '±5 %', 'M V1 (45→45, 61→67, 100→100)')
r('2', E, 'delta_commanded_Ne_table', TD, 'ralenti sol 58,0 lu, ralenti vol 70,0 lu (à 7 °C)', '±0,7 %', 'M V1 ; unité du premier argument à essayer')
r('2', E, 'delta_commanded_Ne_control', '0', 'premier argument = levier de condition', '—', 'D SDK')
r('2', E, 'DisableMixtureControls', '1, section [DISABLED_CONTROLS]', 'le levier de condition répond', '—', 'D SDK')
r('2', 'TBM960_HELICE.xml', 'K:CONDITION_LEVER_1_SET', '1 au sol (même moteur coupé), 2 en vol ; 0 seulement sur ordre d’arrêt', '70,0 → 58,8 en 1,5 à 2 s après le toucher', '±1 s', 'M V1', 'absent')
r('3', E, 'beta_forced_prop_pitch_rate', '0', 'l’angle écrit est pris tout de suite', '—', 'D SDK')
r('3', 'TBM960_HELICE.xml', 'composant HELICE_DRAPEAU', 'voir 4.4', '86,1° au repos ; sortie en 16–17 s dès Ng 46,5 ; entrée en 2,5–3 s à la coupure', '±2 s ; ±0,5 s', 'M V3, V4', 'absent')
r('3', E, 'propeller_moi', '13', 'hélice en drapeau : 10 s après le premier mouvement, Np 75 (V2) à 116 tr/min (V3) ; 259 à la coupure du démarreur (25 s sur V3) ; hélice arrêtée 40–41 s après l’arrêt moteur', '±15 % ; ±4 s', 'E : 11 à 15 tirés des mesures ; cibles M V2, V3')
r('3', 'attached_objects.cfg', 'always_execute_model_behavior, section 0', '1', 'la logique tourne même hélice cachée', '—', 'D SDK', 'absent (0)')
r('4', E, 'minimum_on_ground_beta', '8, puis régler', 'Np 1 117 tr/min au ralenti sol, couple 3 %', '±20 tr/min', 'M V3 ; angle réel 11 ±5')
r('4', E, 'prop_mod_aspect_ratio', '3.6', 'quatre pales simulées avec la surface de cinq', 'à juger au régime et à la poussée', 'E')
r('4', E, 'prop_rpm_limiter_ff_governor_max_rpm', '1900', 'Np 1 900 au plus en inversion', '±20', 'D PIM 7.6.26')
r('4', E, 'prop_rpm_limiter_ff_governor_pid', '200, 50, 0.2', 'pas d’oscillation', '—', 'E')
r('4', E, 'prop_rpm_limiter_ff_governor_active_below_throttle_pos', '0', 'agit manette à IDLE et en arrière seulement', '—', 'D SDK')
r('5', 'TBM960_HELICE.xml', 'L:TBM960_GND_FEATHER', 'au sol ≥ 5 s, moteur tournant, IDLE ≥ 5 s ; annulé dès que la manette quitte IDLE', 'Np 360–380 tr/min, couple 23–24 %', 'Np < 400', 'D PIM 7.6.26 et 4.3.7 ; valeurs E', 'absent')
r('5', 'TBM960_CAPOT.xml', 'condition d’ouverture des capots', 'ajouter (A:PROP RPM:1, rpm) 1 &lt;', 'capots fermés tant que l’hélice tourne', '—', 'E sécurité', 'au sol et sans combustion')
r('6', 'TBM960_CAPOT.xml', 'ASOBO_ET_FX_EXHAUST_HEAT (deux fois)', 'un nœud vide par échappement, voir 4.7', 'voile de chaleur dès l’allumage, aucune fumée', '—', 'M V3', 'absent')
r('6', 'TBM960_TRAIN.xml', 'ASOBO_ET_FX_LANDING_REVERSEENGINE_DUST', 'FX_NODE : un nœud vide au sol, sous l’hélice ; FX_CODE : (A:PROP BETA:1, degrees) 0 &lt; (A:PROP RPM:1, rpm) 1200 &gt; and (A:SIM ON GROUND, Bool) and', 'poussière en inversion sur sol meuble', '—', 'E', 'absent')
r('7', 'sound/sound.xml', 'EngineSoundPresets', 'Starter, CombustionStart, Combustion, JetWhine, Propeller, Shutdown', 'voir 1.10', '—', 'D SDK', 'absent')
J['reglages_dans_l_ordre'] = REG; J['tables_proposees'] = dict(couple_selon_ng_corrige=F1, facteur_selon_np=G, huile=H, manette_vers_ng_corrige=[[-.25, 87], [0, 71]] + [[m, x] for m, x in zip(LEV[1:], row1[2:])], version_altitude=dict(couple_selon_ng_corrige=F2, densite=[[.000225, .0947], [.002377, 1], [.0026, 1.0938]], lignes=[dict(altitude_ft=a, ng_corrige=x[1:], ng_lu_isa_plein_gaz=round(x[-1] * th ** .5, 1)) for a, s, th, x in RA]))
def reg(et): return tab(['Fichier', 'Clé', 'Ligne', 'Actuel', 'Valeur de départ', 'Cible à mesurer', 'Tolérance', 'Marque'], [[x['fichier'], '`%s`' % x['cle'] if not x['cle'].startswith(('composant', 'condition')) else x['cle'], x['ligne'] or '—', ('`%s`' % x['actuel']) if x['fichier'] == E and x['actuel'] != 'absente' else x['actuel'], ('`%s`' % x['depart']) if len(x['depart']) > 40 and ':' in x['depart'] and x['fichier'] != 'TBM960_HELICE.xml' and 'voir' not in x['depart'] else x['depart'], x['cible'], x['tolerance'], x['marque']] for x in REG if x['etape'] == et])
T_ALT = tab(['Altitude (ft)', 'Densité relative', 'Ng corrigé, manette 40 %', 'Ng corrigé, plein avant', 'Ng lu, plein avant, air standard'], [[a, fr(s, 3), fr(x[4 + 1]), fr(x[-1]), fr(round(x[-1] * th ** .5, 1))] for a, s, th, x in RA])
M = open(D + '/scripts/modele.md', encoding='utf-8').read()
def lire(titre):      # premier tableau du modele apres ce titre, en liste de dictionnaires
    assert M.count(titre) == 1, titre
    B = []
    for l in M[M.index(titre):].split('\n')[1:]:
        if l.startswith('|'): B.append([c.strip() for c in l.strip().strip('|').split('|')])
        elif B: break
    def nb(c):
        x = re.sub(r'\s', '', c).replace('−', '-').replace(',', '.')
        return float(x) if re.fullmatch(r'-?\d+(\.\d+)?', x) else c
    return [dict(zip(B[0], map(nb, l))) for l in B[2:]]
J['roulage_et_vol_V1'] = lire('**Roulage et vol** [M] V1'); J['angles_par_phase'] = lire('### 1.8 Angle de pale'); J['sons_dB_relatifs_V3'] = lire('### 1.10 Ce qu')
json.dump(J, open(FA + '/faits_helice_moteur.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
NP = J['loi_couple_ajustee']['points']; ec = [loi(a, b) - c for a, b, c, o in NP]; V0 = dict(N_PTS=str(len(NP)), ECART=fr(float(np.sqrt(np.mean(np.square(ec)))), 1), PIRE=fr(float(np.abs(ec).max()), 1)); print('loi arrondie', V0)
M = open(D + '/scripts/modele.md', encoding='utf-8').read()
V = dict(**V0, T_DEM=T_DEM, T_CHA=T_CHA, T_PUI=T_PUI, T_RED=T_RED, T_ARR=T_ARR, T_CAL=T_CAL, T_COU=T_COU, T_ALT=T_ALT, R1=reg('1'), R2=reg('2'), R3=reg('3'), R4=reg('4'), R5=reg('5'), R6=reg('6'), R7=reg('7'), F2=cfg(F2), T3B=T3b)
for k in re.findall(r'\{\{(\w+)\}\}', M): M = M.replace('{{%s}}' % k, V[k])
for k in set(re.findall(r'\[\[(\w+)\]\]', M)): M = M.replace('[[%s]]' % k, cv(k))
open(FA + '/faits_helice_moteur.md', 'w', encoding='utf-8', newline='\n').write(M)
K = json.load(open(FA + '/faits_helice_moteur.json', encoding='utf-8'))
print('md', len(M), 'octets json', os.path.getsize(FA + '/faits_helice_moteur.json'), 'reglages', len(REG)); print('lignes md', {k: v.count('\n') - 1 for k, v in V.items() if k.startswith('T_')}); print('row1', row1); print('T3', T3[:200]); print(T_ALT); print(T_COU)
