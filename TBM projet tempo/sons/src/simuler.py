# -*- coding: utf-8 -*-
"""Calcule le mélange à chaque régime (sonie et tiers d'octave) et le compare aux films, sans lancer le jeu.

    simuler.py            tableau par état, dehors puis dedans
"""
import numpy as np

import faire_sons as F
import films
from commun import FE, gain_k, gain_volume, valeur_courbe
from films import C29
from moteur_sons import a_sonie, moyenne, sonie_bandes

W = {}


def spectre(nom, x, h, dehors=False):
    if nom not in W:
        P = 2 * np.abs(np.fft.rfft(x)) ** 2 / x.size ** 2
        W[nom] = (np.fft.rfftfreq(x.size, 1 / FE), P)
    f, P = W[nom]
    g = f * h
    if dehors:                                    # ce que le jeu étouffe à la distance de la vue extérieure
        P = P * 10 ** (-films.aigus(g) / 10)
    ok = g < FE / 2
    b = np.array([P[ok & (g >= c / 2 ** (1 / 6)) & (g < c * 2 ** (1 / 6))].sum() for c in C29])
    return b, np.sum(P[ok] * gain_k(g[ok]) ** 2)


def valeur(etat, v):
    return etat.get(v[0], 0.0)


def actif(s, etat):
    if s["section"] == "EngineSoundPresets":
        return etat["GENERAL ENG COMBUSTION"] > 0.5
    if s["section"] in ("MiscellaneousSounds",) or s["slot"].endswith("TOUCHDOWN"):
        return False
    a = s["attributs"]
    if a.get("Continuous") == "false" or s["fichier"] in ("volets_moteur", "train_mouvement", "alarme_decrochage", "alarme_survitesse"):
        return False
    d = a.get("declencheur")
    if d is None:
        return True
    v = valeur(etat, d)
    return any((b is None or v >= b) and (h is None or v <= h) for b, h in a["plages"])


def melange(sons_wav, etat, vue):
    bandes, k, detail = np.zeros(29), 0.0, []
    for s in F.SONS:
        if s["vue"] not in (vue, "All") or not actif(s, etat):
            continue
        h = valeur_courbe(s["hauteur"][1], valeur(etat, s["hauteur"][0])) if s["hauteur"] else 1.0
        h = float(np.clip(h, 0.3, 2.0))
        g = 1.0
        if s["volume"]:
            g = float(gain_volume(valeur_courbe([(v, s["sorties"][i]) for i, (v, _) in enumerate(s["volume"][1])], valeur(etat, s["volume"][0])))) ** 2
        if g <= 0:
            continue
        b, kk = spectre(s["fichier"], sons_wav[s["fichier"]], h, vue == "Outside")
        bandes += b * g
        k += kk * g
        detail.append((s["fichier"], -0.691 + 10 * np.log10(kk * g + 1e-20) - F.JEU))
    return 10 * np.log10(bandes + 1e-14) - F.JEU, -0.691 + 10 * np.log10(k + 1e-20) - F.JEU, detail


def etat(ng, np_, couple=0.0, manette=0.0, vi=0.0, vs=0.0, dem=0, etin=0, comb=1, elec=1):
    return {"TURB ENG N1": ng, "PROP RPM": np_, "ENG TORQUE": couple * F.LB_PI, "GENERAL ENG THROTTLE LEVER POSITION": manette, "AIRSPEED INDICATED": vi, "GROUND VELOCITY": vs,
            "GENERAL ENG STARTER ACTIVE": dem, "TURB ENG IS IGNITING": etin, "GENERAL ENG COMBUSTION": comb, "CIRCUIT ON": elec, "FUELSYSTEM PUMP ACTIVE": 0}


# nom, état, sonie voulue dehors et dedans, films dehors et dedans
ETATS = [
    ("sous tension", etat(0, 0, comb=0), None, -47, None, "int_ventilation"),
    ("démarreur 12 %", etat(12, 30, dem=1, etin=1, comb=0), -37, -38, "ext_demarreur", "int_demarreur"),
    ("juste avant 16.9 %", etat(16.9, 60, dem=1, etin=1, comb=0), -36, -38, "ext_demarreur", "int_demarreur"),
    ("allumé 18 %", etat(18, 70, 0.2, dem=1, etin=1), -29.5, -36, "ext_allumage", None),
    ("montée 33 %", etat(33, 150, 0.5, dem=1, etin=1), -28, -34, "ext_montee", "int_montee"),
    ("montée 47 %", etat(47, 290, 0.8), -27, -33, "ext_drapeau", "int_drapeau"),
    ("ralenti", etat(58.6, 1158, 2.4), -25, -31, ("ext_ralenti_1", "ext_ralenti_2"), "int_ralenti"),
    ("roulage", etat(64, 1400, 4, 4, vs=12), -23.5, -29, "ext_roulage", None),
    ("couple 10 %", etat(81.5, 1907, 10, 10), -22.5, -26, None, None),
    ("couple 20 %", etat(85.1, 1925, 20, 20), -22, -25, None, None),
    ("couple 50 %", etat(90.7, 1925, 50, 50), -20, -22.5, None, None),
    ("couple 100 %", etat(96.9, 1925, 100, 100), -18.5, -19.5, ("ext_decollage_1", "ext_decollage_2"), ("int_decollage", "int_montee_vol")),
    ("montée 124 kt", etat(99, 1925, 100, 100, vi=124), -18.5, -19.5, None, "int_montee_vol"),
    ("croisière 220 kt", etat(100, 1925, 90, 90, vi=220), -18.5, -20, None, "int_montee_vol"),
    ("descente 180 kt", etat(75, 1925, 5, 5, vi=180), -23, -26, None, None),
    ("finale 90 kt", etat(87, 1925, 30, 30, vi=90), -21, -24, None, "int_approche"),
    ("inversion", etat(81, 1866, 9.3, -25, vs=60), -17, -20, "inversion", None),
]


def film(nom):
    if nom is None:
        return None
    if nom == "inversion":
        return a_sonie(films.inversion_ext())
    return moyenne(*nom) if isinstance(nom, tuple) else a_sonie(films.tiers(nom))


def main():
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        w = F.calculer(ecrire=False)
    for vue, i in (("Outside", 2), ("Inside", 3)):
        print("\n=== %s   (niveaux dans le jeu ; ligne « film » : film ramené à la sonie calculée)" % ("DEHORS" if vue == "Outside" else "DEDANS"))
        print("%-20s %6s %6s | %s" % ("", "voulu", "calc.", " ".join("%4d" % round(c) for c in C29)))
        for e in ETATS:
            b, k, d = melange(w, e[1], vue)
            print("%-20s %6s %6.1f | %s   %s" % (e[0], e[i], k, " ".join("%4.0f" % v for v in b), " ".join("%s %.0f" % (n.replace("_ext", "").replace("_int", ""), v) for n, v in sorted(d, key=lambda z: -z[1])[:5])))
            f = film(e[i + 2])
            if f is not None:
                f = f + k
                ecart = b - f
                print("%-20s %6s %6s | %s   écart moyen %.1f dB de 62 à 6 300 Hz" % ("   film", "", "", " ".join("%4.0f" % v for v in f), np.mean(np.abs(ecart[4:25]))))


if __name__ == "__main__":
    main()
