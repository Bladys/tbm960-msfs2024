import sys; sys.path.insert(0, __file__.rsplit("ed_roue2", 1)[0]); from edite import edite
edite("pieces_train_roue.py", [
("[CREUX] * (g - 2) + [f] * 2 + [LEVRE_FIN] * (len(LEVRE) - 1) + [f] * (len(FUT) - g - len(LEVRE) + 1)", "[CREUX] * (g - 2) + [f] * 2 + [f] * (len(LEVRE) - 3) + [LEVRE_FIN] * 2 + [f] * (len(FUT) - g - len(LEVRE) + 1)"),
('R = Relief(CONE, LETTRES); W = Relief(VOILE, LETTRES);', 'R = Relief(CONE, LETTRES); W = Relief(VOILE, LETTRES); B = Relief(VOILE, CREUX);'),
("W.tablette(a + 64.3, a + 91.5, 1.735, .100); W.tablette(a + 301.7, a + 327.5, 1.755, .096)", "B.tablette(a + 64.3, a + 91.5, 1.735, .100); B.tablette(a + 301.7, a + 327.5, 1.755, .096)      # cases vides : meme teinte que le voile"),
("return (R.p + W.p).T(FACE[c])", "return (R.p + W.p + B.p).T(FACE[c])"),
('s = S_VOILE; f = "visserie"; w = "cadmium_jaune"; R0,', 's = S_VOILE; f = "acier_nu"; w = "cadmium_jaune"; R0,'),
('"[P] [V]", "PNEU", True, niv=1)\n    S = [q', '"[P] [V]", "PNEU", True, niv=1, densite=4.0)      # poils de .7 mm : a la densite commune, leur couleur debordait sur le noir\n    S = [q'),
])
edite("construire_train.py", [
('("R", "ROUE", 2048))', '("R", "ROUE", 4096))'),
('cote = taille - (64 if lettre == "R" else 0);', 'cote = taille - (taille // 32 if lettre == "R" else 0);'),
])
edite("cuire_train.py", [('R=("roue", CU.TA // 2))', 'R=("roue", CU.TA))')])
