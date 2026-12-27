# -*- coding: utf-8 -*-
"""Joue un vol entier hors du jeu en relisant sound.xml et les wav, comme le fait le jeu : déclencheurs, courbes, fondus, hauteur 0,3 à 2, volume en puissance, -3,3 dB.

    vol_essai.py               nouveau jeu, avant et après, contrôles, deux wav d'écoute, image
Régimes : relevé du jeu pour le démarrage et l'arrêt (fadec_K5son_depart.csv), le reste d'après la mémoire technique (ralenti 1 117 tr/min et Ng 58,6 ; inversion 1 852 tr/min et Ng 83,5 ; ralenti vol 1 500 tr/min et Ng 70)."""
import os, sys, wave
import xml.etree.ElementTree as ET
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(ICI, "..", "..")); sys.path[:0] = [ICI, T + "/sons/src"]
import films
from commun import FE, gain_k, lire_wav, ponderer_k, sonie_glissante
from scipy.ndimage import uniform_filter1d, median_filter
FC = 100; FIN = 214.
def rel():
    L = open(T + "/enregistreur/fadec_K5son_depart.csv", encoding="utf-8").read().splitlines(); H = L[0].split(";"); A = np.array([[float(v or 0) for v in l.split(";")[:4]] for l in L[1:] if l.count(";") == len(H) - 1]); t = A[:, 0] - A[0, 0]; return t / (1000 if t[-1] > 1e4 else 1), A[:, 1], A[:, 3], A[:, 2]
def variables():
    t = np.arange(int(FIN * FC) + 1) / FC; tr, ng, npr, tq = rel(); d, a = 65.02 - 2., .51 - 194.; V = {}      # démarreur à 2 s ; coupure à 194 s
    P = np.array([  # t, Ng, tr/min, couple %, Vi, Vs, manette
        (55, 58.6, 1117, 2.9, 0, 0, 0), (57, 64, 1400, 4, 0, 6, 4), (66, 64, 1400, 4, 0, 12, 4), (69, 58.6, 1130, 2.9, 0, 6, 0), (73, 58.6, 1117, 2.9, 0, 0, 0), (75, 75, 1650, 15, 0, 2, 30), (77, 86, 1925, 45, 15, 15, 70), (80, 95.5, 1925, 100, 45, 45, 100), (88, 96.5, 1925, 100, 95, 95, 100), (108, 97, 1925, 100, 130, 130, 100), (111, 92, 1925, 78, 160, 160, 80), (128, 92, 1925, 78, 215, 215, 80),
        (133, 76, 1925, 6, 215, 215, 10), (143, 74, 1925, 5, 170, 170, 8), (146, 70, 1500, 4, 120, 120, 5), (150, 70, 1500, 4, 105, 105, 5), (153, 86, 1925, 30, 95, 95, 35), (164, 86, 1925, 30, 85, 85, 35), (167, 70, 1480, 3, 78, 78, 0), (170, 66, 1300, 3, 70, 70, 0), (172.5, 83.5, 1852, 16, 60, 60, -25), (178, 83.5, 1852, 16, 25, 25, -25), (181, 62, 1250, 3, 10, 10, 0), (184, 58.6, 1117, 2.9, 0, 3, 0), (194, 58.6, 1117, 2.9, 0, 0, 0)])
    m = t < 55; f = t >= 194
    for k, (nom, src) in enumerate((("TURB ENG N1", ng), ("PROP RPM", npr), ("ENG TORQUE", tq))):
        x = np.interp(t, P[:, 0], P[:, k + 1] * (24.42 if k == 2 else 1)); x[m] = np.interp(t[m] + d, tr, src); x[f] = np.interp(t[f] + a, tr, src); V[nom] = x
    V["AIRSPEED INDICATED"], V["GROUND VELOCITY"], V["GENERAL ENG THROTTLE LEVER POSITION"] = [np.interp(t, P[:, 0], P[:, k]) for k in (4, 5, 6)]; e = lambda a, b: ((t >= a) & (t < b)).astype(float)
    V["GENERAL ENG STARTER ACTIVE"] = e(2, 23.8); V["GENERAL ENG COMBUSTION"] = e(8.81, 194); V["TBM960_DEMARREUR_T"] = np.where(e(2, 23.8) > 0, t - 2, 0); V["TBM960_DEPART"] = ((V["PROP RPM"] < 1110) & (t > 8.81) & (t < 55)).astype(float); V["TBM960_DEPART"][int(np.argmax((V["PROP RPM"] > 1110) & (t > 30) & (t < 60))):] = 0
    V["CIRCUIT ON"] = np.ones(len(t)); V["SIM ON GROUND"] = 1 - e(90, 168); V["INTERACTIVE POINT GOAL"] = V["INTERACTIVE POINT OPEN"] = 0 * t
    V["GEAR TOTAL PCT EXTENDED"] = np.interp(t, [94, 100, 146, 152], [1, 0, 0, 1]); V["TRAILING EDGE FLAPS LEFT PERCENT"] = np.interp(t, [98, 101, 147, 150], [30, 0, 0, 100]); V["ROUES"] = {"LEFT_TOUCHDOWN": 168., "RIGHT_TOUCHDOWN": 168.1, "CENTER_TOUCHDOWN": 169.5}; return t, V
def sons(p):
    R = []
    for sec in ET.parse(p).getroot():
        for s in sec.iter("Sound"):
            c = lambda n: (lambda e: None if e is None else (e.get("SimVar"), [(float(q.get("SimValue")), float(q.get("Output"))) for q in e]))(s.find(n)); pl = lambda e: [(float(r.get("LowerBound", -1e9)), float(r.get("UpperBound", 1e9))) for r in e.findall("Range")]
            R.append(dict(sec=sec.tag, slot=s.get("WwiseEvent"), f=s.get("FileName").split(",")[0], vue=s.get("ViewPoint"), var=s.get("SimVar") or s.get("LocalVarEX1"), pl=pl(s), cond=[(q.get("SimVar") or q.get("LocalVarEX1"), pl(q)) for q in s.findall("Requires")], boucle=s.get("Continuous") != "false" and not (s.get("WwiseEvent") or "").endswith("TOUCHDOWN"), fondu=float(s.get("FadeOutTime", .02)), h=c("PitchCurve"), v=c("VolumeCurve"), pan=float(s.get("Panning", 0))))
    return R
def lit(dossiers, f):
    for d in dossiers:
        if os.path.exists(d + "/" + f + ".wav"): return lire_wav(d + "/" + f + ".wav")[1]
    raise FileNotFoundError(f)
MOTEUR = ("f_", "p_", "b_", "tur_", "hel_lib_", "inv_", "dem_vent_")
def melange(xml, dossiers, vue, t, V, decale=0, quoi="tout"):
    """Rend le mélange (n, 2) et la puissance attendue par la somme des sonies des boucles."""
    N = int(FIN * FE); y = np.zeros((N, 2)); ts = np.arange(N) / FE; joues = {}; rng = np.random.default_rng(decale)
    V = dict(V); V["CAMERA STATE"] = np.full(len(t), 2. if vue == "Inside" else 3.)
    dans = lambda v, P: np.any([(v >= a) & (v <= b) for a, b in P], axis=0)
    for s in sons(xml):
        mot = s["f"].startswith(MOTEUR)
        if s["vue"] not in (vue, "All") or (quoi == "moteur" and not mot) or s["sec"] in ("AnimationSounds", "MiscellaneousSounds"): continue
        if s["sec"] == "EngineSoundPresets": ok = V["GENERAL ENG COMBUSTION"] > .5
        elif s["slot"] in V["ROUES"]: ok = np.abs(t - V["ROUES"][s["slot"]]) < .006
        elif s["slot"] == "GROUND_ROLL": ok = V["SIM ON GROUND"] > .5
        elif s["var"] is None: ok = np.ones(len(t), bool)
        elif s["var"] not in V: continue
        elif s["pl"]: ok = dans(V[s["var"]], s["pl"])
        else: ok = uniform_filter1d((np.abs(np.gradient(V[s["var"]])) > 1e-9).astype(float), 25) > 1e-6
        for var, P in s["cond"]: ok = ok & (dans(V[var], P) if var in V else False)
        if not ok.any(): continue
        x = lit(dossiers, s["f"]); g = np.ones(len(t)) if not s["v"] else np.sqrt(np.clip(np.interp(V[s["v"][0]], *np.array(s["v"][1]).T) / 100, 0, 1)); h = np.ones(len(t)) if not s["h"] else np.clip(np.interp(V[s["h"][0]], *np.array(s["h"][1]).T), .3, 2)
        deb = np.where(ok & ~np.concatenate([[False], ok[:-1]]))[0]; z = np.zeros(N)
        for i0 in deb:
            st = np.where(~ok[i0:])[0]; i1 = i0 + st[0] if len(st) else len(t); a = int(t[i0] * FE)
            if s["boucle"]: b = min(N, int((t[min(i1, len(t) - 1)] + s["fondu"]) * FE)); env = np.cos(np.pi / 2 * np.clip((ts[a:b] - i1 / FC) / s["fondu"], 0, 1))
            else: b = min(N, a + len(x)); env = 1.
            pos = np.cumsum(np.interp(ts[a:b], t, h)) - 1 + (rng.integers(len(x)) if decale and s["boucle"] else 0); i = np.floor(pos).astype(int); r = pos - i; i2 = i + 1
            if s["boucle"]: i, i2 = i % len(x), i2 % len(x)
            else: i, i2 = np.minimum(i, len(x) - 1), np.minimum(i2, len(x) - 1)
            z[a:b] += (x[i] * (1 - r) + x[i2] * r) * env
        z *= np.interp(ts, t, g) * 10 ** (-3.3 / 20); p = s["pan"] / 10000; y[:, 0] += z * np.sqrt((1 - p) / 2); y[:, 1] += z * np.sqrt((1 + p) / 2)
        if g[ok].max() > 0: joues[s["f"]] = float((t[ok & (g > .05)] if (ok & (g > .05)).any() else [0])[0])
    if vue == "Outside":
        f = np.fft.rfftfreq(N, 1 / FE); y = np.fft.irfft(np.fft.rfft(y, axis=0) * 10 ** (-films.aigus(np.maximum(f, 1)) / 20)[:, None], N, axis=0)
    return y, joues
def sonie_t(y, fen=.4, pas=.1):
    a = [sonie_glissante(ponderer_k(y[:, i]), fen, pas) for i in (0, 1)]; return a[0][0], 10 * np.log10(10 ** (a[0][1] / 10) + 10 ** (a[1][1] / 10) + 1e-9)
def claquements(y):
    """Énergie au-dessus de 6 kHz par 1 ms, comparée à la médiane locale."""
    from scipy.signal import butter, sosfilt
    r = []
    for i in (0, 1): z = sosfilt(butter(4, 6000, "hp", fs=FE, output="sos"), y[:, i]); n = 44; e = 10 * np.log10((z[:len(z) // n * n].reshape(-1, n) ** 2).mean(1) + 1e-13); d = e - median_filter(e, 201); r += [(k * n / FE, round(float(d[k]), 1)) for k in np.where((d > 14) & (e > -88))[0]]
    return sorted(r)
PHASES = [("démarreur", 4, 8.5), ("allumage", 9, 14), ("montée Ng", 15, 30), ("tenue avant hélice", 32, 40), ("relais", 41, 50), ("ralenti", 51, 55), ("roulage", 58, 66), ("décollage", 81, 90), ("montée", 90, 107), ("croisière", 113, 127), ("descente", 134, 142), ("ralenti vol", 146.5, 149.5), ("finale", 154, 163), ("inversion", 173, 177.8), ("ralenti sol", 185, 193.5), ("arrêt +1 à 5 s", 195, 199), ("arrêt +6 à 11 s", 200, 205)]
