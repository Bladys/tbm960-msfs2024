# -*- coding: utf-8 -*-
"""Sons du moteur et de l'hélice du TBM 960 tirés des 20 pistes FTSiM+ : wav, puis sound.xml des « sons du 930 » avec ces seules entrées remplacées.

    venv/Scripts/python.exe -X utf8 sons_ftsim_2612/src/fabrique.py [pales=0]     (pales=0 : raies des pistes laissées à trois pales, sortie_trois_pales)

Rien d'autre n'est touché : alarmes, voix, clics, vent, sol, portes, vibrations sont repris au caractère près."""
import os, re, sys, shutil, wave, xml.dom.minidom
import numpy as np
import matiere as Q
from matiere import *
from suit_ng import suivre
from commun import sonie_boucle, sonie_momentanee_max, ecrire_wav, db
from outils_sons import adoucir
import faire_sons as F
from faire_sons import AVANT, DEMARREUR, DROITE, FLAMME, GAUCHE, LANCEE, M, MANETTE, NG, NP, PERMANENT, PREREGLAGE, TOUJOURS, VARIABLE, couple, fondu, loin, rapport, son
if "pales=0" in sys.argv: Q.PALES = 0
T = os.path.abspath(os.path.join(ICI, "..", "..")); NOM = "sortie" if Q.PALES else "sortie_trois_pales"; SORTIE = os.path.join(ICI, "..", NOM); JEU = F.JEU; PR = "Rays_TBM960_Nez/presets/Rays/TBM960_Sons930/sound"
AV = T + "/refonte/avion/projet/paquet/PackageSources/SimObjects/Airplanes/"; FI = T + "/cockpit_d/integration/final/"
BASES = {"pose_source": AV + PR, "pose_integration": FI + "projet/paquet/PackageSources/SimObjects/Airplanes/" + PR}
NG_JEU = np.array([(0, 16.5), (2.2, 20.9), (4.2, 24.9), (10.2, 36.9), (16.2, 49.), (18.2, 53.), (20.2, 56.3), (22.2, 59.1), (24.2, 58.4), (25, 58.6), (60, 58.6)])      # après l'allumage [relevé du jeu fadec_K5son_depart.csv]
NG_ARRET = np.array([(0, 58.3), (14, 3.)])                                                                                                                           # après la coupure, 4 % par seconde [même relevé]
UNE = {"_g": 0, "_d": 1}; W = {}; TETE = int(.12 * FE)            # le jeu saute le premier dixième d'un son unique
n_ = lambda s: int(round(s * FE)); ramp = lambda n: np.sin(np.linspace(0, np.pi / 2, n)) ** 2
def cale(x):
    """Départ de boucle commun aux deux voies, là où le son est le plus calme."""
    m = (x ** 2).sum(1); c = np.convolve(np.concatenate([m[-441:], m, m[:441]]), np.ones(883), "valid"); return np.roll(x, -int(c.argmin()), axis=0)
def egalise(x, part, fen=1.2):
    """Réduit l'ondulation lente du niveau d'une boucle."""
    m = (x ** 2).sum(1); k = n_(fen); w = np.hanning(k); e = np.fft.irfft(np.fft.rfft(m) * np.conj(np.fft.rfft(np.roll(np.concatenate([w / w.sum(), np.zeros(len(m) - k)]), -k // 2))), len(m)); return x * ((e.mean() / np.maximum(e, 1e-9)) ** (part / 2))[:, None]
def deux(num, vers, B, K, nom, vue, sif=None, lisse=0., un=False):
    """Boucle -> wav des raies et wav du reste (ou un seul). Rend le régime et le nom des fichiers."""
    x = boucle(*num); x = egalise(x, lisse) if lisse else x; f0 = f0_de(x, vers); H, R, vus = separe(x, f0, K); h = cinq_pales(H, len(x), f0, B, K); r = np.fft.irfft(R, len(x), axis=0)
    h, r = filtre(h, 25), filtre(r, 25)
    if nom == "e_mid": h = h * 10 ** (-5 / 20)            # sous charge, ses raies battraient avec celles de la pleine puissance
    if sif: r = creuse(r, sif, .035 * sif)
    if un: y = cale(h + r); L = {nom: y}
    else: c = cale(np.hstack([h, r])); L = {nom + "_p": c[:, :2], nom + "_s": c[:, 2:]}
    for a, y in L.items():
        if vue == "ext": W[a] = y.mean(1)
        else: W[a + "_g"], W[a + "_d"] = y[:, 0], y[:, 1]
    print("%-10s pistes %s : %.1f s, f0 %.2f Hz, %.0f tr/min avec %.2g pales, raies %s" % (nom, num, len(x) / FE, f0, f0 * 60 / B, B, [v[0] for v in vus])); return f0 * 60 / B

# ---------------------------------------------------------------- boucles
R = {}
R["e_ral"] = deux((15, 16), 55.4, 3, 3, "e_ral", "ext"); R["e_mid"] = deux((17,), 78.9, 3, 16, "e_mid", "ext", sif=7000.); R["e_pui"] = deux((18,), 94.6, 3, 14, "e_pui", "ext", sif=8000., lisse=.6, un=True); R["e_inv"] = deux((19,), 78.5, 3, 12, "e_inv", "ext", un=True)
R["i_ral"] = deux((5,), 55.1, 3, 3, "i_ral", "int"); R["i_mid"] = deux((7,), 78.8, 3, 5, "i_mid", "int"); R["i_cro"] = deux((8,), 94.1, 94.11 * 60 / 1893, 28, "i_cro", "int", lisse=.7, un=True); R["i_pui"] = deux((9,), 94.6, 3, 10, "i_pui", "int", lisse=.5, un=True); R["i_inv"] = deux((10,), 77.1, 3, 12, "i_inv", "int", un=True)
if not Q.PALES: pass
NGR = dict(e_ral=53.1, e_mid=70., i_ral=59.4, i_mid=69.4)                  # Ng des pistes [raies à 1, 2, 16, 32 et 48 fois Ng]
W["e_sif"] = cale(filtre(filtre(boucle(17), 6700, 7300, 96), 6500, 7500, 96)).mean(1)                       # sifflement de la turbine, dehors : raie large à 16 fois Ng
W["i_sif"] = cale(filtre(boucle(6), 420)).mean(1)                                                          # souffle et sifflement de cabine
W["i_ven"], W["e_ven"] = cale(boucle(2)).mean(1), cale(boucle(13)).mean(1)                                     # démarreur établi
def lente(x, f0, bas, haut):
    """Hélice lente : souffle du ralenti haché par cinq pales à 300 tr/min (pas de prise d'hélice lente dans le pack)."""
    H, r, _ = separe(x, f0, 3); r = filtre(np.fft.irfft(r, len(x), axis=0), bas, haut).mean(1); k = round(25. * len(r) / FE); a = 2 * np.pi * k * np.arange(len(r)) / len(r); return r * (1 + .75 * np.cos(a) + .3 * np.cos(2 * a + .6)) 
W["e_len"], W["i_len"] = lente(boucle(15, 16), 55.5, 90, 1600), lente(boucle(4), 54.4, 70, 700)

# ---------------------------------------------------------------- sons uniques : démarreur, allumage et montée, arrêt
def niveau_final(x, db_):                                                                                       # sonie dans le jeu
    return x * 10 ** ((db_ + JEU - 10 * np.log10(sum(10 ** (sonie_momentanee_max(x[:, i]) / 10) for i in (0, 1)))) / 20)
def demarreur(n, suite):
    """Piste telle quelle jusqu'à 6,9 s, puis effacée pendant que la flamme prend."""
    x = piste(n)[:n_(7.7)]; q = len(x) - n_(6.9); x[-q:] *= ramp(q)[::-1, None]; x *= 10 ** (np.interp(np.arange(len(x)) / FE, [0, .8, 6], [0, suite, 0]) / 20)[:, None]; return np.vstack([np.zeros((TETE, 2)), x])
def temps(n, ordres, b, h, s, d, e): t, g = suivre(n, ordres, b, h, s, depart=d, fin=e); g = uniform_filter1d(g, 9, mode="nearest"); return t, np.maximum.accumulate(g) if s > 0 else np.minimum.accumulate(g)
def montee(n, ordres, d, e, u0, tenue, f0, ngt, gain0):
    """Ng de la piste calé sur celui de notre avion (étiré sans changer la hauteur), sans les pales du film trois pales ; puis tenue au ralenti par une boucle montée à la hauteur de notre Ng ;
    s'efface quand l'hélice passe de 900 à 1 110 tr/min, comme avant."""
    t, g = temps(n, ordres, 14, 60, 1, d, e); tau = np.arange(0, 39.01, .05); v = np.interp(tau, *NG_JEU.T); g = g + np.arange(len(g)) * 1e-6; u = np.interp(np.minimum(v, e - 1.2), g, t); a = np.clip(tau / 3, 0, 1); u = np.maximum.accumulate(np.maximum(u, u0 + .35 * tau) * a + (u0 + tau) * (1 - a))
    x = piste(n); y = etire(filtre(np.vstack([x, np.zeros((FE, 2))]), 115)[:len(x)], tau, u); H, r, _ = separe(boucle(*tenue), f0, 3); r = np.fft.irfft(r, len(H) * 2 - 2 + (len(boucle(*tenue)) % 2), axis=0); r = filtre(r, 60)
    s = np.arange(len(y)) / FE; z = varie(r, np.interp(s, *NG_JEU.T) / ngt); A, B = 15.2, 18.2; c = np.clip((s - A) / (B - A), 0, 1); i, j = slice(n_(A), n_(B)), slice(n_(19), n_(30)); 
    z *= np.sqrt((filtre(x, 115)[n_(np.interp(e - 1.5, g, t)):][:n_(1.)] ** 2).mean() / (z[j] ** 2).mean()); y = y * np.cos(c * np.pi / 2)[:, None] + z * np.sin(c * np.pi / 2)[:, None]
    y *= 10 ** (np.interp(s, [0, 17], [gain0, 0]) / 20)[:, None]; q = n_(.2); y[:q] *= ramp(q)[:, None]; y *= np.sqrt(np.interp(s, [0, 33.2, 34.8, 38.8], [1, 1, .52, 0]))[:, None]; return np.vstack([np.zeros((TETE, 2)), y])
def arret(n, u0, pts, fin, gain1):
    """De la coupure au silence : Ng calé sur notre avion (4 % par seconde)."""
    p = np.array(pts); tau = np.arange(0, 15.01, .05); v = np.interp(tau, *NG_ARRET.T); u = np.interp(-v, -p[:, 1], p[:, 0]); u = np.maximum(u, u0 + .3 * tau); u = np.minimum(np.maximum.accumulate(u), fin); x = piste(n); y = etire(filtre(np.vstack([x, np.zeros((FE, 2))]), 60)[:len(x)], tau, u)
    s = np.arange(len(y)) / FE; y *= 10 ** (np.interp(s, [0, 8], [0, gain1]) / 20)[:, None]; q = n_(.25); y[:q] *= ramp(q)[:, None]; y *= np.clip((14.6 - s) / 4.5, 0, 1)[:, None]; return np.vstack([np.zeros((TETE, 2)), y])
A = {"i_dem": (demarreur(1, 2.), -31.5), "e_dem": (demarreur(12, 5.), -33.)}
A["i_mon"] = (montee(3, (1, 2), 16.8, 51.5, 2.6, (4,), 54.4, 51.5, 3.), -31.8); A["e_mon"] = (montee(14, (16, 32, 48), 18, 53, 0., (15, 16), 55.5, 53.1, 8.), -25.3)
A["i_arr"] = (arret(11, .85, [(.85, 51), (2, 36.2), (3, 28.4), (4, 23.4), (6, 17.5), (8, 13.6), (10, 11), (11.2, 9.7)], 11.2, 2.), -38.); A["e_arr"] = (arret(20, .7, [(.7, 55), (3, 52.4), (4, 47), (6, 34.4), (8, 26.8), (10, 21.8), (12, 18), (14, 15.2), (16.5, 12.8)], 16.6, 7.), -29.5)
UNIQUES = {}
for k, (x, niv) in A.items():
    x = niveau_final(x, niv)
    if k[0] == "e" or k == "i_arr": m = x.mean(1); UNIQUES[k] = niveau_final(np.column_stack([m, m * 0]), niv)[:, 0]
    else: UNIQUES[k + "_g"], UNIQUES[k + "_d"] = x[:, 0], x[:, 1]

# ---------------------------------------------------------------- niveaux (sonie dans le jeu) : ceux de l'ancien jeu, déjà réglés avec les alarmes et les voix
E_RAL = [(300, None), (500, -38), (700, -32), (900, -28), (1075, -26), (1200, -25.5), (1400, -25), (1650, -28), (1850, None)]; E_MID = [(1250, None), (1450, -30.5), (1650, -25.5), (1900, -23.4), (2050, -23)]
I_RAL = [(300, None), (500, -44), (700, -38.5), (900, -34.5), (1075, -32), (1200, -31.5), (1400, -30.5), (1650, -33), (1850, None)]; I_MID = [(1250, None), (1450, -35), (1650, -30), (1900, -27), (2050, -26.5)]
E_PUI = [(4, None), (10, -32), (20, -27.5), (35, -24.5), (50, -22.8), (75, -21.2), (100, -20.0), (121, -19.4)]; I_PUI = [(4, None), (10, -34), (20, -29.5), (35, -26.5), (50, -24.4), (75, -22.2), (85, -21.5), (96, -20.6), (121, -19.6)]
CROISIERE = {4: 1, 10: .95, 20: .95, 35: .95, 50: .95, 75: .92, 85: .85, 96: .08, 121: 0.}                                    # part de puissance de la piste 08 ; le reste va à la 09
part = lambda P, f: [(c, None if v is None or f(c) <= 0 else v + 10 * np.log10(f(c))) for c, v in P]
SONS, GROUPES = [], []
def lot(entrees, points, ref=None):
    """Plusieurs fichiers d'une même prise : un seul gain pour tous, le niveau visé est celui de leur somme."""
    SONS.extend(entrees); GROUPES.append((entrees, points, ref))
def raies_reste(nom, vue, pts, dist=None):
    a = dict(M, **fondu(.8), **PERMANENT, **(loin(40) if dist else {})); c = [("", {})] if dist else [("_g", GAUCHE), ("_d", DROITE)]; v = "Outside" if dist else "Inside"; h = [[(x, 0) for x, _ in pts]]
    lot([son(PREREGLAGE, slot, nom + s + q, v, (var, rapport(ref)), (NP, pts), **a, **cote) for slot, s, var, ref in (("Propeller", "_p", NP, R[nom]), ("Combustion", "_s", NG, NGR[nom])) for q, cote in c], pts, "sol" if "ral" in nom else "vol")
raies_reste("e_ral", "ext", E_RAL, 1); raies_reste("e_mid", "ext", E_MID, 1); raies_reste("i_ral", "int", I_RAL); raies_reste("i_mid", "int", I_MID)
def charge(slots, nom, pts, dist=None):
    c = [("", {})] if dist else [("_g", GAUCHE), ("_d", DROITE)]; lot([son(VARIABLE, sl, nom + q, "Outside" if dist else "Inside", (NP, rapport(R[nom])), couple(pts), **LANCEE, **fondu(.8), **PERMANENT, **(loin(40) if dist else {}), **cote) for sl, (q, cote) in zip(slots, c)], pts, 1925 / R[nom])
E_ = "custom_engine_sound_%02d"
charge([E_ % 7], "e_pui", E_PUI, 1); charge([E_ % 8, E_ % 10], "i_pui", part(I_PUI, lambda c: 1 - CROISIERE[c])); charge([E_ % 5, E_ % 9], "i_cro", part(I_PUI, lambda c: CROISIERE[c]))
def inversion(slots, nom, pts, dist=None):
    c = [("", {})] if dist else [("_g", GAUCHE), ("_d", DROITE)]; lot([son(VARIABLE, sl, nom + q, "Outside" if dist else "Inside", (NP, rapport(R[nom])), (NP, pts), declencheur=MANETTE, plages=[(-100, -3)], Continuous="true", **fondu(.6), **PERMANENT, **(loin(45) if dist else {}), **cote) for sl, (q, cote) in zip(slots, c)], pts, None)
inversion([E_ % 11], "e_inv", [(1150, None), (1350, -30), (1600, -23), (1850, -18), (1950, -17.5)], 1); inversion([E_ % 12, E_ % 1], "i_inv", [(1150, None), (1350, -34), (1600, -27), (1850, -22), (1950, -21.5)])
for nom, vue, ref, pts, a in (("e_sif", "Outside", 70., [(45, None), (58.6, -40), (70, -38), (82, -36.5), (97, -35), (104, -34.5)], loin(18)), ("i_sif", "Inside", 58.6, [(45, None), (58.6, -44), (70, -42), (82, -40.5), (104, -39)], {})):
    lot([son(PREREGLAGE, "Combustion", nom, vue, (NG, rapport(ref)), (NG, pts), **M, **fondu(.8), **PERMANENT, **a)], pts, None)
for nom, vue, slot, pts, a in (("e_len", "Outside", "custom_sound_07", [(12, None), (40, -56), (110, -46), (200, -41), (400, -37), (700, -35), (950, -38), (1200, None)], loin(25)), ("i_len", "Inside", "custom_sound_08", [(12, None), (40, -62), (110, -53), (200, -48), (400, -44), (700, -42), (950, -45), (1200, None)], {})):
    lot([son(TOUJOURS, slot, nom, vue, (NP, rapport(300.)), (NP, pts), **PERMANENT, **a)], pts, None)
DEPART, VUE = ("L:1:TBM960_DEPART", "NUMBER", 0), ("CAMERA STATE", "ENUM", 0); DT = ("L:1:TBM960_DEMARREUR_T", "NUMBER", 0)
def unique(slot, nom, vue, dec, plage, cond=None, **a):
    s = son(VARIABLE, slot, nom, "All", volume=(VUE, [(0, 0), (2.4, 0), (2.6, None), (40, None)] if vue == "Inside" else [(0, None), (2.4, None), (2.6, 0), (40, 0)]), declencheur=dec, plages=[plage], condition=cond, Continuous="false", BreakOnStop="false", **fondu(.8), **a) if cond else son(VARIABLE, slot, nom, "All", volume=(VUE, [(0, 0), (2.4, 0), (2.6, None), (40, None)] if vue == "Inside" else [(0, None), (2.4, None), (2.6, 0), (40, 0)]), declencheur=dec, plages=[plage], Continuous="false", BreakOnStop="false", **fondu(.8), **a)
    s["sorties"] = {i: 0. if v is None else 100. for i, (_, v) in enumerate(s["volume"][1])}; SONS.append(s)
unique(E_ % 4, "i_dem_g", "Inside", DEMARREUR, (.5, None), **GAUCHE); unique("custom_sound_09", "i_dem_d", "Inside", DEMARREUR, (.5, None), **DROITE); unique(E_ % 2, "e_dem", "Outside", DEMARREUR, (.5, None), **loin(40))
unique(E_ % 6, "i_mon_g", "Inside", DEPART, (.5, None), **GAUCHE); unique("custom_misc_sound_12", "i_mon_d", "Inside", DEPART, (.5, None), **DROITE); unique(E_ % 3, "e_mon", "Outside", DEPART, (.5, None), **loin(40))
tourne = (NG, (30, None)); unique("custom_misc_sound_10", "i_arr", "Inside", FLAMME, (-1, .5), tourne); unique("custom_misc_sound_09", "e_arr", "Outside", FLAMME, (-1, .5), tourne, **loin(40))
eteint = (FLAMME, (-1, .5))
for slot, nom, vue, ref, niv, a in (("custom_instrument_sound_01", "i_ven", "Inside", 16.9, -38., {}), ("custom_instrument_sound_02", "e_ven", "Outside", 18.1, -36.5, loin(40))):
    s = son(VARIABLE, slot, nom, vue, (NG, rapport(ref)), None, niveau=niv, declencheur=DT, plages=[(7.5, None)], condition=eteint, Continuous="true", **fondu(1.), **PERMANENT, **a); lot([s], None, None)

# ---------------------------------------------------------------- réglage des gains
ONDES = dict(UNIQUES); NG_DE_NP = lambda v, sol: np.interp(v, [300, 1117, 1400, 1650, 1850], [58.6, 58.6, 64, 70, 80]) if sol == "sol" else np.interp(v, [1250, 1500, 1900, 2050], [66, 70, 84, 90])
def puis(e, v, ref):
    if e["hauteur"] is None: h = 1.
    elif isinstance(ref, float): h = ref
    elif isinstance(ref, str) and e["hauteur"][0] == NG: h = np.interp(NG_DE_NP(v, ref), *np.array(e["hauteur"][1], float).T)
    else: h = np.interp(v, *np.array(e["hauteur"][1], float).T)
    return 10 ** (sonie_boucle(W[e["fichier"]], float(np.clip(h, .3, 2))) / 10)
for ent, pts, ref in GROUPES:
    if pts is None: e = ent[0]; ONDES[e["fichier"]] = W[e["fichier"]] * np.sqrt(10 ** ((e["niveau"] + JEU) / 10) / puis(e, 17., 1.)); continue
    g = [0. if c is None else 10 ** ((c + JEU) / 10) / sum(puis(e, v, ref) for e in ent) for v, c in pts]; fort = max(g)
    for e in ent: ONDES[e["fichier"]] = W[e["fichier"]] * np.sqrt(fort); e["sorties"] = {i: 100. * q / fort for i, q in enumerate(g)}

# ---------------------------------------------------------------- écriture
F.NOTES.update({"e_ral_p": "FTSiM 15 et 16, ralenti dehors : raies des pales, selon le régime d'hélice", "e_ral_s": "FTSiM 15 et 16, ralenti dehors : souffle et turbine, hauteur selon Ng", "e_mid_p": "FTSiM 17, régime intermédiaire dehors : raies des pales", "e_mid_s": "FTSiM 17, régime intermédiaire dehors : souffle",
    "e_pui": "FTSiM 18, puissance dehors : volume selon le couple", "e_inv": "FTSiM 19, inversion dehors", "e_sif": "FTSiM 17, sifflement de la turbine dehors, selon Ng", "i_sif": "FTSiM 06, souffle et sifflement dedans, selon Ng", "e_len": "Hélice lente dehors : souffle des pistes 15 et 16, haché par cinq pales", "i_len": "Hélice lente dedans : souffle de la piste 04, haché par cinq pales",
    "i_arr": "FTSiM 11, arrêt dedans : à la coupure, seulement si le générateur de gaz tournait", "e_arr": "FTSiM 20, arrêt dehors", "i_ven": "FTSiM 02 puis 13, démarreur sans flamme après 7,5 s : ventilation ou départ abandonné", "e_ven": "FTSiM 02 puis 13, démarreur sans flamme après 7,5 s : ventilation ou départ abandonné", "e_dem": "FTSiM 12, démarreur dehors", "e_mon": "FTSiM 14, 15 et 16, allumage et montée dehors",
    **{"i_dem" + q: "FTSiM 01, démarreur dedans, gauche puis droite" for q in UNE}, **{"i_mon" + q: "FTSiM 03 et 04, allumage et montée dedans, gauche puis droite" for q in UNE},
    **{"i_ral_p" + q: "FTSiM 05, ralenti dedans : raies des pales" for q in UNE}, **{"i_ral_s" + q: "FTSiM 05, ralenti dedans : souffle et turbine, hauteur selon Ng" for q in UNE}, **{"i_mid_p" + q: "FTSiM 07, régime intermédiaire dedans : raies des pales" for q in UNE}, **{"i_mid_s" + q: "FTSiM 07, régime intermédiaire dedans : souffle, hauteur selon Ng" for q in UNE},
    **{"i_cro" + q: "FTSiM 08, croisière dedans : volume selon le couple" for q in UNE}, **{"i_pui" + q: "FTSiM 09, pleine puissance dedans : volume selon le couple" for q in UNE}, **{"i_inv" + q: "FTSiM 10, inversion dedans" for q in UNE}})
PRE = "f_"; ANCIENS = re.compile(r"^(p_|b_|tur_|hel_lib_|inv_|dem_vent_)"); NOUV = {"%s" % e["fichier"]: PRE + e["fichier"] for e in SONS}
TETE_XML = "<!-- TBM 960, moteur et hélice tirés du pack FTSiM+ (TBM 930 et 850, 20 pistes), travail d'un tiers : USAGE PRIVÉ sur ce PC, ne pas publier ni redistribuer. Le reste est inchangé. Entrées f_ écrites par sons_ftsim_2612\\src\\fabrique.py. -->"
def greffe(t):
    """Retire les entrées moteur et hélice de l'ancien sound.xml, met les nouvelles dans leurs sections ; tout le reste au caractère près."""
    nl = "\r\n" if "\r\n" in t else "\n"; t = t.replace("\r\n", "\n"); otes = []
    def ote(m):
        f = re.search(r'FileName="([^"]+)"', m.group(0)).group(1)
        if ANCIENS.match(f): otes.append(f); return ""
        return m.group(0)
    t = re.sub(r"\t\t<Sound [^\n]*(?:/>|>\n(?:\t\t\t[^\n]*\n)+?\t\t</Sound>)\n", ote, t); t = re.sub(r"(?:\t\t<!-- (?:Prise du TBM 930|Générateur de gaz|Hélice lente|Bande de démarrage|Inversion, dehors|Démarreur sans flamme)[^\n]*-->\n)", "", t); t = re.sub(r"\A(<\?xml[^\n]*\n)<!--[^\n]*-->\n", lambda m: m.group(1) + TETE_XML + "\n", t); assert TETE_XML in t
    neuf = F.texte_xml(paquet="x", noms=NOUV, sons=SONS)
    for sec in (TOUJOURS, PREREGLAGE, VARIABLE):
        corps = re.search(r"\t<%s>\n(.*?)\t</%s>" % (sec, sec), neuf, re.S).group(1); assert t.count("\t<%s>\n" % sec) == 1, sec; t = t.replace("\t<%s>\n" % sec, "\t<%s>\n" % sec + corps)
    return t.replace("\n", nl), otes
if __name__ == "__main__":
    shutil.rmtree(SORTIE, ignore_errors=True); tot = 0
    for nom_pose, base in BASES.items():
        d = os.path.join(SORTIE, nom_pose); os.makedirs(d); s, otes = greffe(open(base + "/sound.xml", encoding="utf-8", newline="").read()); open(d + "/sound.xml", "w", encoding="utf-8", newline="").write(s); xml.dom.minidom.parseString(s.encode("utf-8")); garde = set(re.findall(r'FileName="([^"]+)"', s)); vieux = sorted({f + ".wav" for f in otes}); open(d + "/A_RETIRER.txt", "w", encoding="utf-8").write("\n".join(vieux) + "\n")
        E = re.findall(r'WwiseEvent="(custom_[a-z_]+?)_(\d+)"', s); assert max(int(k) for _, k in E) <= 12 and len(E) == len(set(E)), sorted(q for q in E if E.count(q) > 1)
        for f in garde:
            for g in f.split(","): assert g[:2] == PRE and g[2:] in ONDES or os.path.exists(base + "/" + g + ".wav") and g + ".wav" not in vieux, g
        print(nom_pose, ": sound.xml %d octets, %d entrées ôtées, %d neuves, %d emplacements custom" % (len(s), len(otes), len(SONS), len(E)))
    assert {e["fichier"] for e in SONS} == set(ONDES), {e["fichier"] for e in SONS} ^ set(ONDES)
    os.makedirs(SORTIE + "/wav")
    for k, x in sorted(ONDES.items()):
        c = np.abs(x).max(); y = adoucir(x); ecrire_wav(SORTIE + "/wav/" + PRE + k + ".wav", y); tot += 44 + 2 * len(y); print("  %-12s %6.2f s  crête %6.1f dBFS%s" % (PRE + k, len(y) / FE, db(np.abs(y).max()), "  (crêtes arrondies, avant %.1f, %.3f %% des points)" % (db(c), 100 * (np.abs(x) > .6 * 10 ** -.05).mean()) if c > 10 ** -.05 else ""))
    print("%d wav, %.1f Mo" % (len(ONDES), tot / 1e6))
