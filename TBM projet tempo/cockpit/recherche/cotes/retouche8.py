# -*- coding: utf-8 -*-
def charge(f): return open(f, encoding="utf-8").read()
def ecrit(f, s): open(f, "w", encoding="utf-8").write(s)
def rr(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:90]); return s.replace(a, b)
s = charge("elements.py"); s = rr(s, 'ajoute("plaque des disjoncteurs", "", Z9, DE, [-22.10, -6.33, -119.4], 196., 211.,', 'ajoute("plaque des disjoncteurs", "", Z9, DE, [-22.10, -6.33, -119.4], 196., 213.,'); ecrit("elements.py", s)
s = charge("postmod3.py")
s = rr(s, '"cas de la figure du manuel : c\'est celui à construire")', '"cas de la figure du manuel : c\'est celui à construire ; seulement SANS option ANCILL (même case que la garde ANCILL)")')
s = rr(s, '"même pièce que MICRO / MASK ; taille reprise de celle-ci', '"même case que CB LIGHT du bas : jamais les deux ; même pièce que MICRO / MASK ; taille reprise de celle-ci')
ecrit("postmod3.py", s)
s = charge("ecrire_faits.py")
D = "Choix par défaut : SANS option ANCILL, comme la figure 7.3.6 du manuel ; CB LIGHT est alors en case basse gauche. Avec ANCILL, la garde ANCILL prend cette case et CB LIGHT monte en colonne. Jamais les deux dans la même case."
s = rr(s, '« option » = seulement avec l\'option ANCILL ; vide = identique.")', '« option » = seulement avec l\'option ANCILL ; vide = identique.")\nw("- **' + D.replace(" : SANS", "** : SANS", 1) + '")')
s = rr(s, 'marques={"D": "document officiel"', 'choix_par_defaut="' + D + '", marques={"D": "document officiel"')
s = rr(s, 'hauteur_mm suit la pente de la tôle.",', 'hauteur_mm suit la pente de la tôle. null = non relevé ou sans objet (point, vis, texte, repère, axe).",')
s = rr(s, 'nombre=len(E_), elements=E_,', 'nombre=len(E_), elements=[{**dict.fromkeys(("id", "nom", "code", "zone", "norme", "x", "y", "a", "largeur_mm", "hauteur_mm", "saillie_mm", "forme", "plan", "methode", "incertitude_mm", "marque", "note")), **d} for d in E_],')
s = rr(s, 'ensure_ascii=False, indent=1)', 'ensure_ascii=False, indent=1, allow_nan=False)')
s = rr(s, '("Cabine, volume", "3,5 m³", "D", "guide Daher", "")', '("Cabine, volume", "3,5 m³ (123 cu.ft)", "D", "guide Daher, dimensions intérieures", "")')
ecrit("ecrire_faits.py", s); print("ok")
