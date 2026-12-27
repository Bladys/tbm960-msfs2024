import os
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_equipement.py"; s = open(F, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
r('T.seme(vis_plate(.25, 8, .008), Mb)', 'T.seme(vis_plate(.25, 8, .024), Mb)')
r('N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(((C - [-X0, 8.0]) * N).sum(1).mean()); k, H, C, C1, N, m =', '''N /= np.linalg.norm(N, axis=1, keepdims=True); N *= np.sign(((C - [-X0, 8.0]) * N).sum(1).mean()); lg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = np.stack([(np.exp(-.5 * ((lg - q) / .30) ** 2)[:, None] * np.gradient(lg)[:, None] * N).sum(0) for q in lg]); N /= np.linalg.norm(N, axis=1, keepdims=True)      # directions adoucies : le bout de la queue a deux coins
    k, H, C, C1, N, m =''')
open(F + ".bord", "w", encoding="utf-8", newline="\n").write(s); os.replace(F + ".bord", F); print("ok")
