# -*- coding: utf-8 -*-
"""Formules ecrites dans comportements.py (boucles et voyants) evaluees avec atelier/commun/rpn.py et avec rpn2.py sur des etats tires au hasard : memes ecritures, memes ordres, pile vide a la fin. python formules.py"""
import importlib.util, random, re, sys
import comportements as C, rpn2
sp = importlib.util.spec_from_file_location("rpn_atelier", "H:/TBM 980/TBM 960/TBM projet tempo/atelier/commun/rpn.py"); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
C.fichier(); G = random.Random(960); VAL = {"POSTE_PRET": (0, 1, 49, 50, 55, 100), "SELECTEUR": (0, 1, 2), "SOURCE": (0, 1, 2), "GENERATRICE": (0, 1, 2), "AUX_BP": (0, 1, 2), "AP_TRIMS": (0, 1, 2), "PHARES": (0, 1, 2), "TRIM_AILERONS": (0, 1, 2), "TRIM_PROFONDEUR": (-1, 0, 1), "TRIM_DIRECTION": (-1, 0, 1), "ELEC_CMD": (0, 1, 10), "MOTEUR_CMD": (0, 1, 20), "SELECTEUR_CMD": (0, 1, 5), "FEUX_CMD": (0, 1, 10), "FUEL_T": (0, 74.95, 80, 299.95, 301), "FREIN_SOURIS_POS": (0, .3, 1), "TRAIN_T": (0, 5, 14.95, 15, 99), "LUM_ECRANS": (.012, .6, 1), "LUM_VOYANTS": (.07, 1), "LUM_PANNEAU": (0, 50, 100), "ROUGES": (0, 1, 8192), "ROUGES_VUS": (0, 1, 8192), "AMBRES": (0, 16), "AMBRES_VUS": (0, 16)}
SIM = {"ELECTRICAL GENERATOR VOLTAGE:1": (0, 4, 28), "FUELSYSTEM JUNCTION SETTING:1": (1, 2, 3), "TURB ENG N1:1": (0, 14, 51, 53, 70), "FUELSYSTEM TANK QUANTITY:1": (.2, 5, 60), "FUELSYSTEM TANK QUANTITY:2": (.2, 5, 60), "GEAR CENTER POSITION": (0, 50, 100), "GEAR LEFT POSITION": (0, 50, 100), "GEAR RIGHT POSITION": (0, 50, 100), "TURB ENG IGNITION SWITCH EX1:1": (0, 1, 2), "FLAPS HANDLE INDEX": (0, 1, 2), "AIRSPEED INDICATED": (0, 130, 190, 270), "PLANE ALT ABOVE GROUND MINUS CG": (0, 500, 3000), "ELEVATOR TRIM PCT": (-16383, 0, 16383), "RUDDER TRIM PCT": (-16383, 0, 16383), "AILERON TRIM PCT": (-16383, 0, 16383), "AMBIENT LIGHT SENSOR": (0, 1, 2000, 9000), "TIME OF DAY": (0, 1, 2, 3), "SIMULATION TIME": (0., .03, .3, .55, 12.1, 9000.7)}


def etat(noms):
    v = {}
    for n in noms:
        g, k = n.split(":", 1); k = k.replace("TBM960_", ""); v[n] = float(G.choice(VAL.get(k) or SIM.get(k) or (0, 1)))
    return v


def essaie(code, n=600, seul=False):
    """renvoie (nombre d'essais, differences, pire pile)"""
    r = rpn2.Rpn(); noms = set()
    for m in rpn2.JETON.finditer(code):
        if m.group(2) and not m.group(1) and m.group(2) != "F": noms.add(m.group(2) + ":" + m.group(4).split(",")[0].strip())
    d = p = 0
    for _ in range(n):
        v = etat(noms); r = rpn2.Rpn(dict(v)); q = r.execute(code); p = max(p, len(q)); assert not r.inconnus, r.inconnus
        if seul: continue
        a = A.Rpn(dict(v)); b = a.execute(code); K = lambda L: [(x, [float(y) if not isinstance(y, str) else y for y in z]) for x, z in L]
        ok = K(a.k) == K(r.k) and len(b) == len(q) and all(abs(x - y) < 1e-6 for x, y in zip(b, q)) and all(abs(a.v.get(x, 0) - rpn2.num(r.v.get(x, 0))) < 1e-6 for x in set(a.v) | set(r.v))
        d += not ok
    return n, d, p


if __name__ == "__main__":
    mal = 0
    for i, (hz, c) in C.BOUCLES.items():
        seul = bool(re.search(r"\bpow\b|MapRange", c)); c2 = "\n".join(x for x in c.split("\n") if " & " not in x); n, d, p = essaie(c, seul=True); n2, d, _ = (n, 0, 0) if seul else essaie(c2); mal += d + p
        print("boucle %-20s %4.0f Hz %5d caracteres ; pile finale %d ; %s" % (i, hz, len(c), p, "operateurs hors de rpn.py (pow, MapRange) : rpn2 seul" if seul else "%d ecarts entre les deux evaluateurs sur %d etats%s" % (d, n2, " (sans les deux lignes a &)" if c2 != c else "")))
    for i, (nd, c) in C.TEMOINS.items():
        n, d, p = essaie(c, 300); mal += d + (p != 1); print("voyant %-22s pile finale %d ; %d ecarts sur %d etats" % (i, p, d, n))
    print("total des anomalies :", mal)
