import sys; sys.argv = ["x", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets2/outils/cam_xo2.npy"]
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets2/outils/cal_xo.py", encoding="utf8").read().split('if __name__')[0])
print("trappes relues (dx, da) :")
for p, u, s in zip(P, U, S): q = lire(u, s); print("  %+.1f:%+.2f,%+.2f" % (p[0] * s, q[0] - p[0], q[1] - p[2]), end="")
print()
for k in "ICE":
    R = G.RAILS[k]; t0, t1 = G.CARENAGES[k]["t"]
    for s in (1, -1):
        L = []
        for S_ in (-340, 0, 150, 300):
            for t in (t0, t1):
                q = np.array(R.pt(S_, 0, t)); x, a = q[0], q[2]
                # point de la peau a la meme abscisse
                h = 300.0
                for _ in range(8): w = np.array(R.pt(S_, h, t)); h += (float(G.y_bas(np.array([w[0]]), np.array([max(w[2], float(G.a_bf(w[0])) + .3)]))[0]) - w[1]) * 25.4
                L.append((S_, t, tuple(np.round(proj(c, [w], s)[0], 0).astype(int))))
        print(k, "gauche" if s > 0 else "droite", L)
