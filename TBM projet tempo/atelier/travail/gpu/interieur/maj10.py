f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120]); t = t.replace(a, b)


# plots de cuivre : ils appartiennent au contacteur
rem(' + bo(S_A - 14, S_A + 14, 1179, ZR + 6, L_P - 19, L_P + 19, CU, .8) + bo(S_B - 14, S_B + 14, 1179, ZR, L_P - 19, L_P + 19, CU, .8)', '')
rem('+ bo(S_B - 30, S_A + 46, 1102, 1124, 57.6, 63, TOLE, 1)', '+ bo(S_B - 30, S_A + 46, 1102, 1124, 57.6, 63, TOLE, 1) + bo(S_A - 14, S_A + 14, 1179, ZR + 6, L_P - 19, L_P + 19, CU, .8) + bo(S_B - 14, S_B + 14, 1179, ZR, L_P - 19, L_P + 19, CU, .8)')
rem('z = ZR + 8; p = bo(S_A - 14, 508', 'z = ZR + 8.1; p = bo(S_A - 14, 508')
# pales gris fonce, pour que la rotation se devine derriere les lames noires
rem('q = q + nappe(np.array(A) * m, np.array(N_) * m, "plastique_noir")', 'q = q + nappe(np.array(A) * m, np.array(N_) * m, "gris_boitier")')
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))
