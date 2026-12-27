# -*- coding: utf-8 -*-
"""Pose des reglages dans les .cfg sans toucher aux commentaires.
python applique.py <dossier config> <reglages.json> [taille] [sec]
Cles du JSON : "SECTION/cle" ou "SECTION/cle[rang]" (rang compte depuis 0 dans la liste separee par des virgules ; pour "point.N = Name:X #Properties: ..." le rang 0 est le type).
Une valeur null enleve la cle. Une cle absente est ajoutee en fin de section, une section absente en fin de fichier. "taille" garde la taille du fichier a l'octet pres (essais dans le jeu). "sec" ne fait que montrer."""
import json, os, re, sys
OU = dict(BRAKES="systems.cfg", STALL_WARNING="systems.cfg", PROPELLER="engines.cfg", TURBINEENGINEDATA="engines.cfg", TURBOPROP_ENGINE="engines.cfg", GENERALENGINEDATA="engines.cfg")
def texte(v): return v if isinstance(v, str) else ("%g" % v if abs(v) < 1e5 else "%.10g" % v)
def pose(lignes, cle, v):
    sec, nom = cle.split("/", 1); m = re.fullmatch(r"(.+?)\[(\d+)\]", nom); rang = None
    if m: nom, rang = m.group(1), int(m.group(2))
    deb = next((i for i, l in enumerate(lignes) if l.strip().upper() == "[" + sec.upper() + "]"), None)
    if deb is None:
        if v is None: return "absente"
        while lignes and not lignes[-1].strip(): lignes.pop()
        lignes += ["", "[" + sec + "]", nom + " = " + texte(v)]; assert rang is None; return "section ajoutee"
    fin = next((i for i in range(deb + 1, len(lignes)) if re.match(r"\s*\[", lignes[i])), len(lignes)); ou = [i for i in range(deb + 1, fin) if re.match(r"\s*" + re.escape(nom) + r"\s*=", lignes[i], re.I)]
    assert len(ou) < 2, ("cle en double", cle)
    if not ou:
        if v is None: return "deja absente"
        assert rang is None, ("cle absente", cle); f = fin
        while f > deb + 1 and not lignes[f - 1].strip(): f -= 1
        lignes.insert(f, nom + " = " + texte(v)); return "ajoutee"
    i = ou[0]; avant = lignes[i]
    if v is None: del lignes[i]; return "enlevee : " + avant.strip()
    tete, reste = avant.split("=", 1); com = ""
    if rang is None: lignes[i] = tete.rstrip() + " = " + texte(v)
    else:
        p = re.match(r"(.*#Properties:\s*)(.*)", reste); d, corps = (p.group(1), p.group(2)) if p else (" ", reste.strip()); corps, pv, com = corps.partition(";"); blanc = corps[len(corps.rstrip()):]      # le commentaire peut contenir des virgules
        L = [x.strip() for x in corps.split(",")]; assert rang < len(L), (cle, len(L)); L[rang] = texte(v); lignes[i] = tete.rstrip() + " =" + d + ", ".join(L) + (blanc + pv + com if pv else "")
    return "inchangee" if lignes[i].split("=", 1)[1].split() == avant.split("=", 1)[1].split() else avant.split("=", 1)[1].strip()[:70] + "  ->  " + lignes[i].split("=", 1)[1].strip()[:110]
def tout(dossier, R, taille=False, sec=False):
    F = {}
    for k, v in R.items():
        if k.startswith("_"): continue
        f = os.path.join(dossier, OU.get(k.split("/")[0], "flight_model.cfg"))
        if f not in F: b = open(f, "rb").read(); F[f] = [b, b.decode("utf-8").replace("\r\n", "\n").split("\n")]
        print("  %-62s %s" % (k, pose(F[f][1], k, v)))
    for f, (b, L) in F.items():
        nl = "\r\n" if b"\r\n" in b else "\n"; t = nl.join(L).encode("utf-8")
        if taille and len(t) != len(b):
            for i in range(len(L)):
                if len(t) <= len(b): break
                if L[i].lstrip().startswith(";"): L[i] = ";" + L[i].lstrip()[1:][: max(0, len(L[i]) - 1 - (len(t) - len(b)))]; L[i] = L[i].encode("ascii", "ignore").decode(); t = nl.join(L).encode("utf-8")
            assert len(t) <= len(b), "pas assez de commentaires a raccourcir"; t += b" " * (len(b) - len(t))
        if sec or t == b: continue
        open(f + ".neuf", "wb").write(t); os.replace(f + ".neuf", f); print("ecrit", f, len(b), "->", len(t), "octets")
if __name__ == "__main__": tout(sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8")), "taille" in sys.argv[3:], "sec" in sys.argv[3:])
