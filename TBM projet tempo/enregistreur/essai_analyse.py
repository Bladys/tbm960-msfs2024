"""vol de synthese aux valeurs connues, pour verifier analyse_vol.py : chaque valeur retrouvee doit etre celle qui a servi a le fabriquer"""
import os, re, sys, json, subprocess
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); V = [x.split(";")[0] for x in re.findall(r'"([a-z_0-9]+;[A-Z][^"]+)"', open(os.path.join(ICI, "EnregistreurVol.cs"), encoding="utf-8").read())]; print(len(V), "colonnes")
dt = .1; L = []; e = dict.fromkeys(V, 0.); e.update(t=6.3e10, au_sol=1, vitesse_sim=1, masse_lb=7394, centrage_pct=25, moi_roulis=4100, moi_tangage=6700, moi_lacet=8500, enfoncement_av=.5, enfoncement_g=.8, enfoncement_d=.8, tangage_deg=-.3, train=1, volets_deg=10, manette=0, itt_c=600, np_tr_min=1925, pression_inhg=29.92)
def pas(**k): e.update(k); e["t"] += dt; L.append([e[v] for v in V])
def tas(i, h): return i * (1 + h / 1000 * .0165)
def vol(duree, **c):          # valeurs constantes ou fonctions du temps
    for i in range(int(duree / dt)): t = i * dt; k = {a: (b(t) if callable(b) else b) for a, b in c.items()}; h = e["alt_pression_ft"] + k.get("vario_fpm", 0) * dt / 60; k.update(alt_pression_ft=h, hauteur_ft=h, alt_ft=h); k.setdefault("tas_kt", tas(k["ias_kt"], h)); k.setdefault("vsol_kt", k["tas_kt"]); pas(**k)
for _ in range(80): pas()                                                                        # au repos
for _ in range(60): pas(vsol_kt=8, roue_av_deg=19, r_dps=np.degrees(8 * 1.68781 / (5.9 / .3048)))      # virage de 5,9 m de rayon
for _ in range(40): pas(vsol_kt=0, roue_av_deg=0, r_dps=0)
a = (90 * 1.68781) ** 2 / (2 * 1720); v = 0                                                       # roulage de 1 720 ft jusqu'a 90 kt
while v < 90 * 1.68781: v += a * dt; pas(vsol_kt=v / 1.68781, ias_kt=v / 1.68781, tas_kt=v / 1.68781, couple_ftlb=2442, manette=100, debit_pph=590)
e["au_sol"] = 0; vol(4, ias_kt=lambda t: 90 + 2.4 * t, vario_fpm=lambda t: 400 * t); vol(20, ias_kt=lambda t: 100 + 1.2 * t, vario_fpm=1500, volets_deg=lambda t: max(0, 10 - t), train=lambda t: max(0, 1 - t / 8))
vol(120, ias_kt=124, vario_fpm=2040, alpha_deg=5, train=0, volets_deg=0); e.update(alt_pression_ft=20000); vol(60, ias_kt=170, vario_fpm=0, tas_kt=297, debit_pph=68.9 * 6.7)
vol(6, ias_kt=170, vario_fpm=0, manche_x=1, p_dps=lambda t: min(60, 40 * t), roulis_deg=50, manette=40); vol(40, ias_kt=120, vario_fpm=-120 * (1 + .33) * 1.68781 * 60 / 13.7, couple_ftlb=30, manette=0, manche_x=0, p_dps=0, roulis_deg=0)
e.update(alt_pression_ft=6000); vol(20, ias_kt=lambda t: 100 - t, vario_fpm=-400); vol(3, ias_kt=lambda t: 80.5 - t / 6, vario_fpm=-600, decrochage=1, alpha_deg=16); vol(5, ias_kt=lambda t: 82 + 4 * t, vario_fpm=-1500, decrochage=0)
e.update(alt_pression_ft=600); vol(38, ias_kt=85, vario_fpm=lambda t: -(600 - 0) / 38 * 60, train=1, volets_deg=34, couple_ftlb=500)
e["au_sol"] = 1; e["alt_pression_ft"] = e["hauteur_ft"] = 0; v = 78 * 1.68781; a = v * v / (2 * 1840)
while v > 0: v -= a * dt; pas(vsol_kt=max(0, v) / 1.68781, ias_kt=max(0, v) / 1.68781, vario_fpm=0)
for _ in range(60): pas(vsol_kt=0, ias_kt=0)
f = os.path.join(ICI, "essai_synthese.csv"); open(f, "w", encoding="utf-8").write("# avion : essai\n" + ",".join(V) + "\n" + "\n".join(",".join("%.7g" % x if i else "%.3f" % x for i, x in enumerate(l)) for l in L) + "\n"); j = f[:-4] + ".json"
r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(ICI, "analyse_vol.py"), f, "json=" + j], capture_output=True, text=True, encoding="utf-8"); print(r.stdout, r.stderr[-1500:])
M = json.load(open(j, encoding="utf-8"))["essai_synthese.csv"]["mesures"]; g = lambda q: [x["mesure"] for x in M if x["quoi"].startswith(q)]; faux = 0
for q, attendu, tol in (("distance de roulage", 1720, 25), ("vitesse au decollage", 90, 1), ("rayon de virage", 5.9, .1), ("vario", 2040, 5), ("vitesse vraie", 297, 1), ("consommation", 68.9, .2), ("taux de roulis maximal", 60, .5), ("finesse", 13.7, .4), ("vitesse minimale", 80, .2), ("vitesse a 50 ft", 85, 15), ("vitesse au toucher", 78, 1), ("roulage jusqu'a l'arret", 1840, 25), ("couple maximal", 100, .1)):
    x = g(q); ok = any(abs(y - attendu) <= tol for y in x); faux += not ok; print("OK   " if ok else "FAUX ", q, x, attendu)
sys.exit(faux)
