# -*- coding: utf-8 -*-
"""Alarme de train (dedans) dans les deux versions de sons, et bruit du demarreur au-dela de sa bande (7,5 s) dans la version « sons du 930 », pour les ventilations. Se relance sans risque (reperes ALARMES)."""
import os, re, shutil, wave, numpy as np, xml.dom.minidom
C = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"; F = 44100
# trois notes : deux breves, puis une longue plus grave ; 1,6 s en boucle, silence aux deux bouts : pas de clic. Meme niveau que les deux autres alarmes
n = int(1.6 * F); x = np.zeros(n); t = np.arange(n) / F
for a, l, f in ((.02, .13, 523.25), (.19, .13, 523.25), (.36, .42, 392.)):
    m = (t >= a) & (t < a + l); u = t[m] - a; env = np.minimum(1, np.minimum(u / .008, (l - u) / .03)); x[m] += env * sum(10 ** (g / 20) * np.sin(2 * np.pi * h * f * u) for h, g in ((1, 0), (2, -12), (3, -20)))
x -= x.mean(); x *= 10 ** (-20. / 20) / x.std(); assert abs(x).max() < .98
def train(e): return '''		<!-- Train rentré, manette réduite ou volets sortis [O PIM 7.3.4] : trois notes, sans voix -->
		<Sound WwiseData="false" WwiseEvent="%s" FileName="alarme_train" ViewPoint="Inside" LocalVarEX1="TBM960_ALARME_TRAIN" Continuous="true" FadeOutType="2" FadeOutTime="0.1">
			<Range LowerBound="0.5"/>
		</Sound>
''' % e
def demarreur(e, fic, vue, dist): return '''		<Sound WwiseData="false" WwiseEvent="%s" FileName="%s" ViewPoint="%s" LocalVarEX1="TBM960_DEMARREUR_T" Continuous="true" FadeOutType="2" FadeOutTime="1.0" MuteOnVPChange="true"%s>
			<Range LowerBound="7.5"/>
			<Requires SimVar="GENERAL ENG COMBUSTION" Units="BOOL" Index="1">
				<Range LowerBound="-1" UpperBound="0.5"/>
			</Requires>
			<PitchCurve SimVar="TURB ENG N1" Units="PERCENT" Index="1">
				<Point SimValue="4.5" Output="0.3"/>
				<Point SimValue="30" Output="2"/>
			</PitchCurve>
		</Sound>
''' % (e, fic, vue, dist)
LOTS = {"common/sound/": train("custom_sound_09"),
        "presets/Rays/TBM960_Sons930/sound/": train("custom_misc_sound_11") + "\t\t<!-- Démarreur sans flamme, après sa bande de 7,5 s : ventilation manuelle, ou après un départ abandonné -->\n" + demarreur("custom_instrument_sound_01", "dem_vent_int", "Inside", "") + demarreur("custom_instrument_sound_02", "dem_vent_ext", "Outside", ' FullScaleDistance="20"')}
for d, corps in LOTS.items():
    p = C + d + "alarme_train.wav"; w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
    if "930" in d:
        for a, b in (("dem_int.wav", "dem_vent_int.wav"), ("dem_ext.wav", "dem_vent_ext.wav")): shutil.copyfile(C + "common/sound/" + a, C + d + b)
    p = C + d + "sound.xml"; s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"
    s = re.sub(r"\t\t<!-- ALARMES : debut.*?ALARMES : fin -->\r?\n", "", s, flags=re.S); assert s.count("\t</SimVarSounds>") == 1
    b = "\t\t<!-- ALARMES : debut. Ecrit par sons\\src\\faire_alarmes.py -->\n" + corps + "\t\t<!-- ALARMES : fin -->\n"; s = s.replace("\t</SimVarSounds>", b.replace("\n", nl) + "\t</SimVarSounds>")
    E = re.findall(r'WwiseEvent="(custom_[a-z_]+?)_(\d+)"', s); assert max(int(k) for _, k in E) <= 12 and len(E) == len(set(E)), sorted(q for q in E if E.count(q) > 1)
    xml.dom.minidom.parseString(s.encode("utf-8"))
    for f in re.findall(r'FileName="([^"]+)"', s):
        for g in f.split(","): assert os.path.exists(C + d + g + ".wav"), g
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p); print(d, "ok,", len(E), "emplacements, aucun double")
