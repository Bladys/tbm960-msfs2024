A, B = E.BOUT_BAS[2], E.BOUT_BAS[0]; print("A", A, "B", B, "L", np.linalg.norm(B - A), "JD", E.A_JD(np.array([43.3, 42, 41, 40.3, 37.5])))
u = (B - A) / np.linalg.norm(B - A); n = np.array([-u[1], u[0]]); n = n if n[1] > 0 else -n
for s in (2.76, 6.8): print(s, A + s * u + .42 * n, A + s * u)
for y in (45.45, 43.08, 40.3): print(y, "bout", np.interp(y, E.BOUT_BAS[:, 0], E.BOUT_BAS[:, 1]), "jd", float(E.A_JD(y)), "ba", float(E.ba_derive(y)))
for a in (-363.6, -372, -380, -386, -392): t = np.linspace(0, np.pi, 1201); P = E._coque(t, np.full(1201, a)); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); v = d / l[:, None]; w = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))); print(a, "tour", w.sum(), "long", l.sum(), "wmax", w.max(), "a th", np.degrees(t[int(w.argmax())]))
