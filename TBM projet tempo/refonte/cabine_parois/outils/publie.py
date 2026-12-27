# -*- coding: utf-8 -*-
"""Publie la zone cabine_parois dans les sources partagees : python publie.py <SF : dossier src/fuselage partage> [essai]
Mes deux fichiers sont copies ; dans les fichiers partages, seules mes lignes changent (rustines.py : « remplace ou s'arrete »).
Chaque fichier est ecrit a cote, compile, puis mis en place d'un coup (os.replace), apres une relecture qui verifie que personne ne l'a change entre-temps. Rien n'est ecrit si une seule etape echoue.
Avec « essai » : tout est verifie, rien n'est mis en place."""
import os, sys, py_compile, shutil, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rustines as RU

SF = sys.argv[1]; ESSAI = "essai" in sys.argv[2:]; AV = os.path.join(os.path.dirname(RU.ICI), "avant", "publie_" + time.strftime("%H%M%S")); PRETS = []
lis = lambda f: open(f, encoding="utf-8", newline="").read()

for f in RU.FICHIERS + RU.MIENS:
    c = os.path.join(SF, f); vieux = lis(c) if os.path.exists(c) else None; crlf = vieux is not None and "\r\n" in vieux
    if f in RU.MIENS: neuf = lis(os.path.join(RU.SRC, f)).replace("\r\n", "\n")
    else: neuf = RU.applique(f, vieux.replace("\r\n", "\n"))
    if crlf: neuf = neuf.replace("\n", "\r\n")
    if neuf == vieux: print("inchange      ", f); continue
    t = c + ".parois_tmp"; open(t, "w", encoding="utf-8", newline="").write(neuf)
    try: py_compile.compile(t, cfile=t + "c", doraise=True)
    except Exception as e: os.remove(t); raise SystemExit("ne compile pas, rien n'est publie : %s %s" % (f, e))
    os.remove(t + "c"); PRETS.append((f, c, t, vieux))

if ESSAI:
    for f, c, t, v in PRETS: print("pret (essai)  ", f, "%d -> %d caracteres" % (len(v or ""), os.path.getsize(t))); os.remove(t)
    sys.exit(0)
for f, c, t, v in PRETS:                                                          # derniere relecture, puis mise en place
    if (lis(c) if os.path.exists(c) else None) != v:
        for _, _, q, _ in PRETS:
            if os.path.exists(q): os.remove(q)
        raise SystemExit("change entre-temps par un autre auteur, relancer : " + f)
os.makedirs(AV, exist_ok=True)
for f, c, t, v in PRETS:
    if v is not None: shutil.copy2(c, os.path.join(AV, f))
    for k in range(20):
        try: os.replace(t, c); break
        except PermissionError: time.sleep(.3)
    else: raise SystemExit("fichier tenu par un autre programme : " + f)
    print("publie        ", f)
print("copies d'avant :", AV)
