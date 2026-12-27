# -*- coding: utf-8 -*-
"""Toute la chaine du train dans UN seul Blender : la machine n'en laisse tourner que six a la fois, chaque lancement coute dix minutes de file.
bl chaine.py <plan.json>          le plan est relu apres chaque etape : on peut y ajouter la suite pendant qu'il tourne
plan : {"essai": "<dossier>", "atlas": 1024, "etapes": [["dessine"], ["construit", ...options], ["cuit", "TSR"], ["peint", "TSR"], ["finit"], ["voir", "<dossier images>", "vues=phare", ...], ["exporte"], ["py", "<script sans Blender>", ...], ["bl", "<script>", ...]]}
Un echec de construit, cuit, peint, finit ou exporte arrete tout ; les autres etapes continuent. Journaux : <essai>/journaux/<numero>_<etape>.log et chaine.log."""
import sys, os, json, time, runpy, subprocess, traceback
MOI = os.path.dirname(os.path.abspath(__file__)); S = os.path.normpath(os.path.join(MOI, "..", "..", "avion", "src")).replace("\\", "/"); PY = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/venv/Scripts/python.exe"
PLAN = sys.argv[sys.argv.index("--") + 1]; lit = lambda: json.load(open(PLAN, encoding="utf-8")); P = lit(); E = P["essai"].replace("\\", "/"); os.environ["ATLAS"] = str(P.get("atlas", 1024)); J = E + "/journaux"; os.makedirs(J, exist_ok=True); os.makedirs(E + "/projet/texture", exist_ok=True); SUITE = open(J + "/chaine.log", "a", encoding="utf-8")
base = set(sys.modules); NOM = dict(T="TRAIN", S="SOUTE", R="ROUE")


def dit(t): SUITE.write("%s %s\n" % (time.strftime("%H:%M:%S"), t)); SUITE.flush()


def journal(f):
    sys.stdout.flush(); sys.stderr.flush(); d = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC); os.dup2(d, 1); os.dup2(d, 2); os.close(d)


def dans_blender(script, *a):
    for m in [m for m, x in list(sys.modules.items()) if m not in base and str(getattr(x, "__file__", None) or "").replace("\\", "/").lower().startswith((S.lower(), MOI.replace("\\", "/").lower()))]: del sys.modules[m]
    sys.argv = ["blender", "--background", "--python", script, "--", *a]
    try: runpy.run_path(script, run_name="__main__")
    except SystemExit as e:
        if e.code not in (None, 0): raise RuntimeError("code de sortie %s" % e.code)


def dehors(script, *a):
    p = subprocess.run([PY, "-X", "utf8", "-B", script, *a], stdout=1, stderr=2)
    if p.returncode: raise RuntimeError("code de sortie %d" % p.returncode)


def vide():
    """Retire tout ce qu'une etape precedente a laisse ouvert (construire_train.py part d'une scene vide)."""
    import bpy
    for c in ("objects", "meshes", "materials", "images", "actions", "curves", "lights", "cameras", "armatures", "collections"):
        for x in list(getattr(bpy.data, c)): getattr(bpy.data, c).remove(x)
    for k in [k for k in bpy.context.scene.keys() if k in ("cachees", "decors", "ppi_T", "ppi_S", "ppi_R")]: del bpy.context.scene[k]


def etape(q):
    k, a = q[0], [str(x) for x in q[1:]]
    if k == "atlas": os.environ["ATLAS"] = a[0]          # taille des planches pour la suite
    elif k == "dessine": dehors(S + "/dessiner_train.py", E)
    elif k == "construit": vide(); dans_blender(S + "/construire_train.py", E, *a)
    elif k == "cuit": dans_blender(S + "/cuire_train.py", E, *a)
    elif k == "peint":
        for l in a[0]:
            for s in ("ALBD", "COMP", "NORM"):
                f = E + "/projet/texture/TBM960_%s_%s.png" % (NOM[l], s)
                if os.path.exists(f): os.remove(f)                     # c'etait un lien vers l'image du projet commun : on n'ecrit jamais dedans
        dehors(S + "/peindre_train.py", E, E + "/projet/texture", a[0])
    elif k == "finit": dans_blender(S + "/finaliser_train.py", E, E + "/projet")
    elif k == "voir": dans_blender(MOI + "/voir.py", *([] if a[0].endswith(".blend") else [E + "/projet/TBM960_TRAIN.blend"]), *a)
    elif k == "exporte": dans_blender(S + "/exporter_train.py", E + "/projet", E + "/cache")
    elif k == "py": dehors(*a)
    elif k == "bl": dans_blender(*a)
    else: raise ValueError("etape inconnue " + k)


sys.stdout.reconfigure(line_buffering=True); i = 0; dit("depart, plan %s" % PLAN)
while True:
    L = lit()["etapes"]
    if i >= len(L): break
    q = L[i]; i += 1; t = time.time(); journal("%s/%02d_%s.log" % (J, i, q[0])); dit("%02d %s ..." % (i, " ".join(str(x) for x in q)[:160]))
    try: etape(q); dit("%02d %s fini en %.0f s" % (i, q[0], time.time() - t))
    except BaseException as e:
        traceback.print_exc(); sys.stderr.flush(); dit("%02d %s ECHEC en %.0f s : %s" % (i, q[0], time.time() - t, repr(e)[:300]))
        if q[0] in ("construit", "cuit", "peint", "finit", "exporte"): break
dit("fin de la chaine")
