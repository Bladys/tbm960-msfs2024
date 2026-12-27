# coupe durites() en deux fonctions (avant, arriere) pour que deux correcteurs puissent travailler sans se gener ; le resultat doit etre identique
import ast, sys
p = sys.argv[1]; t = open(p, encoding="utf-8").read(); i = t.index("def durites():"); j = t.index("def vanne_cloison():"); f = t[i:j]
m1 = "    # deux gaines du montant arriere"; m2 = "    # gaine annelee noire : air de refroidissement"; m0 = "    # grande gaine rouge : condenseur"; mr = "    return r_, g, h, n_"
for m in (m0, m1, m2, mr): assert f.count(m) == 1, m
tete = f[:f.index(m0)]; A1 = f[f.index(m0):f.index(m1)]; B = f[f.index(m1):f.index(m2)]; A2 = f[f.index(m2):f.index(mr)]
av = tete.replace("def durites():", "def durites_avant():").replace('"""Gaines anti-feu, gaines annelees, faisceaux tresses et leurs colliers, d\'apres la video."""', '"""Gaines et faisceaux du compartiment devant et le long du moteur (grande gaine rouge, gaines annelees, tresses vertes, nappe du bas), d\'apres la video."""')
ar = tete.replace("def durites():", "def durites_arriere():").replace('"""Gaines anti-feu, gaines annelees, faisceaux tresses et leurs colliers, d\'apres la video."""', '"""Gaines et cables du coin arriere (montant, demarreur, climatisation, carburant, huile), d\'apres la video."""')
assert av != tete.replace("def durites():", "def durites_avant():")
g = av + A1 + A2 + mr + "\n\n\n" + ar + B + "    return r_, Piece(), h, n_\n\n\n" + 'def durites():\n    """Gaines anti-feu, gaines annelees, faisceaux tresses et leurs colliers."""\n    return tuple(a + b for a, b in zip(durites_avant(), durites_arriere()))\n\n\n'
t = t[:i] + g + t[j:]; ast.parse(t); open(p, "w", encoding="utf-8", newline="\n").write(t); print("ok", len(A1), len(B), len(A2))
