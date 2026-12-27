D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/scripts/"
def retouche(f, L):
    s = open(D + f, encoding="utf-8").read()
    for a, b in L:
        assert s.count(a) == 1, (f, s.count(a), a[:80]); s = s.replace(a, b)
    open(D + f, "w", encoding="utf-8").write(s)
retouche("donnees_faits.py", [
 ("""'BUS 2', '35 (probable)', '25 ou 35', '35 (probable)', 'monté, collerette BLANCHE fendue', "second signe 5 sûr ; premier signe 3 sur quatre images, un 2 n'est pas tout à fait exclu"),""",
  """'BUS 2', '35 probable, 25 non exclu', '25 ou 35', 'illisible', 'monté, collerette BLANCHE fendue', "second signe 5 sûr ; premier signe 3 probable, 2 non exclu : 25 ou 35"),"""),
 ("""'bouché', 'hors image', 'bouché', 'gravure présente, trou bouché comme STORM ; vu flou à 36:04', ''),""",
  """'semble bouché (flou)', 'hors image', 'bouché [E]', 'gravure présente ; semble bouché comme STORM', "une seule image, floue, à 36:04 : à confirmer"),"""),
])
retouche("ecrire_faits.py", [
 ('if v and w: return "les deux avions" if v == w else "avion de 2025 ; F-WWRJ diffère"',
  'if v and w and v != w: return "avion de 2025 ; F-WWRJ diffère"\n    if v and w: return "les deux avions" + {(1, 1): " (flou sur les deux)", (1, 0): " (flou sur celui de 2025)", (0, 1): " (flou sur F-WWRJ)"}.get(("flou" in d[4], "flou" in d[5]), "")'),
 ('Cinq ont une collerette de couleur : FADEC', 'Au moins cinq ont une collerette de couleur : FADEC'),
 ('Seuls STORM et ADF sont bouchés [M].', 'STORM est bouché [M]. ADF semble l\'être aussi, sur une image floue [E].'),
 ('second « 5 » à 0,94-0,95 contre 0,86).",', 'second « 5 » à 0,94-0,95 contre 0,86). Le calcul n\'a pas testé le zéro : c\'est l\'œil qui l\'écarte, face à cinq « 10 » témoins (`tetes_2493s_deux_chiffres.jpg`).",'),
 ('(0,79-0,87 contre 0,74-0,81). D\'où « 35 (probable) ».', '(0,79-0,87 contre 0,74-0,81). Donc « illisible » : 25 ou 35, et 35 est le plus probable.'),
 ('nb(lambda d: d[6] == "bouché"), nb(lambda d: d[6] == "—")), "",', 'nb(lambda d: d[6].startswith("bouché")), nb(lambda d: d[6] == "—")), "",'),
 ('Bouchée : %d. Plaque nue', 'Bouchée : %d, dont ADF à confirmer. Plaque nue'),
 ('"bouché", nb(lambda d: d[6] == "bouché"), "nue"', '"bouché", nb(lambda d: d[6].startswith("bouché")), "nue"'),
 ('STORM et ADF : disque noir plat à fin cercle gris, au ras de la plaque.', 'STORM : disque noir plat à fin cercle gris, au ras de la plaque. ADF semble pareil, image floue [E].'),
 ('RADIO ALTI montés ; STORM et ADF bouchés"', 'RADIO ALTI montés ; STORM bouché ; ADF semble bouché, image floue [E]"'),
 ('("Disjoncteurs", "disjoncteurs", "5/5"', '("Disjoncteurs", "disjoncteurs", "4/5"'),
 ('montre=txt, qualite_sur_5=5)', 'montre=txt, qualite_sur_5=4)'),
 ('(montés, chiffre non lu). LDG GEAR : 35 probable, à confirmer.",', '(montés, chiffre non lu) ; LDG GEAR (25 ou 35, 35 plus probable). Six valeurs viennent de l\'avion d\'essai seul.",\n "Collerettes d\'AP SERVOS, FLAPS et AIL TRIM : têtes cachées sur l\'avion de 2025. F-WWRJ n\'a aucune collerette, il ne permet donc pas de trancher.",\n "ADF : bouché ou monté, à confirmer sur une image nette.",'),
])
print("retouches faites")
