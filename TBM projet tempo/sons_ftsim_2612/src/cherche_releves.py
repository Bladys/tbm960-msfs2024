"""Cherche dans les relevés du jeu ceux qui montrent un démarrage ou un arrêt."""
import csv, glob, os, sys
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
for p in glob.glob(T + "/cockpit_d/jeu/*.csv") + glob.glob(T + "/sons/**/*.csv", recursive=True) + glob.glob(T + "/essai_2312/**/*.csv", recursive=True) + glob.glob(T + "/enregistreur/**/*.csv", recursive=True) + glob.glob(T + "/systemes/**/*.csv", recursive=True):
    try:
        L = open(p, encoding="utf-8", errors="replace").read().splitlines(); s = max(",;\t", key=L[0].count); H = [h.strip().strip('"') for h in L[0].split(s)]
        i = [k for k, h in enumerate(H) if "N1" in h.upper()]; j = [k for k, h in enumerate(H) if "PROP" in h.upper() and "RPM" in h.upper()]
        if not i or not j: continue
        a = [float(l.split(s)[i[0]].replace(",", ".") or 0) for l in L[1:] if len(l.split(s)) == len(H)]
        m = max(a) - min(a)
        if m > 30 and min(a) < 5: print(os.path.relpath(p, T), len(a), "Ng %.1f..%.1f debut %.1f fin %.1f" % (min(a), max(a), a[0], a[-1]), H[0], H[i[0]], H[j[0]])
    except Exception as e: pass
