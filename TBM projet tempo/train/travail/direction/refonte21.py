"""refonte21 : pied des oreilles de la came d'apres la vue de face calee (steer1_11) : conges, bout en biais commun au bras et a l'oreille, bande arretee avant le biais, replat visible devant l'oreille droite."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("La droite deborde de 0,13 en arriere sur la piece reelle ; elle est mise a fleur, sinon le galet la traverse [E]\nOREILLES = [(1, 4.665, 29.15, .26, .55), (-1, 4.635, 29.135, 0.0, .29)]",
  "La droite va de -0,13 a +0,16 sur la piece reelle ; elle est mise a fleur, sinon le galet la traverse, et un peu amincie pour garder le replat devant elle [E]\nOREILLES = [(1, 4.665, 29.15, .26, .55), (-1, 4.635, 29.135, 0.0, .23)]")
r("""        o = prisme(P, repere(O, UZ, UX), z + za, z + zb, .035); o = o if s > 0 else inter(o, prisme(C, PXZ, 28, y1, 0), r=.025)   # le bout coupe du bras droit se prolonge sur l'oreille
        f = union(f, o, r=.13); trous.append(""", """        f = union(f, prisme(P, repere(O, UZ, UX), z + za, z + zb, .035), r=.16); trous.append(""")
r("""        if s < 0:                                                                             # le conge du pied ne deborde ni du bord avant ni du bout du bras
            f = inter(f, union(prisme(C, PXZ, 28, y1 + 1, 0), pave(tra(6, 29.5, 0), 9, 4, 9, 0)))
""", """        if s < 0:
""")
r("    poches = [prisme(vers_zx(courbe(", "    f = inter(f, prisme(C, PXZ, 28, y1 + 1, 0))                                               # le bout en biais du bras se prolonge sur l'oreille [C]\n    poches = [prisme(vers_zx(courbe(")
r("""        q = np.array(sorted([p for p in L if 2.8 < s * p[0]], key=lambda p: s * p[0])); u = (4.88 + dx - s * q[-2, 0]) / (s * q[-1, 0] - s * q[-2, 0]); q[-1] = q[-2] + min(1, u) * (q[-1] - q[-2]); t =""",
  """        q = np.array(sorted([p for p in L if 2.8 < s * p[0]], key=lambda p: s * p[0])); xb = 4.77 + dx; zb = float(np.interp(xb, s * q[:, 0], q[:, 1])); q = np.vstack([q[s * q[:, 0] < xb - .05], (s * xb, zb)]); t =""")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
