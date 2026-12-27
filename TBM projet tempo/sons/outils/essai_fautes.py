# -*- coding: utf-8 -*-
"""Met le vérificateur à l'épreuve : une faute à la fois dans une copie des sons, elle doit être vue."""
import contextlib, io, os, shutil, sys
import numpy as np
SONS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(SONS, "src"))
import verifier_sons as V
from commun import FE, ecrire_wav, lire_wav, sonie_boucle

t = np.arange(FE) / FE
print("sonie d'un sinus plein niveau à 997 Hz : %.2f LUFS (norme : -3,01)" % sonie_boucle(np.sin(2 * np.pi * 997 * t)))
BON, COPIE = V.DOSSIER, os.path.join(SONS, "outils", "copie_fautive")

def onde(nom, f):
    def g():
        p = os.path.join(COPIE, nom + ".wav"); ecrire_wav(p, f(lire_wav(p)[1].astype(float)))
    return g
def xml(a, b):
    def g():
        p = os.path.join(COPIE, "sound.xml"); s = open(p, encoding="utf-8").read(); assert a in s, a
        open(p, "w", encoding="utf-8").write(s.replace(a, b, 1))
    return g
def saut(x):
    x[: x.size // 2] += np.linspace(0.004, 0, x.size // 2); return x      # marche de 0,4 % au raccord seulement
FAUTES = [
 ("aucune faute (témoin)", lambda: None),
 ("marche de 0,4 % au point de bouclage de vent_int", onde("vent_int", saut)),
 ("boucle turbine_int coupée de 40 échantillons", onde("turbine_int", lambda x: x[:-40])),
 ("moyenne décalée de 0,001", onde("volets_moteur", lambda x: x + 0.001)),
 ("crête à -0,3 dBFS", onde("toucher_avant", lambda x: x / np.max(np.abs(x)) * 0.966)),
 ("boucle d'hélice 1 % trop lente", onde("helice_int", lambda x: np.interp(np.arange(0, x.size, 0.99), np.arange(x.size), x))),
 ("emplacement inventé", xml('WwiseEvent="JetWhine"', 'WwiseEvent="JetNoise"')),
 ("emplacement dans une section interdite", xml('WwiseEvent="GROUND_ROLL"', 'WwiseEvent="FLAPS"')),
 ("emplacement non pris en charge", xml('WwiseEvent="STALL_WARNING"', 'WwiseEvent="GYRO_SOUND"')),
 ("attribut inconnu", xml('MuteOnVPChange', 'MuteOnViewChange')),
 ("fichier absent", lambda: os.remove(os.path.join(COPIE, "train_verrou.wav"))),
 ("fichier en trop", lambda: shutil.copy(os.path.join(COPIE, "train_verrou.wav"), os.path.join(COPIE, "oubli.wav"))),
 ("variable mal écrite", xml('SimVar="PROP RPM"', 'SimVar="PROPELLER RPM"')),
 ("mauvaise unité", xml('SimVar="GROUND VELOCITY" Units="KNOTS"', 'SimVar="GROUND VELOCITY" Units="PERCENT"')),
 ("Continuous oublié", xml(' Continuous="false"', '')),
 ("deux sons sur un emplacement", xml('WwiseEvent="custom_misc_sound_02"', 'WwiseEvent="custom_misc_sound_01"').__call__ and xml('ViewPoint="Outside" SimVar="AIRSPEED INDICATED"', 'ViewPoint="Inside" SimVar="AIRSPEED INDICATED"')),
 ("hauteur au-delà de 2", xml('Output="2"', 'Output="2.4"')),
]
rate = 0
for nom, faute in FAUTES:
    shutil.rmtree(COPIE, ignore_errors=True); shutil.copytree(BON, COPIE); V.DOSSIER = COPIE
    faute()
    if nom.startswith("deux"):
        xml('WwiseEvent="custom_misc_sound_02"', 'WwiseEvent="custom_misc_sound_01"')()
    V.ECHECS.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            regle = V.regles(); racine, sons = V.lire_sons(regle); ondes = V.controle_wav(sons)
            V.controle_xml(racine, sons, regle, ondes)
            V.controle_raies([s for s in sons if all(f in ondes for f in s["fichiers"])], ondes)
        except Exception as e:
            V.ECHECS.append("arrêt : %r" % e)
    vu = bool(V.ECHECS); attendu = not nom.startswith("aucune"); rate += vu != attendu
    print("%-8s %-50s %s" % ("CONFORME" if vu == attendu else "RATÉ", nom, " ; ".join(V.ECHECS)[:150]))
shutil.rmtree(COPIE, ignore_errors=True)
print("fautes mal jugées :", rate)
