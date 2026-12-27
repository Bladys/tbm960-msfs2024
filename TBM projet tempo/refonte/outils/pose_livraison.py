# -*- coding: utf-8 -*-
"""Range dans le projet ce qu'une chaine a fabrique dans son propre dossier. Rien n'est perdu : chaque fichier remplace est d'abord mis de cote, et un lien physique n'est jamais ecrit a travers.
    python pose_livraison.py <projet fabrique> <projet qui recoit> modeles=TBM960_X,TBM960_Y [textures=TBM960_X_,TBM960_Z_] [fichiers=TBM960_X.blend,...] cote=<dossier de mise de cote> [essai=1]
L'identifiant et les comportements du .xml en service sont gardes (seuls les niveaux de detail viennent du neuf, sauf comportements=neufs). Une fiche .png.xml deja la garde ses reglages. Sans effet au second passage."""
import filecmp, glob, json, os, re, shutil, sys
A = [a for a in sys.argv[1:] if "=" not in a]; O = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); F, P = map(os.path.abspath, A[:2]); COTE = os.path.abspath(O["cote"]); ESSAI = O.get("essai") == "1"; liste = lambda k: [x for x in O.get(k, "").split(",") if x]
assert F != P and os.path.isdir(os.path.join(P, "model")), P
STABLE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion")); q = os.path.realpath(P)      # la version stable ne recoit jamais rien, quelle que soit l'ecriture du chemin
while True:
    if os.path.exists(STABLE) and os.path.exists(q) and os.path.samefile(q, STABLE): sys.exit("ECHEC  %s mene a la version stable : interdit" % P)
    if os.path.dirname(q) == q: break
    q = os.path.dirname(q)


def comps(t):
    """composants des comportements : {nom: texte sans commentaires ni blancs}"""
    u = re.sub(r"(?s)<!--.*?-->", "", t); k = u.find("<CompileBehaviors"); return {m.group(1): re.sub(r"\s+", " ", m.group(0)).strip() for m in re.finditer(r'(?ms)^\t\t<Component ID="(\w+)"[^>]*?(?:/>|>.*?^\t\t</Component>)', u[k:] if k >= 0 else "")}


lit = lambda p: open(p, encoding="utf-8").read(); C = []; X = {}
for m in liste("modeles"):
    x = os.path.join("model", m + ".xml"); t = lit(os.path.join(F, x)); L = re.findall(r'ModelFile="([^"]+)"', t); assert L, m
    for g in L: C += [os.path.join("model", g), os.path.join("model", json.load(open(os.path.join(F, "model", g), encoding="utf-8"))["buffers"][0]["uri"])]
    if os.path.exists(os.path.join(P, x)):
        v = lit(os.path.join(P, x)); g = lambda s: re.search(r'<ModelInfo\b[^>]*?guid="([^"]+)"', s).group(1)
        if O.get("comportements") == "neufs": t = t.replace(g(t), g(v))
        else:
            a, b = comps(v), comps(t); q = sorted(n for n in b if a.get(n) != b[n])
            if q: print("A VOIR %s : comportements de la source pas repris (le .xml en service est garde ; comportements=neufs les prend) : %s" % (m, ", ".join(q)))
            lods = lambda s: re.search(r"(?s)<LODS>.*?</LODS>", s).group(0); t = v.replace(lods(v), lods(t))
    X[x] = t
for d in sorted(d for d in os.listdir(F) if d == "texture" or d.startswith("texture.")):
    for p in liste("textures"):
        for f in sorted(glob.glob(os.path.join(F, d, p + "*.png*"))):
            r = os.path.relpath(f, F)
            if not (r.endswith(".xml") and os.path.exists(os.path.join(P, r))) and os.path.isdir(os.path.join(P, d)): C.append(r)
C += [f for f in liste("fichiers") if os.path.exists(os.path.join(F, f))]; C = sorted(set(C)); q = [f for f in C if not os.path.exists(os.path.join(F, f))]
if q: sys.exit("ECHEC  il manque dans la fabrication : " + ", ".join(q))
n = 0


def cote(r):
    a, b = os.path.join(P, r), os.path.join(COTE, r)
    if os.path.exists(a) and not os.path.exists(b): os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)      # le premier passage garde l'original ; les suivants n'y touchent plus


for r in C:
    a, b = os.path.join(F, r), os.path.join(P, r)
    if os.path.exists(b) and filecmp.cmp(a, b, shallow=False): continue
    n += 1; print(("poserait " if ESSAI else "pose ") + r)
    if not ESSAI: cote(r); os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b + ".neuf"); os.replace(b + ".neuf", b)
for r, t in X.items():
    b = os.path.join(P, r)
    if os.path.exists(b) and lit(b) == t: continue
    n += 1; print(("poserait " if ESSAI else "pose ") + r)
    if not ESSAI: cote(r); open(b + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(b + ".neuf", b)
print("LIVRAISON : %d fichier(s) sur %d pose(s), anciens dans %s" % (n, len(C) + len(X), COTE))
