import pathlib, os
f = pathlib.Path(__file__).resolve().parent.parent / "ecran2" / "outils" / "construire.py"; t = f.read_text(encoding="utf-8")
def r(a, b):
    global t; assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("""# Usage : construire.py [--base] [--sortie=fichier.js]
#   sans option : les quatre morceaux de base, plus 2b_simbrief.js et 2c_pistes.js s'ils existent, places entre 2_calculs.js et 3_pages.js
#   --base      : les quatre morceaux de base seulement, meme si 2b ou 2c existent
#   --sortie=   : ecrit ailleurs, pour essayer sans toucher au fichier livre
""", """# Usage : construire.py [--sortie=fichier.js]     --sortie= : ecrit ailleurs, pour essayer sans toucher au fichier livre
""")
r("""MORCEAUX = ("1_base.js", "2_calculs.js", "2b_simbrief.js", "2c_pistes.js", "3_pages.js", "4_instrument.js"); FACULTATIFS = ("2b_simbrief.js", "2c_pistes.js")
options = sys.argv[1:]; inconnues = [o for o in options if o != "--base" and not re.match(r"--sortie=.", o)]
""", """MORCEAUX = ("1_base.js", "2_calculs.js", "2b_simbrief.js", "2c_pistes.js", "2d_vol.js", "3a_saisie.js", "3_pages.js", "3b_vol.js", "3c_perfs.js", "3d_reglages.js", "4_instrument.js")
options = sys.argv[1:]; inconnues = [o for o in options if not re.match(r"--sortie=.", o)]
""")
r("""pris = [n for n in MORCEAUX if n not in FACULTATIFS or ("--base" not in options and (S / n).is_file())]
t = "".join(x if x.endswith("\\n") else x + "\\n" for x in ((S / n).read_text(encoding="utf-8-sig") for n in pris))
""", """t = "".join(x if x.endswith("\\n") else x + "\\n" for x in ((S / n).read_text(encoding="utf-8-sig") for n in MORCEAUX))
""")
r("""t.count("\\n"), "lignes ; morceaux :", ", ".join(pris))""", """t.count("\\n"), "lignes ;", len(MORCEAUX), "morceaux")""")
n = f.with_name(f.name + ".neuf"); n.write_text(t, encoding="utf-8", newline="\n"); os.replace(n, f); print("construire.py ok")
