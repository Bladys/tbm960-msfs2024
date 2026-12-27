import os, re
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
i = s.index("FERRURE = dict("); j = s.index("\n", i)
s = s[:i] + '''FERRURE = dict(x=171.0, a=-163.6, l=1.50, h=1.33, trou=.39)                      # [M] place : N850BN, caméra calée sur quatre plaques et deux purges (1,2 px) : x 171,0 a -163,7 ; par rapport au bout de la nacelle du radar : x 170,5 a -163,3 ; F-HEGM, où la ferrure dépasse derrière la queue du radar, confirme à .4 in près. Forme : F-HAHF EBACE 651 (11,3 px/in) et N961PG : bout en demi-cercle, trou ROND de 20 mm, de même centre ; les photos montrent la ferrure et son reflet dans la peau, d'où les 45 mm et le trou allongé de la cote commune''' + s[j:]
r('''    for s in (.28, .865): k = float(np.interp(s, st, f)); t = .24; y, z = w * k * math.cos(t), h * k * math.sin(t); p = PEAU.point(D([(-s * L, -y)]), z)[0]; M = D.reperes([(-s * L, 0)])[0]; n_ = M[:3, :3] @ norme((.10, -math.cos(t) / w, math.sin(t) / h)); Mv.append(F.repere(p - n_ * .005, n_, M[:3, 0]))
''', '''    for a, cotes in ((-150.95, (1, -1)), (-153.30, (1, -1))): Mv += [pose(EVENT["x"] + 1.12 * q, a, "b", .005) for q in cotes]      # vis de fixation sur la plaque, de part et d'autre de l'ogive [M] trois vues sur N850BN, les deux du côté du bout d'aile aussi sur F-HAHF EBACE 651, à .15 in près ; la quatrième [E] par symétrie
''')
r('dict(p=T.seme(petite_vis(.20, 8, "vis_peinte"), Mv), nom="EQ_MISE_A_L_AIR_VIS", libelle="Deux vis de la mise à l\'air libre", ref="[P] F-HAHF EBACE"', 'dict(p=garde_sens(T.seme(vis_rase(.24), Mv)), nom="EQ_MISE_A_L_AIR_VIS", libelle="Quatre vis de la mise à l\'air libre", ref="[M] N850BN, F-HAHF EBACE 651"')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok equipement")
