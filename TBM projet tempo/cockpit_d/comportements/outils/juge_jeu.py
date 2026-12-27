# -*- coding: utf-8 -*-
"""Compare les gestes faits dans le jeu (cockpit_d/jeu/*.csv) à ce que chaque commande doit faire, et écrit essai/vu_dans_le_jeu.json.

    python outils/juge_jeu.py"""
import json, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace("\\", "/") + "/"; sys.path.insert(0, ICI + "outils")
import glob
from lit_enregistrements import J, lit, changements
A = "AUTOPILOT "
# commande -> (variable qui bouge, [(grandeur du jeu, valeur attendue d'après la nouvelle position)]) ; None = la grandeur doit seulement changer
SUITE = {
    "FEUX_EXT": ("PHARES", [("LIGHT TAXI:1", lambda x: x > 0)]), "FEUX_NAV": ("NAV", [("LIGHT NAV", lambda x: x > 0)]), "FEUX_ECLATS": ("ECLATS", [("LIGHT STROBE", lambda x: x > 0)]), "FEUX_PULSE": ("PULSE", []),
    "LUM_PANNEAU": ("LUM_PANNEAU", [("LIGHT PANEL", lambda x: x > 0)]), "LUM_CABINE": ("LUM_CABINE", [("LIGHT CABIN", lambda x: x > 0)]), "LUM_ACCES": ("LUM_ACCES", [("LIGHT LOGO", lambda x: x > 0)]),
    "SOURCE": ("SOURCE", [("ELECTRICAL MASTER BATTERY:1", lambda x: x > 0)]), "GENERATRICE": ("GENERATRICE", [("GENERAL ENG MASTER ALTERNATOR:1", lambda x: x == 1)]), "BARRE_SECOURS": ("BARRE", []), "ENGINE_MODE": ("ENGINE_MODE", [("GENERAL ENG COMBUSTION:1", None)]), "AUX_BP": ("AUX_BP", [("AMBRES", None)]),
    "AP_TRIMS": ("AP_TRIMS", [(A + "MASTER", lambda x: False if x < 2 else None)]), "PITOTS": ("PITOT", [("PITOT HEAT", lambda x: x > 0)]), "VOLETS": ("FLAPS HANDLE INDEX", []), "TRAIN": ("GEAR HANDLE POSITION", []), "FREIN_PARC": ("BRAKE PARKING POSITION", []), "DEMARREUR": ("STARTER", [("GENERAL ENG STARTER:1", None)]),
    "AP_HDG": (A + "HEADING LOCK", []), "AP_NAV": (A + "NAV1 LOCK", []), "AP_APR": (A + "APPROACH HOLD", []), "AP_ALT": (A + "ALTITUDE LOCK", []), "AP_VS": (A + "VERTICAL HOLD", []), "AP_FLC": (A + "FLIGHT LEVEL CHANGE", []), "AP_AP": (A + "MASTER", []), "AP_YD": (A + "YAW DAMPER", []), "AP_FD": (A + "FLIGHT DIRECTOR ACTIVE:1", []), "AP_BANK": (A + "MAX BANK ID", []), "AP_BC": (A + "BACKCOURSE HOLD", []),
    "CAP": (A + "HEADING LOCK DIR:1", []), "ALTITUDE": (A + "ALTITUDE LOCK VAR:1", []), "VITESSE": (A + "AIRSPEED HOLD VAR", []), "MOLETTE_VERTICALE": (A + "VERTICAL HOLD VAR", []), "ROUTE_1": ("NAV OBS:1", []), "ROUTE_2": ("NAV OBS:2", []), "BARO_1": ("KOHLSMAN SETTING MB:1", []), "BARO_2": ("KOHLSMAN SETTING MB:2", []), "COM_ECHANGE_G": ("COM ACTIVE FREQUENCY:1", []), "IDENT_G": ("TRANSPONDER IDENT:1", []),
    "COMPENSATEUR_PROFONDEUR": ("ELEVATOR TRIM POSITION", []), "COMPENSATEUR_AILERONS": ("TRIM_AILERONS", [("AILERON TRIM PCT", None)]), "MASTER_WARNING": ("ROUGES_VUS", []), "MASTER_CAUTION": ("AMBRES_VUS", []), "SELECTEUR_CARBURANT": ("SELECTEUR", []),
}


def principal():
    C = json.load(open(ICI + "commandes.json", encoding="utf-8"))["commandes"]; V = {}
    for x in C:
        v = x.get("variable") or ""
        if x.get("composant") and v.startswith("L:1:TBM960_"): V.setdefault(v[11:], []).append(x)
    P = {x["composant"]: x for x in C if x.get("composant")}; vu = {}; mal = []
    for k, (n, _) in SUITE.items():
        if k in P: V.setdefault(n, []); V[n] = [P[k]]
    for f in sorted(glob.glob(J + "*.csv")):
        R = changements(f)[0]; H, L = lit(f); ix = {h.replace("L:1:TBM960_", ""): i for i, h in enumerate(H)}
        for t, n, a, b, u in R:
            n = n.replace("L:1:TBM960_", "")
            for x in V.get(n, []):
                k = x["composant"]; e = vu.setdefault(k, dict(code=x["code"], nom=x.get("bulle") or x["nom"], fois=0, suites=0, manques=[])); e["fois"] += 1
                for g, but in SUITE.get(k, (0, []))[1]:
                    if g not in ix or t < 1.: continue
                    apres = [l[ix[g]] for l in L if u <= l[0] <= u + 1.5 and l[ix[g]] is not None]; avant = [l[ix[g]] for l in L if t - 1. <= l[0] < t and l[ix[g]] is not None]
                    if not apres or not avant or (but and but(b) is None): continue
                    bon = any(bool(y) == bool(but(b)) for y in apres) if but else any(abs(y - avant[-1]) > 1e-4 for y in apres); e["suites"] += bon
                    if not bon: e["manques"].append("%s, %.1f s : %s %g → %g, mais %s reste à %g" % (os.path.basename(f), t, n, a, b, g, apres[-1])); mal.append(e["manques"][-1])
    open(ICI + "essai/vu_dans_le_jeu.json", "w", encoding="utf-8", newline="\n").write(json.dumps(vu, ensure_ascii=False, indent=1) + "\n")
    print(len(vu), "commandes vues dans le jeu"); print("\n".join("  %-8s %-26s %d fois%s" % (e["code"], k, e["fois"], ", suite conforme" if e["suites"] else "") for k, e in sorted(vu.items(), key=lambda x: x[1]["code"]))); print("à regarder :", *(mal or ["rien"]), sep="\n  ")


if __name__ == "__main__": principal()
