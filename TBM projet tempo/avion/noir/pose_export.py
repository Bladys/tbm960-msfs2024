# ajoute les films de la derive (jeu "J") a exporter_fus.py ; remplacement exact ou arret ; a passer apres la fusion de l'atelier des niveaux
import sys
p = sys.argv[1]; s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
if '"VEIJ"' in s: print("deja fait"); sys.exit(0)
r('SRC[n]["atlas"] not in "VEI"]', 'SRC[n]["atlas"] not in "VEIJ"]')
r('if o["atlas"] in "VLEI":', 'if o["atlas"] in "VLEIJ":')
r('imm = [x for x in L if SRC[x]["atlas"] == "I"]', 'imm = [x for x in L if SRC[x]["atlas"] in "IJ"]')
r("# l'image de l'immatriculation couvre exactement le carre 0-1 : les sommets deplaces par l'allegement y sont ramenes", "# l'image de l'immatriculation couvre exactement le carre 0-1, ou la part ecrite dans o[\"cadre\"] : les sommets deplaces par l'allegement y sont ramenes")
r('b = (a - a.min(0)) / (a.max(0) - a.min(0)); u.foreach_set("uv", b.ravel())', 'b = (a - a.min(0)) / (a.max(0) - a.min(0)); k_ = np.array(list(SRC[x].get("cadre", (0, 0, 1, 1))), np.float32); b = (k_[:2] + b * (k_[2:] - k_[:2])).astype(np.float32); u.foreach_set("uv", b.ravel())')
open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", nl)); print("films de derive ajoutes a l'export")
