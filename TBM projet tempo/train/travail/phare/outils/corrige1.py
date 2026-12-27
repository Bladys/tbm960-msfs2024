f="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_phare.py"
t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:80]); t=t.replace(a,b)
r('''v = revolution([(-.01, .088), (.030, .094)''','''v = revolution([(-.02, .088), (.030, .094)'''); r('''revolution([(-.01, .088), (-.01, 0)], 14, "visserie")''','''revolution([(-.02, .088), (-.02, 0)], 14, "visserie")''')
# berceau
a=t.index('    g = [(-.706, -1.925)'); b=t.index('    y = PIED + EP_TOLE / 2 + .010; p = p + bloc(rect(.857')
t=t[:a]+'''    g = [(-.692, -1.925)] + arc(-.902, PIED + .210, .210, 0, -90, 5) + [(-1.255, PIED), (-1.300, PIED)]; d = [(.588, -1.935)] + arc(.403, PIED + .185, .185, 0, -90, 5) + [(-.560, PIED)]; n = len(g)
    p = p + tole(g, EP_TOLE, [Z_G[0]] * (n - 1) + [Z_G[0] + .05], [Z_G[1]] * (n - 1) + [Z_G[1] - .03], f) + tole(d, EP_TOLE, *Z_D, f)
'''+t[b:]
# boulons
a=t.index('    # deux boulons transversaux M5'); b=t.index('    # vis de serrage du collier')
t=t[:a]+'''    # deux boulons transversaux M5 : tete et rondelles a gauche, grande rondelle, ecrou noirci et bout filete a droite, touches de peinture rouge
    for y in N_["trous_y"]:
        g = le_long((X_P[1], y, N_["trous_z"]), (1, 0, 0), (0, 0, 1)); p = p + (tube(.010, .031, .09, .195, 18, jaune, .006) + tube(.037, .058, .09, .195, 18, jaune, .006) + six_pans(.315, .132, fin=jaune, z0=.057) + tige(N_["x"][0] - X_P[1] - .21, .07, .095, 10, sombre)).T(g)
        d = le_long((N_["x"][0], y, N_["trous_z"]), (-1, 0, 0), (0, 0, 1)); q = revolution([(.010, .10), (.010, .285), (.020, .300), (.042, .300), (.052, .285), (.052, .10)], 24, jaune, ferme=True, seuil=20)
        q = q + revolution([(.045, 0), (.045, .170), (.066, .170), (.076, .150), (.076, 0)], 12, sombre, seuil=30) + six_pans(.276, .105, fin=sombre, z0=.070) + revolution([(.165, 0), (.165, .128), (.205, .128), (.222, .112), (.222, 0)], 12, sombre, seuil=30) + filets(.215, .345, .098, .044, sombre)
        q = q + secteur([(.040, .150), (.058, .150), (.060, .200), (.056, .268), (.040, .268)], -20, 38, 3, "rouge_vif") + secteur([(.168, .110), (.168, .133), (.207, .133), (.226, .112), (.226, .100)], -50, 70, 4, "rouge_vif") + secteur([(.236, .080), (.236, .101), (.330, .101), (.330, .080)], -60, 80, 4, "rouge_vif")
        p = p + q.T(d)
'''+t[b:]
r('''    p = p + filets(-xd - .02, .553, .069, .040, jaune, 8, .014).T(MC @ V)''','''    p = p + (tige(-xd - .02, .50, .056, 8, jaune) + filets(-xd + .040, -xg - .040, .069, .047, jaune, 7, .014) + filets(.368, .553, .069, .047, jaune, 7, .014)).T(MC @ V)''')
r('''p = p + revolution([(0, .17), (.012, .20)''','''p = p + revolution([(0, 0), (0, .17), (.012, .20)''')
r('''fin=gris, z0=.006, deux_faces=True).T(rot("Z", 30)) + revolution([(.225, .205), (.262, .205)''','''fin=gris, z0=.010, deux_faces=True).T(rot("Z", 30)) + revolution([(.225, 0), (.225, .205), (.262, .205)''')
r('''fins=[gris] * 4 + ["teflon"] * 2)''','''fins=[gris] * 5 + ["teflon"] * 2)''')
r('''    q = q + extrusion([(-.050, .010), (.036, .014), (.042, .226), (-.040, .220)], .214, .2235, fin="rouge_vif").T(repere((0, 0, 0), (1, 0, 0), (0, 1, 0))).T(np.eye(4))''','''    q = q + extrusion([(.004, .022), (.098, .020), (.092, .228), (.020, .226)], .205, .2235, fin="rouge_vif").T(repere((0, 0, 0), (1, 0, 0), (0, 1, 0)))''')
r('''p = p + revolution([(0, .125), (.020, .118)''','''p = p + revolution([(0, 0), (0, .125), (.020, .118)'''); r('''p = p + revolution([(-.02, .125), (.052, .125)''','''p = p + revolution([(-.02, 0), (-.02, .125), (.052, .125)''')
r('''p = p + revolution([(-1.40, .42), (-1.985, .42)''','''p = p + revolution([(-1.40, 0), (-1.40, .42), (-1.985, .42)'''); r('''revolution([(.140, .285), (.190, .285)''','''revolution([(.140, 0), (.140, .285), (.190, .285)''')
open(f,"w",encoding="utf-8").write(t)
