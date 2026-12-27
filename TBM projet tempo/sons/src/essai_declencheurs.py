# -*- coding: utf-8 -*-
"""Place S4 : une note par façon de déclencher l'inversion, pour savoir laquelle marche dans le jeu."""
import os, sys
import numpy as np
import faire_sons as F
from commun import FE, ecrire_wav
CODE = sys.argv[1] if len(sys.argv) > 1 else "S4"
D = os.path.join(F.ICI, "..", "en_jeu", "places", CODE); DUREE, TAILLE = 10, 90000
MAN = 'SimVar="GENERAL ENG THROTTLE LEVER POSITION" Units="PERCENT" Index="1"'
def vol(sv, a, b): return '<VolumeCurve %s><Point SimValue="%s" Output="%s"/><Point SimValue="%s" Output="%s"/></VolumeCurve>' % (sv, a[0], a[1], b[0], b[1])
S = [  # note, conteneur, emplacement, attributs, interieur, libelle
 (3000, "S", "custom_engine_sound_17", MAN, '<Range LowerBound="-100" UpperBound="-3"/>', "emplacement 17, manette -100 a -3"),
 (3200, "S", "custom_engine_sound_11", MAN, '<Range LowerBound="-100" UpperBound="-3"/>', "emplacement 11, manette -100 a -3"),
 (3400, "S", "custom_engine_sound_12", MAN.replace('"PERCENT"', '"PERCENT OVER 100"'), '<Range LowerBound="-1" UpperBound="-0.03"/>', "emplacement 12, manette sur 1"),
 (3600, "S", "custom_engine_sound_13", 'SimVar="PROP BETA" Units="DEGREES" Index="1"', '<Range LowerBound="-90" UpperBound="-1"/>', "angle des pales -90 a -1"),
 (3800, "S", "custom_engine_sound_14", 'SimVar="PROP THRUST" Units="POUNDS" Index="1"', '<Range LowerBound="-9000" UpperBound="-50"/>', "traction -9000 a -50"),
 (4000, "A", "custom_engine_sound_01", "", vol(MAN, (-20, 100), (-2, 0)), "volume par la manette"),
 (4200, "A", "custom_engine_sound_02", "", vol('SimVar="PROP BETA" Units="DEGREES" Index="1"', (-6, 100), (0, 0)), "volume par l'angle des pales"),
 (4400, "A", "custom_engine_sound_03", "", vol('SimVar="PROP THRUST" Units="POUNDS" Index="1"', (-700, 100), (-50, 0)), "volume par la traction"),
 (4600, "S", "custom_engine_sound_15", MAN, '<Range LowerBound="-100" UpperBound="100"/>', "manette -100 a 100 (toujours)"),
 (4800, "S", "custom_engine_sound_16", MAN, '<Range LowerBound="-100" UpperBound="1"/>', "manette -100 a 1"),
 (5000, "S", "custom_engine_sound_18", 'SimVar="GENERAL ENG COMBUSTION" Units="BOOL" Index="1"', '<Range LowerBound="0.5" UpperBound="2"/>', "emplacement 18, moteur allume"),
 (5200, "S", "custom_misc_sound_01", MAN, '<Range LowerBound="-30" UpperBound="-3"/>', "divers 1, manette -30 a -3"),
 (5400, "S", "custom_misc_sound_02", 'SimVar="GENERAL ENG THROTTLE LEVER POSITION:1" Units="PERCENT"', '<Range LowerBound="-100" UpperBound="-3"/>', "manette:1 dans le nom"),
 (5600, "S", "custom_misc_sound_03", MAN + ' AbsoluteValue="true"', '<Range LowerBound="3" UpperBound="26"/>', "manette sans signe 3 a 26"),
]
if __name__ == "__main__":
    os.makedirs(D, exist_ok=True)
    for f in os.listdir(D):
        os.remove(os.path.join(D, f))
    t = np.arange(DUREE * FE) / FE; L = {"S": [], "A": []}
    for i, (f, c, slot, a, dedans, _) in enumerate(S):
        ecrire_wav(os.path.join(D, "p%02d.wav" % (i + 1)), 0.02 * np.sin(2 * np.pi * f * t))
        L[c].append('\t\t<Sound WwiseData="false" WwiseEvent="%s" FileName="p%02d" %s Continuous="true">%s</Sound>' % (slot, i + 1, a, dedans))
    x = '<?xml version="1.0" encoding="UTF-8"?>\n<SoundInfo Version="1.0">\n\t<WwisePackages>\n\t\t<MainPackage Name="Rays_TBM960%s"/>\n\t</WwisePackages>\n\t<AlwaysPlaySounds>\n%s\n\t</AlwaysPlaySounds>\n\t<SimVarSounds>\n%s\n\t</SimVarSounds>\n</SoundInfo>\n' % (CODE, "\n".join(L["A"]), "\n".join(L["S"]))
    b = x.replace("\n", "\r\n").encode("utf-8"); open(os.path.join(D, "sound.xml"), "wb").write(b + b"\n" * (TAILLE - len(b)))
    print(CODE, len(S), "notes, xml", len(b), {os.path.getsize(os.path.join(D, f)) for f in os.listdir(D) if f.endswith(".wav")})
