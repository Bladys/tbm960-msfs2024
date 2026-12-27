# -*- coding: utf-8 -*-
"""TBM 960 : contrôle les wav et le sound.xml, puis joue un vol complet en temps comprimé.

    venv\\Scripts\\python.exe -X utf8 sons\\src\\verifier_sons.py [--variantes]

Le programme relit seulement les fichiers livrés (wav, sound.xml) et les pages officielles
rangées dans refs\\sondoc et sons\\doc ; il ne connaît rien des réglages de faire_sons.py.
Il écrit essai\\vol_dedans.wav, essai\\vol_dehors.wav, essai\\vol_spectre.png et essai\\controles.txt.

Le simulateur est imité avec ses règles écrites (états du moteur, plages, volume 50 = -3 dB).
Suppositions, faute de documentation : interpolation linéaire entre les points des courbes,
caméra extérieure à 20 m, niveau divisé par deux quand la distance double au-delà de
FullScaleDistance, ambiance de fond à -50 LUFS pour mesurer les sauts de niveau.
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

import numpy as np

from commun import (FE, HAUTEUR_MAX, HAUTEUR_MIN, db, ecrire_wav, gain_k, gain_volume, lire_wav, ponderer_k,
                    sonie_glissante, valeur_courbe)

ICI = os.path.dirname(os.path.abspath(__file__))
SONS = os.path.dirname(ICI)
DOSSIER = os.path.join(SONS, "sortie", "sound")
ESSAI = os.path.join(SONS, "essai")
DOC = os.path.join(os.path.dirname(SONS), "refs", "sondoc")
DOC2 = os.path.join(SONS, "doc")

LIGNES, ECHECS = [], []


def dire(texte=""):
    print(texte)
    LIGNES.append(texte)


def controle(nom, ok, detail=""):
    dire("%-7s %s%s" % ("RÉUSSI" if ok else "ÉCHEC", nom, " : " + detail if detail else ""))
    if not ok:
        ECHECS.append(nom)
    return ok


def lire(chemin):
    with open(chemin, encoding="utf-8") as f:
        return f.read()


# ================================================================ règles officielles
def regles():
    """Listes fermées, extraites des pages officielles et non recopiées à la main."""
    page = lire(os.path.join(DOC, "wave-data-sound-properties.txt"))
    table = page.split("WwiseEvent Names |", 1)[1].split("NOTE - Engine Sounds", 1)[0]
    slots, a_definir = {}, set()
    for ligne in table.splitlines()[1:]:
        c = [x.strip() for x in ligne.split("|")]
        if len(c) < 4:
            continue
        nom = re.sub(r"[^A-Za-z0-9_]", "", c[0])
        sections = set(re.findall(r"<(\w+)>", c[2]))
        if nom.startswith("engN"):
            noms = [nom.replace("engN", "eng%d" % i) for i in range(1, 17)]
        elif nom.endswith("_N"):
            noms = [nom[:-1] + "%02d" % i for i in range(1, 13)]
        else:
            noms = [nom]
        for n in noms:
            slots[n] = sections
            if "defined" in c[1]:
                a_definir.add(n)
    legacy = lire(os.path.join(DOC, "legacy-sound.txt"))
    refuses = set(re.findall(r"^\[([A-Z_]+)", legacy.split("are not supported by Microsoft Flight Simulator 2024:", 1)[1]
                             .split("\n###", 1)[0], re.M))
    prop = lire(os.path.join(DOC, "sound-xml-properties.txt"))
    noms_attr = lambda t: set(re.findall(r"^([A-Z][A-Za-z0-9]+) \| ", t, re.M)) - {"Attribute"}
    universels = noms_attr(prop.split("Universal Attributes#", 1)[1].split("##### <Sound> <SimVarSounds>#", 1)[0])
    simvar = noms_attr(prop.split("##### <Sound> <SimVarSounds>#", 1)[1].split("#### <Range />#", 1)[0])
    wave_ = noms_attr(page.split('WwiseData="False" Specific Sound Attributes#', 1)[1].split("#### <PitchCurve>#", 1)[0])
    boucles = dict(re.findall(r"^(\w+) \| .*? \| \w+ \| (Loop|OneShot) \|", prop, re.M))
    return dict(slots=slots, a_definir=a_definir, refuses=refuses, universels=universels, simvar=simvar, wave=wave_,
                boucles=boucles)


def unite_officielle(nom):
    """Unité de la SimVar dans les pages officielles, ou None si la variable n'y est pas."""
    unites = r"(Percent Over 100|Percent|RPM|Knots|Bool|Number|Radians|Feet per second|Foot pounds|Enum)"
    for chemin in sorted(glob.glob(os.path.join(DOC2, "*variables*.txt"))):
        texte = lire(chemin)
        m = re.search(r"^%s \| " % re.escape(nom), texte, re.M)
        if m:
            u = re.search(r"\| *%s *(?:\(.*?\))? *\|" % unites, texte[m.start():m.start() + 2500], re.S)
            return u.group(1) if u else "?"
    return None


# ================================================================= lecture du sound.xml
def lire_sons(regle):
    racine = ET.parse(os.path.join(DOSSIER, "sound.xml")).getroot()
    sons = []
    for section in racine:
        for e in section:
            s = dict(section=section.tag, slot=e.get("WwiseEvent"), fichiers=e.get("FileName", "").split(","),
                     vue=e.get("ViewPoint", "All"), e=e, plages=[], conditions=[], hauteur=None, volume=None)
            borne = lambda r: (float(r.get("LowerBound", "-inf")), float(r.get("UpperBound", "inf")))
            cle = lambda r: (r.get("SimVar"), int(r.get("Index", "0")))
            for r in e:
                if r.tag == "Range":
                    s["plages"].append(borne(r))
                elif r.tag == "Requires":
                    s["conditions"].append((cle(r), [borne(x) for x in r.findall("Range")]))
                elif r.tag in ("PitchCurve", "VolumeCurve"):
                    pts = [(float(p.get("SimValue")), float(p.get("Output"))) for p in r.findall("Point")]
                    s["hauteur" if r.tag == "PitchCurve" else "volume"] = (cle(r), pts)
            s["variable"] = cle(e) if e.get("SimVar") else None
            c = e.get("Continuous")
            if c is not None:
                s["boucle"] = c.lower() == "true"
            elif s["slot"] in regle["boucles"]:
                s["boucle"] = regle["boucles"][s["slot"]] == "Loop"
            else:
                s["boucle"] = s["slot"] == "GROUND_ROLL" or s["slot"].endswith("_SCRAPE")
            s["fondu"] = float(e.get("FadeOutTime", "0.015"))
            s["portee"] = float(e.get("FullScaleDistance", "0"))
            s["retard"] = float(e.get("ContinuousStopDelay", "0"))
            sons.append(s)
    return racine, sons


# =========================================================================== (a) wav
def controle_wav(sons):
    dire("\n(a) FORMAT, NIVEAUX ET RACCORDS")
    boucle = {f: s["boucle"] for s in sons for f in s["fichiers"]}
    ondes, pires = {}, dict(crete=(-99, ""), moyenne=(0, ""), pas=(0, ""), clic=(-99, ""), fin=(0, ""), tete=(9, ""))
    formats = []
    for chemin in sorted(glob.glob(os.path.join(DOSSIER, "*.wav"))):
        nom = os.path.basename(chemin)[:-4]
        infos, x = lire_wav(chemin)
        ondes[nom] = x
        if infos != (1, 2, FE, "NONE"):
            formats.append(nom)
        pires["crete"] = max(pires["crete"], (float(db(np.max(np.abs(x)))), nom))
        pires["moyenne"] = max(pires["moyenne"], (abs(float(np.mean(x, dtype=np.float64))), nom))
        if boucle.get(nom):
            # Raccord : on joue la boucle deux fois et on cherche un clic autour du point de bouclage.
            d = np.abs(np.diff(x))
            pires["pas"] = max(pires["pas"], (float(abs(x[0] - x[-1]) / np.max(d)), nom))
            deux = np.concatenate([x, x]).astype(np.float64)
            y = np.diff(deux, 3) ** 2                    # dérivée troisième : un clic y ressort fortement
            m = 64
            c = np.concatenate([[0], np.cumsum(y)])
            e = (c[m:] - c[:-m]) / m
            couture = np.max(e[x.size - m - 3:x.size + 1])
            ailleurs = np.max(e[:x.size - m - 3])
            pires["clic"] = max(pires["clic"], (float(10 * np.log10((couture + 1e-20) / (ailleurs + 1e-20))), nom))
        else:
            silence = int(np.argmax(np.abs(x) > 0.001)) / FE
            pires["tete"] = min(pires["tete"], (silence, nom))
            pires["fin"] = max(pires["fin"], (float(np.max(np.abs(x[-20:]))), nom))
    nb = sum(1 for n in ondes if boucle.get(n))
    controle("mono, 16 bits, 44 100 Hz, non compressé", not formats, "%d fichiers %s" % (len(ondes), formats or ""))
    controle("crête au plus à -1 dBFS", pires["crete"][0] <= -1, "la plus haute %.1f dBFS (%s)" % pires["crete"])
    controle("valeur moyenne nulle", pires["moyenne"][0] < 1e-4, "la plus forte %.6f (%s)" % pires["moyenne"])
    controle("raccord des %d boucles : dernier au premier échantillon" % nb, pires["pas"][0] <= 1,
             "au pire %.0f %% du plus grand pas interne (%s)" % (100 * pires["pas"][0], pires["pas"][1]))
    controle("aucun clic au point de bouclage, boucle jouée deux fois", pires["clic"][0] <= 0,
             "au pire %+.1f dB par rapport au reste de la boucle (%s)" % pires["clic"])
    controle("sons uniques : 0,1 s de silence en tête, fin à zéro", pires["tete"][0] >= 0.1 and pires["fin"][0] < 0.002,
             "tête %.3f s (%s), fin %.4f (%s)" % (pires["tete"] + pires["fin"]))
    return ondes


# =========================================================================== lecture
def lire_onde(x, pos, boucle):
    """Lecture à vitesse variable, interpolation cubique."""
    n = x.size
    bord = np.concatenate([x[-1:], x, x[:2]]) if boucle else np.concatenate([[0], x, [0, 0]])
    i = pos.astype(np.int64)
    f = (pos - i).astype(np.float32)
    a, b, c, d = bord[i], bord[i + 1], bord[i + 2], bord[i + 3]
    return b + 0.5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))


def boucle_a(x, hauteur, duree):
    pos = (np.arange(int(duree * FE)) * hauteur) % x.size
    return lire_onde(x, pos, True)


def raie(y, f1, f2):
    """Fréquence (Hz) et niveau (dBFS) de la raie la plus forte entre f1 et f2."""
    n = 1 << 21
    w = np.hanning(y.size)
    S = np.abs(np.fft.rfft(y * w, n)) * 2 / np.sum(w)
    f = np.fft.rfftfreq(n, 1 / FE)
    i = np.where((f >= f1) & (f <= f2))[0]
    k = i[np.argmax(S[i])]
    return f[k], float(db(S[k]))


# ========================================================================= (b) raies
def controle_raies(sons, ondes):
    dire("\n(b) RAIES ATTENDUES, APRÈS APPLICATION DES COURBES DE HAUTEUR")
    for slot, var, essais, rapport_f, largeur, tol in (
            ("Propeller", "PROP RPM", (1100, 1925), lambda r: r / 60 * 5, 0.22, 0.25),
            ("JetWhine", "TURB ENG N1", (30, 58.5, 85), lambda ng: ng / 100 * 37468 / 60 * 16, 0.05, 12)):
        for s in [s for s in sons if s["slot"] == slot]:
            for v in essais:
                h = float(np.clip(valeur_courbe(s["hauteur"][1], v), HAUTEUR_MIN, HAUTEUR_MAX))
                y = boucle_a(ondes[s["fichiers"][0]], h, 8.0)
                attendu = rapport_f(v)
                f, niv = raie(y, attendu * (1 - largeur), attendu * (1 + largeur))
                suite = ""
                if slot == "Propeller":
                    suite = ", harmoniques " + " ".join(
                        "%.1f Hz %+.0f dB" % ((lambda r: (r[0], r[1] - niv))(raie(y, k * attendu - 12, k * attendu + 12)))
                        for k in (2, 3, 4))
                controle("%s, %s = %g" % (s["fichiers"][0], var, v), abs(f - attendu) <= tol and s["hauteur"][0][0] == var,
                         "attendu %.1f Hz, trouvé %.1f Hz%s" % (attendu, f, suite))


# =========================================================================== (c) xml
def controle_xml(racine, sons, regle, ondes):
    dire("\n(c) SOUND.XML COMPARÉ À LA DOCUMENTATION")
    controle("listes officielles lues", len(regle["slots"]) > 150 and len(regle["refuses"]) >= 8,
             "%d emplacements, %d attributs, %d sons déclarés non pris en charge" % (
                 len(regle["slots"]), len(regle["universels"] | regle["simvar"] | regle["wave"]), len(regle["refuses"])))
    controle("XML bien formé, racine SoundInfo", racine.tag == "SoundInfo" and racine.get("Version") == "1.0",
             "%d sons" % len(sons))
    faux = [s["slot"] for s in sons if s["section"] not in regle["slots"].get(s["slot"], ())]
    controle("chaque emplacement est dans la liste fermée et dans une section permise", not faux, " ".join(faux))
    controle("aucun emplacement déclaré non pris en charge", not [s for s in sons if s["slot"] in regle["refuses"]])
    permis = {"Sound": None, "Range": {"LowerBound", "UpperBound"}, "Requires": {"SimVar", "Units", "Index"},
              "PitchCurve": {"SimVar", "Units", "Index"}, "VolumeCurve": {"SimVar", "Units", "Index"},
              "Point": {"SimValue", "Output"}}
    faux = []
    for s in sons:
        ok = regle["universels"] | regle["wave"] | (regle["simvar"] if s["section"] == "SimVarSounds" else set())
        faux += [s["slot"] + "." + a for a in s["e"].attrib if a not in ok]
        for r in s["e"].iter():
            if r is s["e"]:
                continue
            if r.tag not in permis or set(r.attrib) - permis[r.tag]:
                faux.append(s["slot"] + "/" + r.tag)
            if r.tag in ("Range", "Requires") and s["section"] != "SimVarSounds":
                faux.append(s["slot"] + "/" + r.tag + " hors SimVarSounds")
        if s["e"].get("WwiseData") != "false" or s["vue"] not in ("Inside", "Outside", "All"):
            faux.append(s["slot"] + " WwiseData ou ViewPoint")
        if s["slot"] in regle["a_definir"] and s["e"].get("Continuous") is None:
            faux.append(s["slot"] + " sans Continuous")
        if "FadeOutTime" in s["e"].attrib and s["e"].get("FadeOutType") not in ("1", "2", "3"):
            faux.append(s["slot"] + " FadeOutTime sans FadeOutType")
    controle("balises et attributs tous documentés, Continuous présent où il est demandé", not faux, " ".join(faux))
    cites = {f for s in sons for f in s["fichiers"]}
    controle("tout fichier cité existe, tout fichier présent est cité", cites == set(ondes),
             "%d fichiers %s" % (len(ondes), sorted(cites ^ set(ondes)) or ""))
    paires = [(s["slot"], v) for s in sons for v in (("Inside", "Outside") if s["vue"] == "All" else (s["vue"],))]
    controle("un seul son par emplacement et par point de vue", len(paires) == len(set(paires)))
    faux, noms, admis = [], set(), set()
    exemples = lire(os.path.join(DOC, "sound-xml-examples.txt")).upper()
    for e in racine.iter():
        if e.get("SimVar"):
            noms.add(e.get("SimVar"))
            u = unite_officielle(e.get("SimVar"))
            if u is None or u.upper() != e.get("Units", "").upper():
                couple = 'SimVar="%s" Units="%s"' % (e.get("SimVar"), e.get("Units"))
                if u is not None and couple.upper() in exemples:
                    admis.add("%s en %s" % (e.get("SimVar"), e.get("Units").lower()))
                else:
                    faux.append("%s : %s, page officielle : %s" % (e.get("SimVar"), e.get("Units"), u))
    controle("variables et unités conformes aux pages officielles", not faux, "%d variables%s%s" % (
        len(noms), " ; ".join([""] + faux), " (d'après l'exemple officiel : %s)" % ", ".join(sorted(admis)) if admis else ""))
    faux = []
    for s in sons:
        for quoi, bas, haut, nmax in (("hauteur", HAUTEUR_MIN, HAUTEUR_MAX, 2), ("volume", 0, 100, 8)):
            if s[quoi]:
                v, o = np.array(s[quoi][1]).T
                if np.any(np.diff(v) <= 0) or o.min() < bas or o.max() > haut or v.size > nmax:
                    faux.append(s["slot"] + " " + quoi)
    controle("courbes croissantes en valeur, sorties dans les limites, 2 et 8 points au plus (ancien format)", not faux,
             " ".join(faux))
    vide = ET.parse(os.path.join(SONS, "sortie", "preset_sound", "sound.xml")).getroot()
    controle("sound.xml vide du preset, avec AutoMerge", vide.tag == "SoundInfo" and vide.get("AutoMerge") == "1" and not len(vide))


# ======================================================================== (d) le vol
FC = 100                     # pas des variables : 10 ms
DUREE = 90.0
ETAPES = [(0, "Arrêt"), (3, "Démarrage"), (17, "Ralenti sol"), (24, "Mise en puissance"), (29, "Décollage"),
          (34, "Montée"), (50, "Croisière"), (60, "Réduction"), (64, "Approche : volets, train"), (76, "Toucher"),
          (77.6, "Inversion"), (80.2, "Ralenti"), (81.5, "Arrêt moteur")]
CHOCS = {"toucher de roue": [(75.9, 76.7), (77.1, 77.8)], "porte": [(0.8, 2.2), (88.2, 89.5)]}

DEMARRAGE = """0 0 0 0;3 1 7 0;4 8 9.3 0;5 16 11.2 0;6 22 12.5 0;8 33 14.1 0;10 47 14.8 0;11 56 16.1 0;13 76 19.1 0;
15 94 21.3 0;18 123 25 2;20 140 27.8 4;22 153 30.4 4;25 184 34.2 6;28 215 38.3 7;30 239 42.5 10;32.5 270 47.2 13;
34 295 50.8 16;36 345 55.2 21;37 370 58 24;40 390 57.9 22;44 430 57.8 20;48 525 57.7 17;50 615 57.7 14;52 780 57.8 8;
55 1010 57.8 4;58 1070 57.9 4;60 1100 57.9 3"""
PUISSANCE = """0 1120 58 3;1 1165 61.4 4;2 1265 67 7;3 1480 75 13;4 1680 79.2 12;5 1795 80.9 14;5.5 1890 83.7 18;
6 1950 87.5 42;7 1940 88.8 45;8 1935 91.1 64;10 1930 92.3 74;11 1930 93.1 80;16 1925 95.5 100"""
ARRET = """0 1130 59.1;0.6 1080 51.5;1.1 925 45.8;1.6 700 40.5;2.1 525 36.7;2.6 340 33.5;3.4 256 29.8;4.8 160 24;
6.8 106 18.9;8.8 79 15.5;10.8 64 12.9;14.3 46 9;20.3 34 5;26.3 18 2.5;32.3 11 1;37.3 4 0;40 0 0"""


def releve(texte):
    return np.array([[float(v) for v in l.split()] for l in texte.replace("\n", "").split(";")])


def vol(allumage_a="combustion"):
    """Variables du vol, toutes les 10 ms. Régimes relevés sur films : démarrage 60 s ramenées à 14, arrêt 40 s à 8."""
    t = np.arange(int(DUREE * FC) + 1) / FC
    d, p, a = releve(DEMARRAGE), releve(PUISSANCE), releve(ARRET)
    td, tp = 3 + d[:, 0] * 14 / 60, 24 + p[:, 0] * 5 / 16
    ta = 81.5 + np.where(a[:, 0] <= 4.8, a[:, 0], 4.8 + (a[:, 0] - 4.8) * 3.2 / 35.2)
    suite = {1: [(60, 1925), (74, 1920), (75, 1800), (76, 1385), (77.2, 1215), (78.2, 1900), (79.4, 1900), (80.4, 1250), (81.2, 1130)],
             2: [(36, 96.5), (48, 96.5), (52, 92), (60, 92), (63, 76), (65, 84), (74, 84.5), (75, 76), (76, 63.3), (77.2, 60),
                 (78.2, 87), (79.4, 87), (80.4, 62), (81.2, 59.1)],
             3: [(48, 100), (52, 80), (60, 80), (63, 10), (65, 22), (74, 22), (75, 8), (76, 0), (77.2, 2), (78.2, 27), (79.4, 27),
                 (80.4, 3), (81.5, 4), (81.9, 0)]}
    r = {}
    for col, nom in ((1, ("PROP RPM", 1)), (2, ("TURB ENG N1", 1)), (3, ("TURB ENG MAX TORQUE PERCENT", 1))):
        x = list(td) + list(tp) + [q[0] for q in suite[col]] + (list(ta) if col < 3 else [])
        y = list(d[:, col]) + list(p[:, col]) + [q[1] for q in suite[col]] + (list(a[:, col]) if col < 3 else [])
        r[nom] = np.interp(t, x, y)
    r[("ENG TORQUE", 1)] = 24.42 * r[("TURB ENG MAX TORQUE PERCENT", 1)]      # livres-pied
    ligne = lambda pts: np.interp(t, *np.array(pts, float).T)
    entre = lambda a_, b_: ((t >= a_) & (t < b_)).astype(float)
    r[("AIRSPEED INDICATED", 0)] = ligne([(24, 0), (27, 20), (29, 40), (34, 85), (36, 110), (48, 170), (52, 195), (60, 200),
                                          (64, 165), (70, 120), (75, 88), (76, 80), (79.4, 40), (81, 5), (82, 0)])
    r[("GROUND VELOCITY", 0)] = ligne([(18, 0), (19, 8), (22, 8), (23, 0), (24, 0), (27, 20), (29, 40), (34, 85), (48, 175),
                                       (60, 210), (76, 78), (79.4, 38), (81, 5), (81.6, 0)])
    r[("SIM ON GROUND", 0)] = 1 - entre(34, 76)
    r[("GENERAL ENG THROTTLE LEVER POSITION", 1)] = ligne([(24, 0), (28, 100), (49, 100), (51, 85), (60, 85), (62, 10), (65, 35),
                                                           (74, 35), (75, 0), (77.4, 0), (77.6, -22), (79.3, -22), (79.6, 0)])
    r[("GEAR TOTAL PCT EXTENDED", 0)] = ligne([(36, 100), (41, 0), (66, 0), (71, 100)])
    r[("TRAILING EDGE FLAPS LEFT PERCENT", 0)] = ligne([(21, 0), (23, 29.4), (41.5, 29.4), (43.5, 0), (64.5, 0), (66.5, 29.4),
                                                        (71.5, 29.4), (74, 100)])
    r[("FUELSYSTEM PUMP ACTIVE", 1)] = entre(2.2, 13)
    r[("INTERACTIVE POINT OPEN", 1)] = ligne([(0, 0.8), (1.6, 0)])            # porte pilote refermée avant le départ
    r[("INTERACTIVE POINT GOAL", 1)] = np.zeros(t.size)
    r[("INTERACTIVE POINT OPEN", 0)] = ligne([(88.3, 0), (95, 0.96)])         # porte de cabine ouverte à la fin
    r[("INTERACTIVE POINT GOAL", 0)] = entre(88.3, 999)
    r[("STALL WARNING", 0)] = r[("OVERSPEED WARNING", 0)] = np.zeros(t.size)
    debut_on = 3 + 10.5 * 14 / 60 if allumage_a == "combustion" else 3 + 32.5 * 14 / 60
    r["etat"] = np.where((t >= 3) & (t < debut_on), 1, np.where((t >= debut_on) & (t < 81.5), 2, 0))
    r["roues"] = {"LEFT_TOUCHDOWN": 76.0, "RIGHT_TOUCHDOWN": 76.08, "CENTER_TOUCHDOWN": 77.2}
    return t, r


def commande(s, t, r):
    """Moments où le son doit jouer, selon la section et l'emplacement."""
    etat = r["etat"]
    if s["section"] == "EngineSoundPresets":
        avant = np.concatenate([etat[:1], etat[:-1]])
        return {"JetWhine": np.ones(t.size, bool), "NonCombustion": etat == 0, "Starter": etat == 1,
                "Combustion": etat == 2, "Propeller": etat == 2, "CombustionStart": (avant == 1) & (etat == 2),
                "Shutdown": (avant == 2) & (etat == 0)}[s["slot"]]
    if s["slot"] in r["roues"]:
        return np.abs(t - r["roues"][s["slot"]]) < 0.006
    if s["slot"] == "GROUND_ROLL":
        return r[("SIM ON GROUND", 0)] > 0.5
    if s["slot"] == "STALL_WARNING":
        return r[("STALL WARNING", 0)] > 0.5
    if s["slot"] == "OVERSPEED_WARNING_SOUND":
        return r[("OVERSPEED WARNING", 0)] > 0.5
    v = r[s["variable"]]
    dans = lambda v_, plages: np.any([(v_ >= a) & (v_ <= b) for a, b in plages], axis=0)
    if s["plages"]:
        ok = dans(v, s["plages"])
    else:                                              # sans plage : joue tant que la valeur change
        bouge = np.concatenate([[False], np.abs(np.diff(v)) > 1e-9])
        n = max(1, int(round(s["retard"] * FC)))
        ok = np.convolve(bouge, np.ones(n + 1))[:t.size] > 0
    for cle, plages in s["conditions"]:
        ok = ok & dans(r[cle], plages)
    return ok


def melanger(sons, ondes, vue, t, r, loi="puissance"):
    n = int(DUREE * FE)
    mix = np.zeros(n, np.float32)
    distance = 20.0 if vue == "Outside" else 4.6
    for s in sons:
        if s["vue"] not in (vue, "All"):
            continue
        joue = commande(s, t, r)
        if not joue.any():
            continue
        x = ondes[s["fichiers"][0]]
        h = np.ones(t.size) if not s["hauteur"] else np.clip(valeur_courbe(s["hauteur"][1], r[s["hauteur"][0]]), HAUTEUR_MIN, HAUTEUR_MAX)
        g = np.ones(t.size) if not s["volume"] else gain_volume(valeur_courbe(s["volume"][1], r[s["volume"][0]]), loi)
        if s["portee"] > 0:
            g = g * min(1.0, s["portee"] / distance)
        debuts = np.where(joue & ~np.concatenate([[False], joue[:-1]]))[0]
        for i0 in debuts:
            arret = np.where(~joue[i0:])[0]
            i1 = i0 + arret[0] if arret.size else t.size
            if s["boucle"]:
                env = np.ones(t.size)
                q = np.arange(i1, t.size)
                env[q] = np.cos(np.pi / 2 * np.clip((q - i1) / FC / s["fondu"], 0, 1))
                fin = min(n, int((t[min(i1, t.size - 1)] + s["fondu"]) * FE)) if arret.size else n
            else:
                env = np.ones(t.size)                    # joué une fois, jusqu'au bout
                fin = min(n, int(t[i0] * FE) + x.size)
            debut, pos0 = int(t[i0] * FE), 0.0
            for a in range(debut, fin, 1 << 18):         # par morceaux, pour rester léger en mémoire
                b = min(fin, a + (1 << 18))
                ts = np.arange(a, b) / FE
                pas = np.interp(ts, t, h)
                pos = pos0 + np.concatenate([[0], np.cumsum(pas)])
                pos0, pos = pos[-1], pos[:-1]
                if s["boucle"]:
                    pos, pos0 = pos % x.size, pos0 % x.size
                else:
                    pos = np.minimum(pos, x.size - 1)
                mix[a:b] += lire_onde(x, pos, s["boucle"]) * np.interp(ts, t, g * env).astype(np.float32)
    return mix


def octaves(y):
    """Niveau par octave, en dB relatifs au total."""
    S = np.abs(np.fft.rfft(y * np.hanning(y.size))) ** 2
    f = np.fft.rfftfreq(y.size, 1 / FE)
    bornes = [20, 60, 120, 250, 500, 1000, 2000, 4000, 8000, 16000]
    p = np.array([S[(f >= a) & (f < b)].sum() for a, b in zip(bornes, bornes[1:])])
    return 10 * np.log10(p / S[(f >= 20) & (f < 16000)].sum() + 1e-12)


def raies_dures(y):
    """Raies entre 2 et 5 kHz qui dépassent leur voisinage de plus de 8 dB, avec leur poids dans le son entier (pondération K)."""
    n = 8192
    w = np.hanning(n)
    P = np.mean([np.abs(np.fft.rfft(y[i:i + n] * w)) ** 2 for i in range(0, y.size - n, n // 2)], axis=0)
    f = np.fft.rfftfreq(n, 1 / FE)
    P = P * gain_k(f) ** 2
    trouve = []
    for k in np.where((f >= 2000) & (f <= 5000))[0]:
        autour = P[max(0, k - 60):k + 61]
        if P[k] == P[k - 4:k + 5].max() and P[k] > 10 ** 0.8 * np.median(autour):
            trouve.append((f[k], 10 * np.log10(P[k] / np.median(autour)), 10 * np.log10(P[k - 2:k + 3].sum() / P.sum())))
    return trouve


def sauts(yk):
    """Écart de niveau entre deux fenêtres de 50 ms qui se suivent, avec une ambiance de fond à -50 LUFS."""
    c = np.concatenate([[0], np.cumsum(yk ** 2)])
    m = int(0.05 * FE)
    i = np.arange(0, yk.size - 2 * m, m // 5)
    niveau = lambda k: 10 * np.log10((c[k + m] - c[k]) / m + 10 ** (-(50 - 0.691) / 10))
    return (i + m) / FE, np.abs(niveau(i + m) - niveau(i))


def controle_vol(sons, ondes, variantes):
    dire("\n(d) VOL COMPLET EN TEMPS COMPRIMÉ (%.0f s)" % DUREE)
    t, r = vol()
    noms = {"Inside": "dedans", "Outside": "dehors"}
    cibles = {("Inside", "ralenti sol"): -32, ("Inside", "plein gaz au sol"): -20, ("Inside", "croisière"): -23,
              ("Outside", "ralenti sol"): -25, ("Outside", "plein gaz au sol"): -19, ("Outside", "croisière"): -20}
    moments = {"ralenti sol": (17.2, 20.6), "plein gaz au sol": (30, 33.8), "croisière": (53, 59.5),
               "approche": (67, 73.5), "inversion": (78.2, 79.3)}
    mixes, courbes = {}, {}
    for vue in ("Inside", "Outside"):
        y = melanger(sons, ondes, vue, t, r)
        mixes[vue] = y
        yk = ponderer_k(y.astype(np.float64))
        courbes[vue] = sonie_glissante(yk, 0.4, 0.05)
        nom = noms[vue]
        dire("--- " + nom)
        controle("aucun écrêtage", np.max(np.abs(y)) < 10 ** (-1 / 20), "crête %.1f dBFS" % db(np.max(np.abs(y))))
        ecrire_wav(os.path.join(ESSAI, "vol_%s.wav" % nom), y)
        # Sauts de niveau en 50 ms, avec une ambiance de fond à -50 LUFS
        ts, saut = sauts(yk)
        hors = np.ones(ts.size, bool)
        for cause, fen in CHOCS.items():
            dedans_ = np.any([(ts >= a) & (ts <= b) for a, b in fen], axis=0)
            hors &= ~dedans_
            dire("        choc, %s : saut le plus fort %.1f dB" % (cause, saut[dedans_].max()))
        k = np.argmax(np.where(hors, saut, 0))
        controle("aucun saut de plus de 12 dB en 50 ms hors chocs (roues, portes)", saut[k] <= 12, "au pire %.1f dB à %.1f s" % (saut[k], ts[k]))
        for quoi, (a, b) in moments.items():
            z = yk[int(a * FE):int(b * FE)]
            lufs = -0.691 + 10 * np.log10(np.mean(z ** 2))
            zz = y[int(a * FE):int(b * FE)].astype(np.float64)
            o = octaves(zz)
            texte = "%.1f LUFS" % lufs
            if (vue, quoi) in cibles:
                controle("%s, %s à 2 près de la cible officielle" % (nom, quoi), abs(lufs - cibles[vue, quoi]) <= 2,
                         texte + " pour %d" % cibles[vue, quoi])
            else:
                dire("        %s, %s : %s" % (nom, quoi, texte))
            dire("        octaves (dB) " + " ".join("%4.0f" % v for v in o))
        a, b = moments["croisière"]
        court = sonie_glissante(yk[int(a * FE):int(b * FE)], 0.125, 0.02)[1]
        controle("croisière sans tremblement fatigant", np.std(court) < 1.2, "ondulation %.2f dB efficaces, %.1f dB d'écart total" % (
            np.std(court), np.ptp(court)))
        dures = []
        for quoi, (a, b) in moments.items():
            dures += [(quoi,) + d for d in raies_dures(y[int(a * FE):int(b * FE)].astype(np.float64)) if d[2] > -25]
        controle("aucune raie dure entre 2 et 5 kHz", not dures,
                 " ; ".join("%s %.0f Hz +%.0f dB, %.0f dB du total" % d for d in dures))
    # Alarmes : elles doivent ressortir du bruit de cabine au plein gaz dans leur bande
    y = mixes["Inside"][30 * FE:33 * FE].astype(np.float64)
    for s in [s for s in sons if s["section"] == "MiscellaneousSounds"]:
        a = np.tile(ondes[s["fichiers"][0]], 4)[:y.size].astype(np.float64)
        f = np.fft.rfftfreq(y.size, 1 / FE)
        bande = (f >= 500) & (f <= 2000)
        ecart = 10 * np.log10(np.sum(np.abs(np.fft.rfft(a))[bande] ** 2) / np.sum(np.abs(np.fft.rfft(y))[bande] ** 2))
        controle("%s ressort du bruit au plein gaz" % s["fichiers"][0], 6 <= ecart <= 25, "+%.0f dB entre 500 et 2 000 Hz" % ecart)
        crete = db(np.max(np.abs(a)) + np.max(np.abs(y)))
        controle("%s ajoutée au plein gaz n'écrête pas" % s["fichiers"][0], crete < 0, "au pire %.1f dBFS" % crete)
    if variantes:
        dire("--- si le simulateur ne suit pas nos suppositions")
        for titre, quand, loi in (("état « marche » donné seulement à la coupure du démarreur", "coupure", "puissance"),
                                  ("volume 50 lu comme -6 dB au lieu de -3", "combustion", "amplitude")):
            tv, rv = vol(quand)
            for vue in ("Inside", "Outside"):
                yk = ponderer_k(melanger(sons, ondes, vue, tv, rv, loi).astype(np.float64))
                ts, saut = sauts(yk)
                saut[np.any([(ts >= a) & (ts <= b) for fen in CHOCS.values() for a, b in fen], axis=0)] = 0
                dire("        %s, %s : saut le plus fort %.1f dB ; " % (titre, noms[vue], saut.max()) + ", ".join(
                    "%s %.1f" % (q, -0.691 + 10 * np.log10(np.mean(yk[int(a * FE):int(b * FE)] ** 2)))
                    for q, (a, b) in moments.items()) + " LUFS")
    return mixes, courbes, cibles, moments


# ============================================================================= image
def spectre(y, colonnes, bandes):
    """Puissance par bande étroite (échelle logarithmique) et par colonne de temps, en dBFS."""
    n = 8192
    w = np.hanning(n)
    y = np.concatenate([np.zeros(n // 2), y, np.zeros(n)])
    f = np.fft.rfftfreq(n, 1 / FE)
    sortie = np.zeros((bandes.size - 1, colonnes), np.float32)
    for c in range(colonnes):
        i = int(c * (y.size - 1.5 * n) / colonnes)
        P = np.abs(np.fft.rfft(y[i:i + n] * w)) ** 2 * 2 / np.sum(w) ** 2
        cumul = np.concatenate([[0], np.cumsum(P)])
        bords = np.interp(bandes, np.concatenate([f - f[1] / 2, [f[-1] + f[1] / 2]]), cumul)
        sortie[:, c] = 10 * np.log10(np.diff(bords) + 1e-14)
    return sortie


def image(mixes, courbes, cibles, moments):
    from PIL import Image, ImageDraw, ImageFont
    police = lambda taille, gras=False: ImageFont.truetype("C:/Windows/Fonts/%s.ttf" % ("segoeuib" if gras else "segoeui"), taille)
    encre, second, trait, axe = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
    rampe = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
    rvb = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in rampe], float)
    G, L, H, HS = 78, 1420, 330, 210                  # marge gauche, largeur, hauteurs des cadres
    im = Image.new("RGB", (G + L + 130, 1130), "#ffffff")
    d = ImageDraw.Draw(im)
    X = lambda s: G + s / DUREE * L
    d.text((G, 14), "TBM 960 : vol simulé avec les sons de synthèse et les courbes du sound.xml", fill=encre, font=police(20, True))
    d.text((G, 42), "Temps comprimé. Foncé = fort, puissance par 1/36 d'octave. Fréquences en échelle logarithmique.", fill=second, font=police(14))
    bas_hz, haut_hz = 20.0, 16000.0
    bandes = np.geomspace(bas_hz, haut_hz, H + 1)
    haut = 104
    for k, (vue, titre) in enumerate((("Inside", "Dedans"), ("Outside", "Dehors"))):
        y0 = haut + k * (H + 46)
        S = spectre(mixes[vue], L, bandes)[::-1]
        v = np.clip((S + 85) / 55, 0, 1) * (len(rampe) - 1)      # de -85 à -30 dBFS
        img = np.stack([np.interp(v, np.arange(len(rampe)), rvb[:, i]) for i in range(3)], -1).astype(np.uint8)
        im.paste(Image.fromarray(img), (G, y0))
        d.rectangle([G - 1, y0 - 1, G + L, y0 + H], outline=axe)
        d.text((G + L + 12, y0), titre, fill=encre, font=police(16, True))
        for hz, nom in ((50, "50"), (100, "100"), (200, "200"), (500, "500"), (1000, "1 000"), (2000, "2 000"), (5000, "5 000"), (10000, "10 000")):
            yy = y0 + H - np.log(hz / bas_hz) / np.log(haut_hz / bas_hz) * H
            d.line([G - 6, yy, G - 1, yy], fill=axe)
            d.text((G - 10, yy), nom + (" Hz" if hz == 50 else ""), fill=second, font=police(13), anchor="rm")
        for i in range(56):                                       # légende des couleurs
            c = tuple(int(np.interp(i / 55 * (len(rampe) - 1), np.arange(len(rampe)), rvb[:, j])) for j in range(3))
            d.rectangle([G + L + 14, y0 + 150 - 2 * i, G + L + 28, y0 + 152 - 2 * i], fill=c)
        d.text((G + L + 34, y0 + 40), "-30 dB", fill=second, font=police(12), anchor="lm")
        d.text((G + L + 34, y0 + 150), "-85 dB", fill=second, font=police(12), anchor="lm")
    # Sonie, dans son propre cadre
    y0 = haut + 2 * (H + 46)
    bas_l, haut_l = -60.0, -10.0
    Y = lambda l: y0 + HS - (np.clip(l, bas_l, haut_l) - bas_l) / (haut_l - bas_l) * HS
    d.text((G, y0 - 24), "Sonie momentanée (LUFS). Les tirets marquent les cibles officielles d'un turbopropulseur.", fill=second, font=police(13))
    for l in range(-60, -9, 10):
        d.line([G, Y(l), G + L, Y(l)], fill=trait)
        d.text((G - 10, Y(l)), str(l), fill=second, font=police(13), anchor="rm")
    couleurs = {"Inside": "#257de0", "Outside": "#f47230"}
    for (vue, quoi), cible in cibles.items():
        a, b = moments[quoi]
        d.line([X(a), Y(cible), X(b), Y(cible)], fill=encre, width=5)
        d.line([X(a) + 1, Y(cible), X(b) - 1, Y(cible)], fill=couleurs[vue], width=3)
    for vue, titre in (("Outside", "Dehors"), ("Inside", "Dedans")):
        tt, l = courbes[vue]
        d.line([(X(a), Y(b)) for a, b in zip(tt, l)], fill=couleurs[vue], width=2, joint="curve")
    for i, (vue, titre) in enumerate((("Outside", "Dehors"), ("Inside", "Dedans"))):
        d.line([G + L + 14, y0 + 14 + 24 * i, G + L + 36, y0 + 14 + 24 * i], fill=couleurs[vue], width=3)
        d.text((G + L + 42, y0 + 14 + 24 * i), titre, fill=encre, font=police(14), anchor="lm")
    # Étapes du vol
    for i, (s, nom) in enumerate(ETAPES):
        for a, b in ((haut - 6, haut + H), (haut + H + 40, haut + 2 * H + 46), (y0, y0 + HS)):
            d.line([X(s), a, X(s), b], fill="#9c9c9c")
        serre = s in (29, 77.6, 81.5)
        d.text((X(s) + 3, haut - (38 if serre else 22)), nom, fill=encre, font=police(12))
    for s in range(0, int(DUREE) + 1, 10):
        d.text((X(s), y0 + HS + 14), "%d s" % s, fill=second, font=police(13), anchor="mm")
    im.save(os.path.join(ESSAI, "vol_spectre.png"))


def main():
    os.makedirs(ESSAI, exist_ok=True)
    regle = regles()
    racine, sons = lire_sons(regle)
    dire("CONTRÔLE DES SONS DU TBM 960")
    ondes = controle_wav(sons)
    controle_raies(sons, ondes)
    controle_xml(racine, sons, regle, ondes)
    image(*controle_vol(sons, ondes, "--variantes" in sys.argv))
    dire("\nBILAN : " + ("tous les contrôles sont réussis" if not ECHECS else "%d échec(s) : %s" % (len(ECHECS), " ; ".join(ECHECS))))
    with open(os.path.join(ESSAI, "controles.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(LIGNES) + "\n")
    return 1 if ECHECS else 0


if __name__ == "__main__":
    sys.exit(main())
