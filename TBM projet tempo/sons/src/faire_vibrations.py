# -*- coding: utf-8 -*-
"""Trois bruits de vibration, dedans : resonance du bati moteur (autour de 640 tr/min d'helice), tremblement d'approche du decrochage, helice desequilibree (usure ou givre).
Fabrique les wav et les place, avec leur ligne de sound.xml, dans les deux versions de sons. Se relance sans risque (reperes VIBRATIONS)."""
import os, re, wave, numpy as np
C = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/"
F = 44100; rng = np.random.default_rng(960)
def bande(n, f0, f1, pente=0.):                    # bruit periodique : il boucle sans couture
    k = np.fft.rfftfreq(n, 1 / F); S = np.zeros(len(k), complex); m = (k >= f0) & (k <= f1); S[m] = np.exp(2j * np.pi * rng.random(m.sum())) * (k[m] / f0) ** pente; x = np.fft.irfft(S, n); return x / x.std()
def raies(n, f, amps):
    t = np.arange(n) / F; return sum(a * np.sin(2 * np.pi * h * f * t + rng.random() * 6.28) for h, a in amps.items())
def cliquetis(n, f, niveau, jeu=.12):              # petits chocs de la planche, a chaque tour, jamais pareils
    x = np.zeros(n); d = int(.045 * F); T = n / F; b = bande(n, 350, 1700, -.6)
    for k in range(int(round(T * f))):
        i = int(((k + jeu * rng.normal()) / f) * F) % n; e = np.exp(-np.arange(d) / (.007 * F)) * (.4 + .9 * rng.random()); j = (i + np.arange(d)) % n; x[j] += e * b[j]
    return niveau * x
def ecrit(p, x, db):
    x = x / x.std() * 10 ** (db / 20); assert abs(x).max() < .98, (p, abs(x).max()); w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
f1 = 640 / 60; n1 = int(round(96 / f1 * F)); t1 = np.arange(n1) / F
reson = (raies(n1, f1, {3: .35, 4: .5, 5: 1., 6: .45, 8: .25, 10: .5, 15: .2}) + .5 * bande(n1, 40, 160, -.5)) * (1 + .45 * np.sin(2 * np.pi * f1 * t1)) + cliquetis(n1, f1, .55)
n2 = 9 * F; env = np.clip(1 + .75 * bande(n2, 7, 14), .1, 3.2); tremble = bande(n2, 32, 150, -.7) * env + .3 * bande(n2, 150, 600, -1.2) * env + cliquetis(n2, 10, .5, .3)
f3 = 1925 / 60; n3 = int(round(320 / f3 * F)); t3 = np.arange(n3) / F
bal = (raies(n3, f3, {1: 1., 2: .8, 3: .55, 4: .3, 6: .15}) + .25 * bande(n3, 60, 240, -.5)) * (1 + .18 * np.sin(2 * np.pi * (5 / (n3 / F)) * t3)) + cliquetis(n3, f3 / 2, .25)
def pt(L): return "".join('\t\t\t\t<Point SimValue="%s" Output="%s"/>\n' % q for q in L)
B = '''		<!-- VIBRATIONS : debut. Ecrit par sons\\src\\faire_vibrations.py -->
		<!-- Résonance du bâti moteur, quand l'hélice traverse 640 tr/min environ (régime estimé) -->
		<Sound WwiseData="false" WwiseEvent="custom_sound_10" FileName="vib_reson" ViewPoint="Inside" SimVar="PROP RPM" Units="RPM" Index="1" Continuous="true" FadeOutType="2" FadeOutTime="0.3" MuteOnVPChange="true">
			<Range LowerBound="380" UpperBound="980"/>
			<PitchCurve SimVar="PROP RPM" Units="RPM" Index="1">
				<Point SimValue="320" Output="0.5"/>
				<Point SimValue="1280" Output="2"/>
			</PitchCurve>
			<VolumeCurve SimVar="PROP RPM" Units="RPM" Index="1">
''' + pt([(380, 0), (480, 6), (560, 30), (610, 75), (640, 100), (680, 75), (740, 32), (840, 8), (980, 0)]) + '''			</VolumeCurve>
		</Sound>
		<!-- Tremblement de la cellule à l'approche du décrochage -->
		<Sound WwiseData="false" WwiseEvent="custom_sound_11" FileName="vib_tremble" ViewPoint="Inside" LocalVarEX1="TBM960_VIB_DECRO" Continuous="true" FadeOutType="2" FadeOutTime="0.3" MuteOnVPChange="true">
			<Range LowerBound="12"/>
		</Sound>
		<!-- Hélice déséquilibrée par l'usure ou le givre -->
		<Sound WwiseData="false" WwiseEvent="custom_sound_12" FileName="vib_balourd" ViewPoint="Inside" LocalVarEX1="TBM960_VIB_HELICE" Continuous="true" FadeOutType="2" FadeOutTime="0.5" MuteOnVPChange="true">
			<Range LowerBound="18"/>
			<PitchCurve SimVar="PROP RPM" Units="RPM" Index="1">
				<Point SimValue="962.5" Output="0.5"/>
				<Point SimValue="3850" Output="2"/>
			</PitchCurve>
		</Sound>
		<!-- VIBRATIONS : fin -->
'''
for d in ("common/sound/", "presets/Rays/TBM960_Sons930/sound/"):
    ecrit(C + d + "vib_reson.wav", reson, -21.); ecrit(C + d + "vib_tremble.wav", tremble, -19.); ecrit(C + d + "vib_balourd.wav", bal, -20.)
    p = C + d + "sound.xml"; s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; b = B.replace("\n", nl)
    s = re.sub(r"\t\t<!-- VIBRATIONS : debut.*?VIBRATIONS : fin -->\r?\n", "", s, flags=re.S); assert not re.search(r"custom_sound_1[012]\"", s); assert s.count("\t</SimVarSounds>") == 1; s = s.replace("\t</SimVarSounds>", b + "\t</SimVarSounds>")
    open(p + ".neuf", "w", encoding="utf-8", newline="").write(s); os.replace(p + ".neuf", p)
    import xml.dom.minidom; xml.dom.minidom.parseString(s.encode("utf-8")); print(d, "ok", len(s))
