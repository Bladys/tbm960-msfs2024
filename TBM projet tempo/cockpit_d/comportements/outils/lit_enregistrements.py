# -*- coding: utf-8 -*-
"""Lit les enregistrements faits dans le jeu par le coordinateur (cockpit_d/jeu/*.csv, lecture seule) : chaque commande du poste qui a changé, et ce que l'avion a fait dans la seconde qui suit.

    python outils/lit_enregistrements.py [fichier.csv …]"""
import csv, glob, os, sys
sys.dont_write_bytecode = True
J = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/jeu/"
MUET = ("GROUND VELOCITY", "INDICATED ALTITUDE", "AIRSPEED INDICATED", "PROP RPM", "TURB ENG N1", "TURB ENG ITT", "ENG TORQUE", "ELECTRICAL BUS VOLTAGE", "AUTOPILOT HEADING LOCK DIR", "THROTTLE LEVER", "CAMERA STATE")


def nombre(x):
    try: return float(x.replace(",", "."))
    except ValueError: return None


def lit(f):
    with open(f, encoding="utf-8", errors="replace") as h: L = [l for l in csv.reader(h, delimiter=";")]
    if not L: return [], []
    return L[0], [[nombre(x) for x in l] for l in L[1:] if len(l) == len(L[0])]


def changements(f):
    """[(temps, nom, avant, après)] ; une valeur qui défile est ramenée à son début et à sa fin"""
    H, L = lit(f); R = []; derniere = {}
    for a, b in zip(L, L[1:]):
        for i in range(1, len(H)):
            if H[i] and a[i] is not None and b[i] is not None and abs(a[i] - b[i]) > 1e-4 and not any(m in H[i] for m in MUET):
                k = derniere.get(i)
                if k is not None and b[0] - R[k][4] < .4: R[k][3] = b[i]; R[k][4] = b[0]
                else: derniere[i] = len(R); R.append([b[0], H[i], a[i], b[i], b[0]])
    return R, (L[0][0], L[-1][0], len(L)) if L else (0, 0, 0)


if __name__ == "__main__":
    for f in sys.argv[1:] or sorted(glob.glob(J + "*.csv")):
        f = f if os.path.exists(f) else J + f; R, (t0, t1, n) = changements(f); print("== %s : %d relevés, de %.0f à %.0f s" % (os.path.basename(f), n, t0, t1))
        for t, n, a, b, u in R: print("  %7.2f s  %-42s %g → %g%s" % (t, n.replace("L:1:TBM960_", ""), a, b, "  (jusqu'à %.1f s)" % u if u - t > .5 else ""))
