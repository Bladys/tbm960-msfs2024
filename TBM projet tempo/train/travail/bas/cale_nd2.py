import re
s = open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/cale_nd.py", encoding="utf-8").read()
# variante : le genou et l'oreille ne servent plus au calage, seulement a la verification ; base du cone (X .80) et pointe
s = s.replace('D["genou"] = (pr(N + [1.05, 0, 0], "COMPAS_HAUT")[0] - (85, 421)) / 3', 'D["genou"] = (pr(N + [XG, 0, 0], "COMPAS_HAUT")[0] - (85, 421)) / PG').replace('- (482, 436)) / 3', '- (482, 436)) / PG').replace('- (1130, 400)) / 8', '- (1130, 400)) / 6')
s = s.replace("best = None\n", "XG, PG = .72, 3.\nbest = None\n")
s = s.replace('D, pri = res(best.x, True)\n', 'D, pri = res(best.x, True); G_ = K.etat(1.0, best.x[7], best.x[8] * 10, 0)\nfor x in (.8, 1.05, 1.41): print("   genou X", x, proj(best.x, N + [x, 0, 0], "COMPAS_HAUT", G_)[0])\n')
exec(compile(s, "cale_nd2", "exec"))
