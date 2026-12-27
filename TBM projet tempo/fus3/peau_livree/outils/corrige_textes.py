# -*- coding: utf-8 -*-
"""Textes montres au proprietaire dans les modules des autres lots (mouvement 12) : accords, notes de travail, numeros de plaquette. A lancer une fois, apres la fusion.
python corrige_textes.py <dossier src> [ecrit]      sans "ecrit" : compte seulement. Chaque remplacement tient dans une ligne ; rien d'autre ne bouge."""
import sys, os, re, ast
R = {
 "pieces_fus_cabine.py": [(r'(: )consigne (\d+")', r'\1plaquette n° \2', 16)],
 "pieces_fus_vitrage.py": [(r'(: )placard (\d+")', r'\1plaquette n° \2', 3), (r'("\[M\] \[O\] )placard (\d+")', r'\1plaquette n° \2', 1), (r'(\[O\] fig\. 7\.3\.14, )placard (\d+")', r'\1plaquette n° \2', None)],
 "pieces_fus_porte_cabine.py": [(r'(libelle=")Placard (\d+ : )', r'\1Plaquette n° \2', 5)],
 "pieces_fus_porte_pilote.py": [(r'(\[O\] manuel, (?:section 2\.9, )?)placard (1\b)', r'\1plaquette n° \2', None)],
 "pieces_fus_coffre.py": [(r'(\[O\] texte, )placard (\d+)', r'\1plaquette n° \2', 2), (r" : à montrer seulement branché, trappe ouverte", "", 1), (r"Étiquette de la trappe de parc, illisible sur les photos : traits sans texte inventé", "Étiquette de la trappe de la prise de parc", 1),
                          (r"(Deux lignes claires sur la bande intérieure de la trappe), illisibles sur les photos", r"\1", 1), (r"(Étiquette blanche à filet noir du coffret crème), illisible sur les photos : trait sans texte inventé", r"\1", 1)],
 "pieces_fus_karman.py": [(r'"Plaque (28|29)( de la porte|, face)', r'"Plaquette n° \1\2', 2), (r'("Ferrure d\'attache %s de l\'aile %s : [^"]*" % \(lib, )cote\)', r'\1cote.replace("droit", "droite"))', 1)],
 "comportements_fus.py": [(r"(<TOOLTIPS_TITLE_ID>)Oxygene(</TOOLTIPS_TITLE_ID>)", r"\1Oxygène\2", 1)]}
D = sys.argv[1]; ecrit = "ecrit" in sys.argv[2:]
for f, L in R.items():
    p = os.path.join(D, f)
    if not os.path.exists(p): print(f, ": absent"); continue
    s = t = open(p, encoding="utf-8", newline="").read()
    for a, b, n in L:
        U = []
        for l in t.split("\n"):
            if l.lstrip().startswith("#"): U.append(l); continue
            U.append(re.sub(a, b, l))
        k = sum(len(re.findall(a, l)) for l in t.split("\n") if not l.lstrip().startswith("#")); t = "\n".join(U); print("%-28s %2d remplacement(s)%s  %s" % (f, k, "" if n in (None, k) else "  ATTENDU %d" % n, a[:70]))
    ast.parse(t)
    if ecrit and t != s: open(p, "w", encoding="utf-8", newline="").write(t)
print("ecrit" if ecrit else "essai : rien n'est ecrit")
