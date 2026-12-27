import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0]=[W+"commun",W+"gpu"]
import numpy as np, pieces_gpu_cable as P
ab = [P.abscisses(2.3, P.L_TOT - P.D_CONE - 2.2, P.FRETTES, z) for z in (0, .5)]; ab = [q[q > P.S_J + .6] for q in ab]
S = P.anneaux(P.SOL, P.S_J, P.L_TOT + 1.0, 17.5, 5.0, etats=(.3, .55, .8, 1.0), forces=[s + k * P.L_TIRET / 2 for i, s in enumerate(ab[0]) if i not in (3, 8, 12, 17) for k in (-1, 1)] + P.FRETTES[8:] + P.CONE(P.L_TOT))
print("LISTE frettes", np.round(np.array(P.FRETTES[7:]), 2)); print("LISTE anneaux rapportes au manchon", np.round(S - P.FRETTES[-1], 2)[-16:]); print("LISTE n", len(S))
for f in P.FRETTES[7:-1]: print("LISTE autour de", round(f,1), np.round(S[abs(S-f)<3]-f,2))
