import os
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
def fichier(nom, L):
    F = D + nom; s = open(F, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (nom, s.count(a), a[:90]); s = s.replace(a, b)
    open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok", nom)
s = open(D + "dessins_aile_equipement.py", encoding="utf-8").read(); i0 = s.index("    i = toile(2.3, .85); d = ImageDraw.Draw(i); m = i.height / 2;"); i1 = s.index("    i = toile(2.2, .60);")
fichier("dessins_aile_equipement.py", [(s[i0:i1], '''    # amarrage : la flèche monte vers la ferrure ; symétrique, elle reste juste sur l'aile droite
    i = toile(1.9, 1.15); d = ImageDraw.Draw(i); m = i.width / 2; d.polygon([(m, .04 * U), (m + .24 * U, .30 * U), (m + .085 * U, .30 * U), (m + .085 * U, .47 * U), (m - .085 * U, .47 * U), (m - .085 * U, .30 * U), (m - .24 * U, .30 * U)], fill=ROUGE + (255,)); d.text((m, .66 * U), "TIE-DOWN", font=police(.27), fill=ROUGE + (255,), anchor="mm"); d.text((m, .98 * U), "JACK POINT", font=police(.27), fill=ROUGE + (255,), anchor="mm"); fini(i, dossier, "eq_amarrage", ROUGE)
'''),
 ('for y, t, k, st in ((.36, "JET-A FUEL", .36, "Bold"),', 'for y, t, k, st in ((.36, "JET-A-FUEL", .36, "Bold"),'), ('"FUELS, QUANTITY AND TYPE OF ADDITIVE"', '"FUELS QUANTITY AND TYPE OF ADDITIVE"'),
 ('d.text((m, y * U), t, font=police(k, st), fill=NOIR + (255,), anchor="mm")', 'd.text((m, y * U) if k > .3 else (.27 * U, y * U), t, font=police(k, st), fill=NOIR + (255,), anchor="mm" if k > .3 else "lm")')])
fichier("pieces_aile_equipement.py", [('e("eq_amarrage", FERRURE["x"] + 1.55, FERRURE["a"], "b", (0, 0, 1), 2.3, .85, "Repère du point d\'amarrage et de levage", "[R] marquage au catalogue ; [E] dessin")', 'e("eq_amarrage", FERRURE["x"] + 1.36, FERRURE["a"], "b", (0, 0, 1), 1.9, 1.15, "Repère du point d\'amarrage et de levage", "[R] marquage au catalogue ; [E] dessin")')])
