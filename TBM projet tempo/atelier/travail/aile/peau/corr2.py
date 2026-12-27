F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_peau.py"; s = open(F, encoding="utf-8").read(); n0 = len(s)
def rem(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:80]); s = s.replace(a, b)
rem('# ================================================================== 1-2. PEAUX\n', '''def bord_carenage(k, a0, a1, t_lim, n=7, marge=4.0):
    """bord interieur (cote fuselage) de la decoupe d'un rail : 4 mm SOUS la base du carenage fixe, dont le plan s'affine vers l'avant, sans depasser la cote commune t_lim (mm) ; aucune fente visible a cote du carenage [M] XO125 au RIAT 2019, aile droite vue du fuselage"""
    R = G.RAILS[k]; D = G.CARENAGES[k]; s0, t0 = D["fixe"][0][0], D["t"][0]; bout = dict(I=20.0, C=3.0, E=8.0)[k]; O = np.asarray(R.pt(0, 0, 0), float); a = lin(a0, a1, n); t = np.full(n, float(t_lim)); x = np.full(n, O[0])
    for _ in range(12):
        y = y_bas(x, a); x = O[0] + (t / 25.4 - (y - O[1]) * U[1] - (a - O[2]) * U[2]) / U[0]; q = (np.stack([x, y, a], 1) - O) @ G.R_VOLET * 25.4; t = np.maximum(t_lim, bout + (t0 - bout) * np.clip((q - s0) / (-10.0 - s0), 0, 1) ** .34 + marge)
    return uv(x, a, "b")


# ================================================================== 1-2. PEAUX
''')
rem('uv(float(x_dans(FIXE_E, A_CE)), A_CE, "b"), bord_plan_t(COUPE_E, A_CE, plan_a(COUPE_E, G.LEVRE_B), pas=2.0)', 'uv(float(x_dans(FIXE_E, A_CE)), A_CE, "b"), bord_carenage("E", A_CE, plan_a(COUPE_E, G.LEVRE_B), COUPE_E[1])')
rem('R += [bord_plan_t(FIXE_I, A_CI, plan_a(FIXE_I, G.LEVRE_B), pas=2.0), uv(X0, float(G.LEVRE_B(X0)), "b")] if float(x_dans(FIXE_I, A_CI)) > X0 + .1 else [uv(X0, A_CI, "b")]', 'R += [bord_carenage("I", A_CI, plan_a(FIXE_I, G.LEVRE_B), FIXE_I[1]), uv(X0, float(G.LEVRE_B(X0)), "b")]')
open(F, "w", encoding="utf-8", newline="\n").write(s); print("ecrit", n0, "->", len(s))
