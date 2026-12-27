"""Apres fusion_fus.py : corrections tardives de l'empennage, textes, fichiers communs du nez, mes retouches, etiquettes de la prise de parc.   python apres_fusion.py"""
import os, subprocess, shutil, sys, ast, re
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; B, D, N = W + "fus3/base/src/", W + "avion/src/fuselage/", W + "avion/src/"; lit = lambda f: open(f, "rb").read().replace(b"\r\n", b"\n"); T = W + "avion/_"; PY = sys.executable
# 1. empennage : ce que son constructeur a ajoute apres la copie de la base
for n in ("pieces_fus_empennage.py", "mouv_fus_empennage.py"):
    for k, f in zip("mbt", (D + n, B + n, W + "fuselage/src/" + n)): open(T + k, "wb").write(lit(f))
    r = subprocess.run(["git", "merge-file", "-p", "-L", "REUNI", "-L", "BASE", "-L", "TARDIF", T + "m", T + "b", T + "t"], capture_output=True); open(D + n, "wb").write(r.stdout); print("empennage tardif", n, "conflits", r.returncode)
for k in "mbt": os.remove(T + k)
# 2. mes retouches (avant les textes : elles cherchent les libelles d'origine)
r = subprocess.run([PY, "-X", "utf8", "-B", W + "avion/moi_fus.py", D], capture_output=True, text=True, encoding="utf-8"); print(r.stdout, r.stderr[-1500:])

# 3. textes
print(subprocess.run([PY, "-X", "utf8", "-B", W + "fus3/peau_livree/outils/corrige_textes.py", D, "ecrit"], capture_output=True, text=True, encoding="utf-8").stdout)
# 4. fichiers communs : la version du nez fait foi
for n in ("cotes.py", "cotes_moteur.py", "cotes_train.py", "peau_ventre.py", "bombe_ventre.py", "pieces_pale.py", "comportements.py", "tole_froissee.py"):
    if os.path.exists(N + n): shutil.copyfile(N + n, D + n); print("copie du nez :", n)


def change(n, L):
    p = D + n; t = lit(p).decode("utf-8")
    for a, b, k in L:
        c = len(re.findall(a, t, re.S)); print("   %-28s %d trouve(s)%s  %s" % (n, c, "" if c == k else "  ATTENDU %d" % k, a[:80])); t = re.sub(a, lambda m, b=b: m.expand(b) if "\\" in b else b, t, flags=re.S)
    ast.parse(t); open(p, "w", encoding="utf-8", newline="\n").write(t)


# 5. la plaquette blanche EXTERNAL POWER est peinte sur le capot (decors.py du nez) : celle du fuselage ferait double emploi
change("pieces_fus_coffre.py", [(r'pose\("gpu_placard", "CAPOT_INF", KC\.point\(q, 0\)\[0\], KC\.normale\(q\)\[0\], \(0, 0, -1\), "[^"]*", "[^"]*"\)', "pass", 1)])
# 6. repere jaune de levage : place, taille et forme relevees sur F-HAHF (deux photos) [M]
change("pieces_fus_equipements.py", [(r'P, N = sur_flanc\(\[-20\.55\], \[-74\.80\], 1\); L\.append\(dict\(nom="cric_avant"(.*?), l=1\.98, h=2\.02,', r'P, N = sur_flanc([-19.95], [-75.02], 1); L.append(dict(nom="cric_avant"\1, l=1.92, h=1.50,', 1)])
change("dessins_fus_equipements.py", [(r't = Toile\(1\.98, 2\.02\); t\.poly\(\[[^\]]*\], jaune\); t\.garde\("cric_avant"\)', 't = Toile(1.92, 1.50); t.poly([(-.54, .68), (.54, .68), (.54, .06), (.90, -.54), (.70, -.68), (.13, -.06), (-.13, -.06), (-.70, -.68), (-.90, -.54), (-.54, .06)], jaune); t.garde("cric_avant")', 1)])
