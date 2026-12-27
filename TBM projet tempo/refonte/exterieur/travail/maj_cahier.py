f = "../CAHIER.md"; s = open(f, encoding="utf-8").read()
def rempl(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60]); s = s.replace(a, b)
rempl("queue 18 au plus, aile droite 13 au plus (`03`, `15`).", "queue 18 au plus, aile droite 13 au plus (`03`, `15`). Les hublots droits sont entre 5 et 26 mm de N961PG, dans l'incertitude des photos : ne pas les bouger.")
rempl("`cockpit_d/integration/outils/cabine.py` retire les pièces de cabine devant a −152,4 ; celles-ci (`pieces_fus_vitrage.py` l. 328 à 330) partent avec (supposé)", "`cockpit_d/integration/outils/cabine.py` coupe CABINE_MESH devant a −152,4 (il allait jusqu'à z −2,42 dans la 0.7.0, il s'arrête à z −3,87 dans la copie) ; ces pièces (`pieces_fus_vitrage.py` l. 328 à 330) partent avec")
rempl("couleur du joint de la trappe avant vue de dehors. **À faire choisir**", "couleur du joint de la trappe avant vue de dehors ; place des hublots droits à 3 cm près (le dernier est 26 mm trop en avant d'après N961PG, 32 mm trop en arrière d'après le relevé de N90KJ : nous sommes entre les deux). **À faire choisir**")
open(f, "w", encoding="utf-8").write(s); print(len(s.split("\n")), "lignes", len(s), "signes")
