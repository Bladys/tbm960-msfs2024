W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/"
def patch(f, R):
    b = open(W + f, "rb").read(); crlf = b"\r\n" in b; t = b.decode("utf-8").replace("\r\n", "\n")
    for a, c in R:
        assert t.count(a) == 1, (f, t.count(a), a[:110]); t = t.replace(a, c)
    open(W + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print("ok", f, len(R))
patch("patch_avion.py", [
    ("[Version]\nmajor = 1\nminor = 0\n\n[DynamicParameters]", "[Version]\nmajor = 1\nminor = 1\n\n[DynamicParameters]"),
    ("portes et escaliers animes, coffre avant, prise de parc, train avant, moteur PT6E-66XT et helice a cinq pales.", "portes et escaliers animés, coffre avant, prise de parc, train avant, moteur PT6E-66XT et hélice à cinq pales."),
    ("""('ui_additional_information = "Avion de test, le fuselage viendra plus tard"', 'ui_additional_information = "Avion de test : les ailes et le train principal manquent"')])""",
     """('ui_additional_information = "Avion de test, le fuselage viendra plus tard"', 'ui_additional_information = "Avion de test : les ailes et le train principal manquent"'),
    ("; [D] valeur par defaut, sans cabine (avion reel : 4 places en plus des 2 avant)\\ncapacity = 0", "; [D] places en plus des deux avant\\ncapacity = 4")])
# noms montres au joueur dans la fenetre des charges : 15 caracteres au plus [D]
remplace("common/config/flight_model.cfg", [("station_name.%d = %s\\n" % x[:2], "station_name.%d = %s\\n" % (x[0], x[2])) for x in (
    (2, "MilieuGauche", "Milieu gauche"), (3, "MilieuDroit", "Milieu droit"), (4, "ArriereGauche", "Arrière gauche"), (5, "ArriereDroit", "Arrière droit"), (6, "SouteArriere", "Soute arrière"))] + [("station_name.7 = SouteAvant", "station_name.7 = Soute avant")])"""),
    ('"Portes et escaliers, cote gauche"', '"Portes et escaliers, côté gauche"'), ("\"Cabine vue de l'arriere, vers le poste\"", "\"Cabine vue de l'arrière, vers le poste\""), ("\"Empennage vu de l'arriere gauche\"", "\"Empennage vu de l'arrière gauche\""),
    ("""external_camera_distance = 45.0\\n")])\n""", """external_camera_distance = 45.0\\n")] + [('Description = "%s"\\n' % a, 'Description = "%s"\\n' % b) for a, b in (
    ("Pilote - plus pres des instruments", "Pilote - plus près des instruments"), ("Regard a gauche en arriere", "Regard à gauche en arrière"), ("Regard a gauche", "Regard à gauche"), ("Regard un peu a gauche", "Regard un peu à gauche"),
    ("Regard a droite en arriere", "Regard à droite en arrière"), ("Regard a droite", "Regard à droite"), ("Regard un peu a droite", "Regard un peu à droite"), ("Regard derriere", "Regard derrière"), ("Helice vue de face", "Hélice vue de face"),
    ("Prise d'air sous le cone", "Prise d'air sous le cône"), ("Sortie d'echappement gauche", "Sortie d'échappement gauche"), ("Nez entier cote droit", "Nez entier, côté droit"), ("Dessus du capot vu de derriere a gauche", "Dessus du capot vu de derrière à gauche"),
    ("Nez entier de trois quarts avant gauche, temoin", "Nez entier de trois quarts avant gauche, témoin"))])\n"""),
    ("""'name = "Cone noir"')""", """'name = "Cône noir"')""")])
patch("src/fuselage/comportements_fus.py", [
    ("""<UPDATE_CODE>%s sp0 l0 (L:1:TBM960_%s, Bool) != if{ l0 (&gt;L:1:TBM960_%s, Bool) '%s'_n l0 (&gt;K:2:%s) }</UPDATE_CODE>""",
     """<UPDATE_CODE>%s sp0 l0 (L:1:TBM960_%s, Bool) != (L:1:TBM960_%s_PRET, Bool) ! or if{ 1 (&gt;L:1:TBM960_%s_PRET, Bool) l0 (&gt;L:1:TBM960_%s, Bool) '%s'_n l0 (&gt;K:2:%s) }</UPDATE_CODE>"""),
    ('""" % (note, ident, ouvert, ident, ident, circuit, evenement)', '""" % (note, ident, ouvert, ident, ident, ident, ident, circuit, evenement)'),
    ("entre les deux, le joueur garde la main.\"\"\"", "entre les deux, le joueur garde la main. Au chargement, un premier ordre met la lampe d'accord avec la porte (variable _PRET).\"\"\"")])
patch("fait_paquet.sh", [
    ('[ -d "$SP/avion/vignettes" ] && "$PY"', '[ -d "$SP/avion/vignettes" ] || echo "ATTENTION : pas de dossier avion/vignettes, les vignettes du menu montrent encore le nez seul"\n[ -d "$SP/avion/vignettes" ] && "$PY"')])
