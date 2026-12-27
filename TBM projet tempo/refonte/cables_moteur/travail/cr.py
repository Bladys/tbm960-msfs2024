"""cr.py : assemble COMPTE_RENDU.md (texte de cr_texte.md + tableaux.md corrige + tubes_table.md)"""
import re
T = open("tableaux.md", encoding="utf-8").read(); P = T.split("\n\n"); tri, bud, role = [next(p for p in P if p.lstrip().startswith(k)) for k in ("| Pièce | Source", "| Budget", "| Pièce | À quoi")]
VRAI = {"COMPRESSEUR_CLIM": 11391, "ALTERNATEUR_SECOURS": 10838, "DEMARREUR_GENERATEUR": 6015, "RAMPES_CARBURANT": 771}
L = []
for l in tri.split("\n"):
    c = l.split(" | ")
    n = c[0].strip("| ")
    if n in VRAI: assert c[3].strip() == "0", l; c[3] = str(VRAI[n]); l = " | ".join(c)
    L.append(l)
tri = "\n".join(L)
R = {"TRESSES": "Câbles et tresses électriques du compartiment, leurs fiches, cosses, manchons et attaches : chacun relie deux équipements ou un équipement à la cloison.", "FAISCEAUX": "Câbles blancs du moteur : capteurs, sondes T5, régulateurs, allumeurs ; chacun va d'une prise à une prise.", "COLLIERS": "Colliers coussinés et passe-câbles qui tiennent les faisceaux blancs.", "CONNECTEURS": "Connecteurs des faisceaux blancs : embase, bague moletée, joint bleu, manchon noir.", "INJECTEURS": "Quatorze injecteurs, chacun sur sa bride à deux écrous : ils pulvérisent le carburant dans la chambre.", "RAMPES_CARBURANT": "Double rampe : deux tubes courts d'un injecteur au suivant, une bague à chaque bout."}
r = []
for l in role.split("\n"):
    n = l.split(" | ")[0].strip("| ")
    r.append("| %s | %s |" % (n, R[n]) if n in R else l)
X = open("cr_texte.md", encoding="utf-8").read()
for k, v in (("@TRI@", tri), ("@BUDGET@", bud), ("@ROLE@", "\n".join(r)), ("@TUBES@", open("tubes_table.md", encoding="utf-8").read().strip())): assert X.count(k) == 1, k; X = X.replace(k, v)
open("../COMPTE_RENDU.md", "w", encoding="utf-8", newline="\n").write(X); print(len(X))
