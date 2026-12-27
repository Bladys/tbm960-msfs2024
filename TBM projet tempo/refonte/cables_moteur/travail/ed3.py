from edite import ch
ch("neuf_moteur.py",[("D = sorted(set(u) | {float(a - d0) for a in L if .12 < a - d0 < l - .12 and min(abs(a - d0 - b) for b in u) > .07})",
"""D = set(u); P = np.asarray(P, float); g = [np.degrees(np.arccos(np.clip(np.dot(norme(P[i] - P[i - 1]), norme(P[i + 1] - P[i])), -1, 1))) if 0 < i < len(P) - 1 else 0 for i in range(len(P))]; tour = 0
    for a, k in zip(L, g):                                                                         # une section des que le cable a tourne de 14 degres
        if .12 < a - d0 < l - .12:
            tour += k
            if tour > 14 and min(abs(a - d0 - b) for b in u) > .07: D.add(float(a - d0)); tour = 0
    D = sorted(D)""")])
