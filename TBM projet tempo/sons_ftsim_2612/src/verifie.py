# -*- coding: utf-8 -*-
"""Contrôles hors du jeu : avant / après, trous, bosses, claquements, écrêtage ; écoute et image. verifie.py [mesures] [ecoute] [depart]"""
import sys
from vol_essai import *
from PIL import Image, ImageDraw, ImageFont
M = T + "/sons_ftsim_2612"; O = T + "/cockpit_d/integration/final/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/presets/Rays/TBM960_Sons930/sound"; N = (M + "/sortie/pose_integration/sound.xml", [M + "/sortie/wav", O]); OLD = (O + "/sound.xml", [O])
mo = lambda q: 10 * np.log10((10 ** (q / 10)).mean()); t, V = variables(); quoi = sys.argv[1:]; L = {}; FULL = {}; VUES = [v for v, a in (("Inside", "dedans"), ("Outside", "dehors")) if a in quoi]      # verifie.py dedans ; dehors ; image
for vue in VUES:
    for nom, j in (("avant", OLD), ("après", N)):
        y, joues = melange(*j, vue, t, V, quoi="moteur"); L[vue, nom] = sonie_t(y); np.savez(M + "/mesures/niveaux_%s_%s.npz" % (vue, nom), a=L[vue, nom][0], b=L[vue, nom][1]); Y = y; c = claquements(y); print("\n%s %s : crête moteur seul %.1f dBFS ; claquements (> 14 dB sur 1 ms) %d %s" % (vue, nom, 20 * np.log10(np.abs(y).max()), len({round(q[0], 3) for q in c}), [(round(float(a), 2), v) for a, v in c[:80:8]]))
        if nom == "après": print("   premiers instants :", " ".join("%s:%.1f" % (k, v) for k, v in sorted(joues.items(), key=lambda q: q[1])))
    ta, a = L[vue, "avant"]; tb, b = L[vue, "après"]; print("%-20s %8s %8s %6s   ondulation 0,4 s après (min..max autour de la moyenne)" % (vue, "avant", "après", "écart"))
    for n, d, f in PHASES: i = (ta >= d) & (ta <= f); m = lambda q: 10 * np.log10((10 ** (q[i] / 10)).mean()); print("%-20s %8.1f %8.1f %+6.1f   %+.1f..%+.1f   (avant %+.1f..%+.1f)" % (n, m(a), m(b), m(b) - m(a), b[i].min() - m(b), b[i].max() - m(b), a[i].min() - m(a), a[i].max() - m(a)))
    s = sonie_t(Y, 1., .1); d = s[1][10:] - s[1][:-10]; k = np.where(np.abs(d) > 4)[0]; print("   variations de plus de 4 dB en 1 s :", " ".join("%.1f:%+.0f" % (s[0][i] + .5, d[i]) for i in k[::4]))
    e = sonie_t(melange(*N, vue, t, V, decale=7, quoi="moteur")[0])[1]; print("   autres départs de boucles, écart à la moyenne sur 0,4 s :", " ; ".join("%s %+.1f..%+.1f" % (n, e[i].min() - mo(e[i]), e[i].max() - mo(e[i])) for n, d, f in PHASES[7:13] for i in [(ta >= d) & (ta <= f)]))
if 1:
    COUPES = [(1, 14), (20, 25), (39, 51), (60, 63), (74, 84), (106, 114), (130, 135), (144, 148), (152, 156), (166, 176), (191.5, 206)]; q = int(.25 * FE); FIC = {"Inside": "ecoute_dedans.wav", "Outside": "ecoute_dehors.wav"}
    for vue in VUES:
        y, _ = melange(*N, vue, t, V); FULL[vue] = sonie_t(y); print(vue, "mélange complet, crête %.1f dBFS, sonie max %.1f LUFS" % (20 * np.log10(np.abs(y).max()), FULL[vue][1].max())); z = None
        for a, b in COUPES:
            m = y[int(a * FE):int(b * FE)].copy(); r = np.sin(np.linspace(0, np.pi / 2, q))[:, None]
            if z is None: z = m; continue
            m[:q] *= r; z[-q:] *= r[::-1]; z[-q:] += m[:q]; z = np.vstack([z, m[q:]])
        z[-q:] *= r[::-1]; c = np.abs(z).max(); g = min(10 ** (6 / 20), .84 / c); w = wave.open(M + "/ecoute/" + FIC[vue], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(FE); w.writeframes((z * g * 32767).astype("<i2").tobytes()); w.close(); print("   écoute %s : %.1f s, %+.1f dB par rapport au jeu" % (FIC[vue], len(z) / FE, 20 * np.log10(g)))
if "image" in quoi:
    for v_ in ("Inside", "Outside"):
        for n_ in ("avant", "après"): q_ = np.load(M + "/mesures/niveaux_%s_%s.npz" % (v_, n_)); L[v_, n_] = q_["a"], q_["b"]
    W_, H_ = 1500, 900; im = Image.new("RGB", (W_, H_), "white"); D = ImageDraw.Draw(im); P = lambda s: ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", s)
    for r, (vue, titre) in enumerate((("Inside", "Dedans"), ("Outside", "Dehors"))):
        x0, x1, y0, y1 = 70, W_ - 30, 60 + r * 430, 400 + r * 430; X = lambda s: x0 + (x1 - x0) * s / FIN; Y = lambda v: y1 - (y1 - y0) * (np.clip(v, -65, -12) + 65) / 53
        D.text((x0, y0 - 46), titre + " : sonie du moteur et de l'hélice dans le temps (fenêtre de 0,4 s, LUFS dans le jeu)", fill="#111", font=P(18))
        for v in range(-60, -10, 10): D.line((x0, Y(v), x1, Y(v)), fill="#ddd"); D.text((x0 - 38, Y(v) - 9), "%d" % v, fill="#555", font=P(13))
        for s in range(0, 215, 20): D.text((X(s) - 8, y1 + 3), "%d s" % s, fill="#555", font=P(13))
        for i, (n, d, f) in enumerate(PHASES): D.line((X(d), y0, X(d), y1), fill="#eee"); D.text((X(d) + 2, y0 - 20 + 14 * (i % 2)), n.replace("arrêt +1 à 5 s", "arrêt").replace("arrêt +6 à 11 s", "").replace("tenue avant hélice", "tenue"), fill="#555", font=P(11))
        for nom, col in (("avant", "#b9b9b9"), ("après", "#0b62c4")): q_, v = L[vue, nom]; D.line([(X(a), Y(b)) for a, b in zip(q_, v)], fill=col, width=2); D.text((x1 - 190, y1 - (44 if nom == "avant" else 24)), "sons actuels" if nom == "avant" else "sons FTSiM", fill=col, font=P(15))
    im.save(M + "/mesures/niveau_dans_le_temps.png")
