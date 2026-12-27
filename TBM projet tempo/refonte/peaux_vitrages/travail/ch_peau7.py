L = [("""            for R in _morceaux(P, (P[:, 2] <= a0 + .3) & (P[:, 2] >= a1 - .3) & ~cache(P)):""",
"""            Q = _limite(P, a0 + (.3 if t == "AV" else 0), a1 - (.3 if t == "AR" else 0))
            for R in _morceaux(Q, ~cache(Q)) if len(Q) > 2 else []:"""),
("""def _morceaux(P, g):
""", """def _limite(P, a0, a1):
    \"\"\"partie de la ligne entre les bras a0 et a1, coupee net a la jonction de deux troncons : posee sur les deux, elle s'y doublait et faisait des tirets noirs. Un joint pose juste sur la jonction va au troncon de derriere.\"\"\"
    P = np.asarray(P, float); Q = [P[0]]
    for p, q in zip(P[:-1], P[1:]): Q += [p + (q - p) * s for s in sorted((b - p[2]) / (q[2] - p[2]) for b in (a0, a1) if min(p[2], q[2]) + 1e-6 < b < max(p[2], q[2]) - 1e-6)] + [q]
    Q = np.array(Q); m = (Q[:, 2] <= a0 + 1e-6) & (Q[:, 2] >= a1 - 1e-6); Q = Q[m]
    return Q if len(Q) and np.abs(Q[:, 2] - a1).max() > 1e-4 else Q[:0]


def _morceaux(P, g):
""")]
