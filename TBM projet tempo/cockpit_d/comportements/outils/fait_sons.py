# -*- coding: utf-8 -*-
"""Bruits des commandes, calculés (aucun enregistrement) : sons/clic_*.wav et sons_de_clic.xml, d'après les noms que le poste envoie vraiment.

    python outils/fait_sons.py

Un bruit = quelques chocs très courts, chacun fait de souffle filtré et de résonances amorties ; frottement en plus pour ce qui glisse. À écouter dans le jeu : rien n'a été réglé à l'oreille."""
import collections, os, re, sys, wave
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"; sys.path.insert(0, ICI + "outils"); F = 44100

# classe : (description, crête dB, durée s, [chocs : instant ms, force, durée du souffle ms, coupe-bas Hz], [résonances : Hz, amortissement ms, part], frottement (début ms, fin ms, force))
CLASSES = {
    ("Switch", 1): ("levier métallique à crans", -13, .16, [(0, .25, 1.0, 1800), (17, 1., .9, 1500), (31, .22, .8, 2500)], [(310, 14, .5), (1650, 9, .5), (3150, 6, .45), (5200, 4, .25)], None),
    ("Switch", 2): ("bascule plate", -17, .11, [(0, .3, .7, 2500), (9, 1., .7, 2200)], [(620, 8, .35), (2350, 5, .5), (4400, 3, .3)], None),
    ("Button", 1): ("poussoir métallique", -18, .10, [(0, 1., .8, 1800), (12, .35, .6, 2500)], [(720, 8, .4), (2100, 5, .45), (3900, 3, .25)], None),
    ("Button", 3): ("poussoir lumineux", -20, .09, [(0, 1., .7, 1600)], [(860, 7, .45), (1900, 5, .4), (3300, 3, .2)], None),
    ("Button", 4): ("touche de cadre d'écran", -23, .07, [(0, 1., .5, 1500)], [(1250, 5, .5), (2700, 3, .35)], None),
    ("Button", 8): ("disjoncteur", -14, .15, [(0, .35, .8, 1500), (13, 1., .8, 1300)], [(430, 11, .5), (1380, 8, .5), (2900, 5, .4), (4700, 3, .2)], None),
    ("Button", 12): ("verrou de trappe", -14, .22, [(0, 1., 1.6, 700), (40, .5, 1.2, 900)], [(180, 24, .6), (640, 12, .5), (1900, 6, .3)], None),
    ("Knob", 5): ("molette lisse", -36, .05, [(0, 1., .5, 2200)], [(1800, 3, .3), (3600, 2, .2)], None),
    ("Knob", 6): ("molette à crans", -25, .06, [(0, 1., .5, 1800)], [(1450, 4, .45), (3100, 3, .35)], None),
    ("Knob", 7): ("rotacteur", -15, .16, [(0, .4, .9, 1400), (14, 1., .9, 1200)], [(260, 16, .55), (1100, 9, .5), (2600, 6, .35)], None),
    ("Knob", 12): ("commande de siège", -18, .18, [(0, 1., 1.4, 700), (28, .5, 1.2, 800)], [(150, 26, .6), (520, 12, .4), (1700, 5, .2)], None),
    ("Knob", 13): ("roue de compensateur", -33, .06, [(0, 1., .8, 900)], [(700, 5, .5), (1900, 3, .3)], None),
    ("Lever", 1): ("grand levier à crans", -14, .24, [(0, .4, 1.2, 1000), (22, 1., 1.3, 900)], [(140, 28, .7), (560, 14, .5), (1700, 7, .35)], (0, 22, .05)),
    ("Lever", 11): ("levier du train", -11, .30, [(0, .5, 1.4, 900), (34, 1., 1.6, 800), (60, .25, 1., 1500)], [(115, 34, .8), (480, 16, .5), (1500, 8, .35), (3200, 4, .2)], (4, 34, .06)),
    ("Lever", 12): ("poignée et tirette", -17, .26, [(0, .4, 1.2, 900), (60, 1., 1.4, 800)], [(170, 24, .6), (680, 11, .45), (2000, 5, .25)], (2, 60, .08)),
    ("Joystick", 1): ("chapeau du volant", -24, .06, [(0, 1., .5, 1900)], [(1500, 4, .45), (3300, 3, .3)], None),
}


def filtre_haut(x, fc): a = np.exp(-2 * np.pi * fc / F); X = np.fft.rfft(x, 2 * len(x)); w = np.fft.rfftfreq(2 * len(x), 1 / F); return np.fft.irfft(X * (w ** 2 / (w ** 2 + fc ** 2)), 2 * len(x))[:len(x)]


def bruit(classe, sens):
    """sens : 0 aller, 1 retour (un peu plus grave et plus faible, autre tirage)"""
    nom, crete, duree, chocs, modes, frotte = CLASSES[classe]; n = int(duree * F); y = np.zeros(n); g = np.random.default_rng(960 + 31 * sorted(CLASSES).index(classe) + sens); t = np.arange(n) / F; ton = 1. if sens == 0 else .93
    for ms, force, souffle, bas in chocs:
        i = int(ms * .001 * F); u = t[:n - i]; b = filtre_haut(g.standard_normal(len(u)) * np.exp(-u / (souffle * .001)), bas); b /= abs(b).max() + 1e-12; r = sum(p * np.sin(2 * np.pi * f * ton * u * (1 + .004 * g.standard_normal()) + g.uniform(0, .6)) * np.exp(-u / (am * .001)) for f, am, p in modes); y[i:] += force * (.55 * b + r * np.minimum(1, u / .00025))
    if frotte: a, z, f = frotte; m = (t >= a * .001) & (t <= z * .001); y[m] += filtre_haut(g.standard_normal(n), 900)[m] * f * np.sin(np.pi * (t[m] - a * .001) / ((z - a) * .001))
    k = int(.004 * F); y[-k:] *= np.linspace(1, 0, k); y -= y.mean(); return y / abs(y).max() * 10 ** ((crete - (2 if sens else 0)) / 20)


def principal():
    import simu as S
    C, _ = S.charge(ICI + "essai/TOUT.xml"); noms = sorted({s for q in C.values() for s in q.sons}); os.makedirs(ICI + "sons", exist_ok=True); L, faits, manque = [], {}, set()
    for s in noms:
        m = re.fullmatch(r"([A-Z]+)_([A-Za-z]+)_TYPE_(\w+?)_(Forward|Backward)", s)
        if not m: continue          # le nom sans suffixe part dans les deux sens, en plus des deux autres : le déclarer doublerait le bruit
        cl = (m.group(2), int(m.group(3))); sens = m.group(4) == "Backward"
        if cl not in CLASSES: manque.add(cl); continue
        f = "clic_%s_%02d_%s" % (cl[0].lower(), cl[1], "retour" if sens else "aller")
        if f not in faits:
            y = bruit(cl, int(sens)); w = wave.open(ICI + "sons/%s.wav.neuf" % f, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()); w.close(); os.replace(ICI + "sons/%s.wav.neuf" % f, ICI + "sons/%s.wav" % f); faits[f] = (CLASSES[cl][0], len(y) / F, 20 * np.log10(abs(y).max()))
        L.append('\t\t<Sound WwiseData="false" WwiseEvent="%s" FileName="%s" ViewPoint="Inside"/>' % (s, f))
    x = ['<?xml version="1.0" encoding="utf-8"?>', "<!-- Bruits des commandes du poste, écrit par cockpit_d/comportements/outils/fait_sons.py. À mettre dans sound/sound.xml de la pièce du poste, avec les wav de comportements/sons à côté. Jamais essayé dans le jeu. -->", '<SoundInfo Version="1.0">', "\t<WwisePackages>", '\t\t<MainPackage Name="Rays_TBM960"/>', "\t</WwisePackages>", "\t<AnimationSounds>"] + L + ["\t</AnimationSounds>", "</SoundInfo>"]
    open(ICI + "sons_de_clic.xml.neuf", "w", encoding="utf-8", newline="\n").write("\n".join(x) + "\n"); os.replace(ICI + "sons_de_clic.xml.neuf", ICI + "sons_de_clic.xml"); muets = sorted(i for i, q in C.items() if q.clic and not q.sons)
    print("%d noms envoyés, %d déclarés, %d wav ; classes sans bruit : %s ; commandes sans événement de son : %d" % (len(noms), len(L), len(faits), sorted(manque) or "aucune", len(muets)))
    for f, (d, s, c) in faits.items(): print("  %-26s %-26s %.2f s crête %.0f dB" % (f, d, s, c))
    return manque


if __name__ == "__main__": sys.exit(1 if principal() else 0)
