# -*- coding: utf-8 -*-
"""Construit les modules d'une famille (variable FAMILLE) dans des Blender separes, seulement ceux dont la source a change, puis les reunit et range les textures.
python construire_tout.py <dossier de travail> [places=5] [modules=a,b : ne refait que ceux-la] [seulement=1 : sans la reunion]"""
import sys, os, glob, hashlib, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA
TRAV = sys.argv[1]; OPT = dict(a.split("=", 1) for a in sys.argv[2:]); PLACES = int(OPT.get("places", 4)); B = os.environ["B52WIN"]; O = os.environ["BOPT"].split(); CACHE = os.path.join(TRAV, "modules"); os.makedirs(CACHE, exist_ok=True)
MODULES = [m for m in FA.MODULES if os.path.exists(os.path.join(chemin.DOSSIER, "pieces_%s_%s.py" % (FA.NOM, m)))]; T0 = time.time()
COMMUNS = [os.path.join(chemin.COMMUN, f + ".py") for f in "geo formes fonte finitions tolerie chemin mouvement construire".split()] + sorted(glob.glob(chemin.DOSSIER + "/cotes_*.py") + glob.glob(chemin.DOSSIER + "/surface_*.py") + glob.glob(chemin.DOSSIER + "/famille.py") + glob.glob(chemin.DOSSIER + "/lib_*.py"))
lit = lambda f: open(f, "rb").read().replace(b"\r", b"")
base = hashlib.sha1(b"".join(lit(f) for f in COMMUNS))


def cle(m):
    h = base.copy()
    for g in ("pieces", "mouv"):
        f = os.path.join(chemin.DOSSIER, "%s_%s_%s.py" % (g, FA.NOM, m))
        if os.path.exists(f): h.update(lit(f))
    return h.hexdigest()


def pret(m):
    f = os.path.join(CACHE, "mod_%s" % m); return all(os.path.exists(f + e) for e in (".blend", ".json", ".cle")) and open(f + ".cle").read() == cle(m)


faire = [m for m in MODULES if (m in OPT["modules"].split(",") if "modules" in OPT else not pret(m))]; print("a construire :", faire, "; repris :", [m for m in MODULES if m not in faire], flush=True); vivants = {}; echecs = []
while faire or vivants:
    for m in list(faire):
        if len(vivants) >= PLACES: break
        faire.remove(m); a = ["module=" + m, "dans=" + CACHE, "brut"]; j = open(os.path.join(CACHE, "mod_%s.log" % m), "w")
        vivants[m] = (subprocess.Popen([B, *O, "--python", os.path.join(chemin.COMMUN, "construire.py"), "--", TRAV, *a], stdin=subprocess.DEVNULL, stdout=j, stderr=subprocess.STDOUT), time.time(), cle(m), j)
    for m, (p, t, c, j) in list(vivants.items()):
        if p.poll() is None: continue
        del vivants[m]; j.close(); s = open(j.name, encoding="utf-8", errors="replace").read(); bon = "\nrange " in s
        if bon: open(os.path.join(CACHE, "mod_%s.cle" % m), "w").write(c)
        else: echecs.append(m)
        print("%-13s %s en %.0f s : %s" % (m, "range" if bon else "ECHEC", time.time() - t, next((l for l in s.splitlines() if l.startswith("module ")), s[-300:])), flush=True)
    time.sleep(1.0)
if echecs: raise SystemExit("ECHECS : %s" % echecs)
if "seulement" not in OPT:
    print("reunion", flush=True); r = subprocess.run([B, *O, "--python", os.path.join(chemin.COMMUN, "construire.py"), "--", TRAV, "pieces=" + CACHE], stdin=subprocess.DEVNULL, stdout=open(os.path.join(TRAV, "c_construire.log"), "w"), stderr=subprocess.STDOUT); s = open(os.path.join(TRAV, "c_construire.log"), encoding="utf-8", errors="replace").read()
    print("\n".join(l[:200] for l in s.splitlines() if l.startswith(("atlas", "module", "ilot", "Error", "enregistre", "decor sans", "triangles")) or "Error" in l), flush=True); print("CONSTRUIT" if "\nenregistre " in s else "ECHEC de la reunion", "%.0f s" % (time.time() - T0))
