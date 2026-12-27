# Range dans le projet le moteur et le capot fabriques par moteur_final.sh. Rien n'est perdu : chaque fichier remplace est d'abord mis de cote.
# usage : bash refonte/outils/moteur_pose.sh <dossier de moteur_final> [projet=<dossier du projet>] [travail=<dossier de travail, ou non>] [essai=1 : dit ce qu'il ferait, sans rien copier] [force=1 : meme si un controle est rouge]
#   par defaut : projet = refonte/avion/projet, travail = refonte/avion/travail_m (cartes cuites et moteur1.blend, utiles pour repeindre une planche plus tard)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
[ -n "$1" ] || { echo "usage : moteur_pose.sh <dossier de moteur_final> [projet=] [travail=] [essai=1] [force=1]"; exit 2; }
case "$1" in [A-Za-z]:*|/*) F="$(cygpath -m "$1")";; *) F="$R/essais/$1";; esac; shift
P_="$A/projet"; TR="$A/travail_m"; ESSAI=0; FORCE=0; for a in "$@"; do case "$a" in projet=*) P_="${a#projet=}";; travail=*) TR="${a#travail=}";; essai=1) ESSAI=1;; force=1) FORCE=1;; esac; done
"$PY" -X utf8 -B - "$F" "$P_" "$TR" $ESSAI $FORCE <<'PY'
import os, sys, glob, shutil, time, re
F, P, T, essai, force = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1", sys.argv[5] == "1"; b = os.path.join(F, "bilan.txt"); lignes = open(b, encoding="utf-8").read().split("\n") if os.path.exists(b) else []; fin = [l for l in lignes if "=== fini" in l]
if not fin or ", code 0" not in fin[-1]:
    print("la derniere fabrication n'est pas entierement verte :", fin[-1] if fin else "aucune fin dans bilan.txt")
    if not force: sys.exit("arret (force=1 pour poser quand meme)")
L = []
for m, n in (("MOTEUR", 6), ("CAPOT", 5)):
    d = [os.path.join("model", "TBM960_%s_LOD%d%s" % (m, i, x)) for i in range(n) for x in (".gltf", ".bin")] + [os.path.join("model", "TBM960_%s.xml" % m)]; L += d
for f in sum((glob.glob(os.path.join(F, "projet", d, "TBM960_%s_*.png*" % n)) for d in ("texture", "texture.BLANC_NEUTRE", "texture.NOIR_INTEGRAL") for n in ("MOTEUR", "ALENTOUR", "CAPOT", "GAUFRE", "TAMIS")), []): L.append(os.path.relpath(f, os.path.join(F, "projet")))
L += [f for f in ("TBM960_MOTEUR.blend", "TBM960_MOTEUR_EXPORT.blend", os.path.join("model", "bilan_triangles_moteur.json")) if os.path.exists(os.path.join(F, "projet", f))]; L = sorted(set(L)); q = [f for f in L if not os.path.exists(os.path.join(F, "projet", f))]
if q: sys.exit("il manque dans la fabrication : " + ", ".join(q))
C = [(os.path.join(F, "projet", f), os.path.join(P, f)) for f in L] + ([(f, os.path.join(T, os.path.relpath(f, os.path.join(F, "travail")))) for f in glob.glob(os.path.join(F, "travail", "**", "*"), recursive=True) if os.path.isfile(f)] if T != "non" else [])
cote = os.path.join(os.path.dirname(os.path.abspath(P)), "avant_moteur_" + time.strftime("%d%m_%Hh%M")); n = o = 0
for a, c in C:
    o += os.path.getsize(a); n += os.path.exists(c)
print("%d fichiers, %.0f Mo, vers %s%s ; %d fichiers existants mis de cote dans %s" % (len(C), o / 1e6, P, "" if T == "non" else " et " + T, n, cote))
if essai: print("\n".join(os.path.relpath(c, os.path.dirname(P)) for _, c in C[:80])); sys.exit()
for a, c in C:
    os.makedirs(os.path.dirname(c), exist_ok=True)
    if os.path.exists(c): v = os.path.join(cote, os.path.relpath(c, os.path.dirname(os.path.abspath(P)))); os.makedirs(os.path.dirname(v), exist_ok=True); shutil.copy2(c, v)
    shutil.copy2(a, c + ".neuf")
    if c.endswith(".xml") and os.path.basename(os.path.dirname(c)) == "model" and os.path.exists(c):      # le modele garde son identifiant
        g = [re.search(r'guid="(\{[^"]+\})"', open(x, encoding="utf-8").read()).group(1) for x in (c, a)]; t = open(a, encoding="utf-8").read().replace(g[1], g[0]); open(c + ".neuf", "w", encoding="utf-8", newline="\n").write(t)
    os.replace(c + ".neuf", c)      # un lien vers un autre dossier n'est jamais ecrit a travers
print("pose terminee")
PY
c=$?; cd "/h/TBM 980/TBM 960"; exit $c
