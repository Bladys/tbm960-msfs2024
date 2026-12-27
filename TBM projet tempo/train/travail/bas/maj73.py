P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


r("sinon les longs triangles qui partent du trou font des trainees. trous", "sinon les longs triangles qui partent du trou font des trainees ; la paroi du trou recoit ses normales exactes. trous")
r("N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-12)\n", "N0 /= np.maximum(np.linalg.norm(N0, axis=1, keepdims=True), 1e-12)\n    G = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-12)\n")
r("""            if a.find(V[i])[2] < 1e-4: continue
            for l in np.nonzero(v == i)[0]:
                if abs(R[l] @ u) < .5: continue
""", """            if a.find(V[i])[2] < 1e-4: continue
            e = c - V[i]; e -= (e @ u) * u; e /= max(np.linalg.norm(e), 1e-9)
            for l in np.nonzero(v == i)[0]:
                if abs(G[l // 3] @ u) < .5: R[l] = e; continue
""")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj73 ok")
