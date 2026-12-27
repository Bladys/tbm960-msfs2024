"""Reunit les huit lots de corrections du fuselage : avion/src/fuselage = base commune + differences de chaque lot (fusion a trois branches par fichier).   python fusion_fus.py [garde]"""
import os, subprocess, shutil, sys, ast, re
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; B = W + "fus3/base/src/"; D = W + "avion/src/fuselage/"; lit = lambda f: open(f, "rb").read().replace(b"\r\n", b"\n"); L = "pare_brise hublots porte_cabine cabine porte_pilote coffre empennage peau_livree".split(); conf = []; ETAT = sys.argv[1] if len(sys.argv) > 1 else "src"
if os.path.isdir(D): shutil.rmtree(D)
shutil.copytree(B, D, ignore=shutil.ignore_patterns("__pycache__")); T = W + "avion/_"


def fus(mine, base, their, lab):
    for k, v in zip("mbt", (mine, base, their)): open(T + k, "wb").write(v)
    r = subprocess.run(["git", "merge-file", "-p", "-L", "REUNI", "-L", "BASE", "-L", lab, T + "m", T + "b", T + "t"], capture_output=True); return r.stdout, r.returncode


FIN = {}
for l in L:
    d = W + "fus3/%s/%s/" % (l, ETAT)
    for n in sorted(os.listdir(d)):
        if not os.path.isfile(d + n) or n == "developpement.npz" or n == "visionneur_modele.html": continue
        if not n.endswith((".py", ".json", ".npz", ".md")): print("ignore", l, n); continue
        t = open(d + n, "rb").read() if n.endswith(".npz") else lit(d + n); b = (open(B + n, "rb").read() if n.endswith(".npz") else lit(B + n)) if os.path.exists(B + n) else b""
        if t == b: continue
        if n.endswith(".npz"): print("%-13s TABLE %s : a refaire ou a choisir" % (l, n)); conf.append((l, n)); continue
        if n == "finitions.py":
            bl = b.decode().split("\n"); FIN[l] = [x for x in t.decode().split("\n") if x not in bl]; print("%-13s finitions : %d lignes" % (l, len(FIN[l]))); continue
        m = lit(D + n) if os.path.exists(D + n) else b""
        if m == b: open(D + n, "wb").write(t); print("%-13s copie  %s" % (l, n)); continue
        s, c = fus(m, b, t, l); open(D + n, "wb").write(s); print("%-13s FUSION %s conflits %d" % (l, n, c))
        if c: conf.append((l, n))
t = lit(D + "finitions.py").decode(); lignes = t.split("\n"); fin = next(i for i, x in enumerate(lignes) if x.startswith("}") and i > 40); ajout = []
for l, q in FIN.items():
    for x in q:
        g = re.match(r'\s*"(\w+)"\s*:', x)
        if not g: print("finition illisible (", l, ") :", x[:160]); conf.append((l, "finitions.py")); continue
        nom = g.group(1); ou = [i for i, y in enumerate(lignes) if re.match(r'\s*"%s"\s*:' % nom, y)]
        if ou: lignes[ou[0]] = x; print("finition modifiee", nom, "par", l)
        else: ajout.append(x); print("finition AJOUTEE", nom, "par", l, "(126 au plus)")
lignes[fin:fin] = ajout; open(D + "finitions.py", "w", encoding="utf-8", newline="\n").write("\n".join(lignes))
for k in "mbt":
    if os.path.exists(T + k): os.remove(T + k)
for n in sorted(os.listdir(D)):
    if n.endswith(".py"):
        try: ast.parse(open(D + n, encoding="utf-8").read())
        except SyntaxError as e: print("SYNTAXE", n, e.lineno, e.msg)
print("CONFLITS", conf)
