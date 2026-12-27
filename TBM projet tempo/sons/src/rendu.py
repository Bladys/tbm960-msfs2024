# -*- coding: utf-8 -*-
"""Rend une séquence hors du jeu, avec les mêmes boucles, courbes et niveaux que sound.xml : pour comparer les deux jeux de sons à l'oreille.

    rendu.py calcules|930 <variables du démarrage> <sortie.wav>        dehors, puis dedans
"""
import contextlib
import io
import sys
import wave

import numpy as np

jeu = sys.argv[1]
if jeu == "930":
    import faire_sons_930                                            # remplace F.SONS
import faire_sons as F
import films
import simuler
from commun import FE, gain_volume, valeur_courbe

BLOC = 441                                                            # 10 ms


def sequence(chemin):
    """Démarrage et régimes : suite mesurée dans le jeu pour la mise en route, puis paliers reliés par des passages doux."""
    L = np.array([[float(v) for v in l.replace(",", ".").split()] for l in open(chemin) if len(l.split()) == 7])
    t = L[:, 0] / 1000
    dem = L[:, 4] > 0.5
    a = max(np.argmax(dem) - 3, 0)
    b = a + np.argmax((t[a:] > t[a] + 5) & (L[a:, 1] > 58.0) & (L[a:, 2] > 1140))
    T = t[a:b + 1] - t[a]
    X = {"ng": L[a:b + 1, 1], "np": L[a:b + 1, 2], "comb": L[a:b + 1, 3], "dem": L[a:b + 1, 4], "etin": L[a:b + 1, 5], "couple": L[a:b + 1, 6] / F.LB_PI}
    n0 = int(T[-1] * 100)
    g = np.arange(n0) / 100
    S = {k: (np.interp(g, T, v) if k in ("ng", "np", "couple") else v[np.clip(np.searchsorted(T, g, "right") - 1, 0, len(T) - 1)]) for k, v in X.items()}
    S["manette"] = np.zeros(n0)
    # (durée du passage, durée du palier, ng, np, couple, manette, combustion)
    P = [(0.1, 5, 58.6, 1156, 2.4, 0, 1), (4.0, 7, 96.9, 1925, 100, 100, 1), (3.0, 4, 90.7, 1925, 50, 50, 1), (3.0, 4, 85.1, 1925, 20, 20, 1), (4.0, 3, 58.6, 1156, 2.4, 0, 1),
         (2.0, 6, 80.9, 1866, 9.3, -25, 1), (3.0, 4, 58.6, 1156, 2.4, 0, 1), (0.02, 0.1, 57, 1140, 0, 0, 0), (1.0, 0.1, 46, 900, 0, 0, 0), (2.0, 0.1, 37, 600, 0, 0, 0), (5.0, 0.1, 18, 330, 0, 0, 0), (7.0, 0.1, 6, 150, 0, 0, 0)]
    for d, h, *cible in P:
        n, m = max(int(d * 100), 1), int(h * 100)
        r = 0.5 - 0.5 * np.cos(np.pi * (np.arange(n) + 1) / n)
        for k, v in zip(("ng", "np", "couple", "manette", "comb"), cible):
            de = S[k][-1]
            S[k] = np.concatenate([S[k], de + (v - de) * r if k != "comb" else np.full(n, float(v)), np.full(m, float(v))])
        for k in ("dem", "etin"):
            S[k] = np.concatenate([S[k], np.zeros(n + m)])
    return S


def etats(S):
    n = len(S["ng"])
    z = np.zeros(n)
    return {"TURB ENG N1": S["ng"], "PROP RPM": S["np"], "ENG TORQUE": S["couple"] * F.LB_PI, "GENERAL ENG THROTTLE LEVER POSITION": S["manette"], "AIRSPEED INDICATED": z, "GROUND VELOCITY": z,
            "GENERAL ENG STARTER ACTIVE": S["dem"], "TURB ENG IS IGNITING": S["etin"], "GENERAL ENG COMBUSTION": S["comb"], "L:1:TBM960_DEPART": S["comb"], "CIRCUIT ON": z + 1, "FUELSYSTEM PUMP ACTIVE": z}


def marche(s, E, n):
    """1 quand le son joue."""
    if s["section"] == "EngineSoundPresets":
        return E["GENERAL ENG COMBUSTION"] > 0.5
    if s["section"] in ("MiscellaneousSounds", "GroundSounds") or s["fichier"] in ("volets_moteur", "train_mouvement", "train_verrou") or s["fichier"].startswith(("porte", "toucher", "vent_", "alarme_")):
        return np.zeros(n, bool)
    d = s["attributs"].get("declencheur")
    if d is None:
        return np.ones(n, bool)
    v = E.get(d[0])
    return np.any([(v >= (b if b is not None else -1e9)) & (v <= (h if h is not None else 1e9)) for b, h in s["attributs"]["plages"]], axis=0)


def rendre(W, S, vue):
    E = etats(S)
    n = len(S["ng"])
    E["CAMERA STATE"] = np.full(n, 2.0 if vue == "Inside" else 3.0)
    y = np.zeros((n * BLOC, 2), np.float32)
    for s in F.SONS:
        if s["vue"] not in (vue, "All"):
            continue
        on = marche(s, E, n)
        if not on.any():
            continue
        x = W[s["fichier"]].astype(np.float32)
        if vue == "Outside":                                          # ce que le jeu étouffe à la distance de la vue extérieure
            f = np.fft.rfftfreq(len(x), 1 / FE)
            x = np.fft.irfft(np.fft.rfft(x) * 10 ** (-films.aigus(f) / 20), len(x)).astype(np.float32)
        h = np.clip(valeur_courbe(s["hauteur"][1], E[s["hauteur"][0][0]]), 0.3, 2.0) if s["hauteur"] else np.ones(n)
        g = gain_volume(valeur_courbe([(v, s["sorties"][i]) for i, (v, _) in enumerate(s["volume"][1])], E[s["volume"][0][0]])) if s["volume"] else np.ones(n)
        fin = float(s["attributs"].get("FadeOutTime", 0.1))
        env = np.zeros(n)
        e = 0.0
        for i in range(n):                                            # départ immédiat, extinction progressive
            e = 1.0 if on[i] else max(0.0, e - 0.01 / max(fin, 0.02))
            env[i] = e
        g = np.repeat(np.concatenate([[0], g * env]), BLOC)
        rampe = np.tile((np.arange(BLOC) + 1) / BLOC, n)
        g = (g[:-BLOC] * (1 - rampe) + g[BLOC:] * rampe).astype(np.float32)
        if s["unique"]:
            z = np.zeros(n * BLOC, np.float32)
            for i in np.flatnonzero(on & ~np.concatenate([[False], on[:-1]])):
                m = min(len(x), n * BLOC - i * BLOC)
                z[i * BLOC:i * BLOC + m] += x[:m]
        else:
            p = np.cumsum(np.repeat(h, BLOC)) % len(x)
            i = p.astype(np.int64)
            r = (p - i).astype(np.float32)
            z = x[i] * (1 - r) + x[(i + 1) % len(x)] * r
        cote = float(s["attributs"].get("Panning", 0))
        for v, a in ((0, 1 if cote < 0 else 0 if cote > 0 else 2 ** -0.5), (1, 1 if cote > 0 else 0 if cote < 0 else 2 ** -0.5)):
            if a:
                y[:, v] += z * g * a
    return y * 10 ** (-F.JEU / 20)


def main():
    with contextlib.redirect_stdout(io.StringIO()):
        W = F.calculer(ecrire=False)
    S = sequence(sys.argv[2])
    M = [rendre(W, S, v) for v in ("Outside", "Inside")]
    for v, y in zip(("dehors", "dedans"), M):
        print(jeu, v, "%.1f s, crête %.1f dB" % (len(y) / FE, 20 * np.log10(np.abs(y).max())))
    y = np.concatenate([M[0], np.zeros((FE, 2), np.float32), M[1]])
    with wave.open(sys.argv[3], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(FE)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    main()
