# -*- coding: utf-8 -*-
"""Construit les onze modules du fuselage dans des Blender separes, seulement ceux dont la source a change, puis les reunit et range les textures.
python construire_tout.py <dossier des sources> <dossier de travail> [places=5] [modules=a,b : ne refait que ceux-la] [seulement=1 : sans la reunion]"""
import sys, os, glob, hashlib, subprocess, time
SRC, TRAV = sys.argv[1], sys.argv[2]; OPT = dict(a.split("=", 1) for a in sys.argv[3:]); PLACES = int(OPT.get("places", 5)); B = os.environ["B52WIN"]; O = os.environ["BOPT"].split(); CACHE = os.path.join(TRAV, "modules"); os.makedirs(CACHE, exist_ok=True)
MODULES = __import__("re").search(r'MODULES = "([a-z_ ]+)"', open(os.path.join(SRC, "mouvement_fus.py"), encoding="utf-8").read()).group(1).split(); T0 = time.time()
COMMUNS = [f for f in sorted(glob.glob(SRC + "/*.py")) if not os.path.basename(f).startswith(("pieces_fus_", "dessins_fus_", "cuire", "peindre", "patine", "etiquettes", "finaliser", "exporter", "verifier", "exportation", "comportements", "rendre", "decoration", "voir", "controle", "collisions", "dessiner", "msfs", "atlas", "articulation", "construire", "niveaux", "coque", "assembler", "ajuster", "file_attente", "photos", "cuisson"))]
lit = lambda f: open(f, "rb").read().replace(b"\r", b"")
base = hashlib.sha1(b"".join(lit(f) for f in COMMUNS))


def cle(m):
    h = base.copy(); h.update(lit(os.path.join(SRC, "pieces_fus_%s.py" % m)))
    if m == "coffre": h.update(lit(os.path.join(SRC, "pieces_fus_peau.py")))
    if m in ("sieges", "cabine_parois", "cabine_meubles"): h.update(lit(os.path.join(SRC, "pieces_fus_cabine.py")))
    return h.hexdigest()


def pret(m):
    f = os.path.join(CACHE, "mod_%s" % m); return all(os.path.exists(f + e) for e in (".blend", ".json", ".cle")) and open(f + ".cle").read() == cle(m)


faire = [m for m in MODULES if (m in OPT["modules"].split(",") if "modules" in OPT else not pret(m))]; print("a construire :", faire, "; repris :", [m for m in MODULES if m not in faire], flush=True); vivants = {}; echecs = []
while faire or vivants:
    for m in list(faire):
        while os.path.exists("H:/TBM 980/TBM 960/TBM projet tempo/refonte/PAUSE_JEU") or (os.path.exists("H:/TBM 980/TBM 960/TBM projet tempo/refonte/ATTENTE") and open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/ATTENTE").read().strip() == "1"): time.sleep(3)      # essai dans le jeu en cours
        if len(vivants) >= PLACES: break
        if m == "coffre" and ("peau" in faire or "peau" in vivants): continue
        dep = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/DEPART"      # un seul depart a la fois dans tout le PC ; le regulateur rend le passage toutes les 8 s
        try: os.mkdir(dep)
        except OSError:
            try:
                if time.time() - os.path.getctime(dep) > 60: os.rmdir(dep)
            except OSError: pass
            break
        faire.remove(m); a = ["module=" + m, "dans=" + CACHE, "brut"] + (["avec=PEAU_AV_V@" + os.path.join(CACHE, "mod_peau.blend")] if m == "coffre" else []); j = open(os.path.join(CACHE, "mod_%s.log" % m), "w")
        vivants[m] = (subprocess.Popen([B, *O, "--python", os.path.join(SRC, "construire_fus.py"), "--", TRAV, *a], stdin=subprocess.DEVNULL, stdout=j, stderr=subprocess.STDOUT), time.time(), cle(m), j)
    for m, (p, t, c, j) in list(vivants.items()):
        if p.poll() is None: continue
        del vivants[m]; j.close(); s = open(j.name, encoding="utf-8", errors="replace").read(); bon = "\nrange " in s
        if bon: open(os.path.join(CACHE, "mod_%s.cle" % m), "w").write(c)
        else: echecs.append(m)
        print("%-13s %s en %.0f s : %s" % (m, "range" if bon else "ECHEC", time.time() - t, next((l for l in s.splitlines() if l.startswith("module ")), s[-300:])), flush=True)
    time.sleep(1.0)
if echecs: raise SystemExit("ECHECS : %s" % echecs)
if "seulement" not in OPT:
    print("reunion", flush=True); r = subprocess.run([B, *O, "--python", os.path.join(SRC, "construire_fus.py"), "--", TRAV, "pieces=" + CACHE], stdin=subprocess.DEVNULL, stdout=open(os.path.join(TRAV, "c_construire.log"), "w"), stderr=subprocess.STDOUT); s = open(os.path.join(TRAV, "c_construire.log"), encoding="utf-8", errors="replace").read()
    print("\n".join(l[:200] for l in s.splitlines() if l.startswith(("atlas", "module", "ilot", "Error", "enregistre", "decor sans", "triangles")) or "Error" in l), flush=True); print("CONSTRUIT" if "\nenregistre " in s else "ECHEC de la reunion", "%.0f s" % (time.time() - T0))
