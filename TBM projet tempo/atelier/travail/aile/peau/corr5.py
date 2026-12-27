F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:110]); s = s.replace(a, b)
rem('T_SP[0][1] - t)) > .01, -1.05, .35)', 'T_SP[0][1] - t)) > .01, -1.55, .35)')
# bord des peaux au joint du bout d'aile : tous les points de la limite commune jusque sous le boudin
rem('bout = np.concatenate([[q], L[i:k + 1]])[::-1]', 'bout = np.concatenate([[q], L[i:k + 1], L[k + 1:][L[k + 1:, 1] < v_de(av_h, G.X_BOUDIN_FIN - JEU_S, "h") - .25]])[::-1]')
rem('bout = np.concatenate([L[k - 1:i + 1], [q]])', 'bout = np.concatenate([L[:k - 1][L[:k - 1, 1] > v_de(av_b, G.X_BOUDIN_FIN - JEU_S, "b") + .25], L[k - 1:i + 1], [q]])')
# facettes : une ligne de plus derriere les boudins (extrados), lignes courtes pres du coin du bout d'aile (intrados)
rem('longe(av_h, "h", .95, 111.2, 229.8)), j)', 'longe(av_h, "h", .95, 111.2, 229.8) + longe(av_h, "h", 3.0, 32.5, 109.4, pas=9.0) + longe(av_h, "h", 3.0, 111.2, 229.0, pas=9.0)), j)')
rem('longe(av_b, "b", .95, 109.9, 229.8, tr)), j)', 'longe(av_b, "b", .95, 109.9, 229.8, tr) + refends((233.6, 235.5, 237.1), lambda x: 0.0, lambda x: -151.0, "b", marge=.55, pas=1.7)), j)')
compile(s, F, "exec"); open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
