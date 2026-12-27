B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/cabine_parois/src/"
def rem(f, L):
    s = open(B + f, encoding="utf-8").read()
    for a, b in L: assert s.count(a) == 1, (f, s.count(a), a[:90]); s = s.replace(a, b)
    open(B + f, "w", encoding="utf-8", newline="\n").write(s); compile(s, f, "exec") if f.startswith(("pieces", "dessins")) else None
rem("pieces_fus_cabine_parois.py", [
 ('''def panneau(A, f, nu, C, trous=(), maille=(1.4, 8.0), fin=SABLE, bords=()):
    """nappe bornee par C moins les trous.''', '''def serre_u(C, pu=1.05, pa=7.0):
    """points ajoutes sur les longs cotes d'un contour (u, a) : sans eux, un bord droit dans le plan coupe tout droit au lieu de suivre la courbe de la paroi"""
    out = []
    for p, q in zip(C, np.roll(C, -1, 0)): n = max(1, int(math.ceil(max(abs(q[0] - p[0]) / pu, abs(q[1] - p[1]) / pa) - 1e-6))); out.append(p + (q - p) * (np.arange(n) / n)[:, None])
    return np.concatenate(out)


def panneau(A, f, nu, C, trous=(), maille=(1.4, 8.0), fin=SABLE, bords=()):
    """nappe bornee par C moins les trous.'''),
 ("        pan = lambda C, trous, bords: panneau(A, f, nu, C, trous, (1.35, 8.5), SABLE, bords);", "        pan = lambda C, trous, bords: panneau(A, f, nu, serre_u(C), trous, (1.35, 8.5), SABLE, bords);"),
 ("tr = T.direct(T.arrondi(_haut(k, q[:, 0], q[:, 1]), ray, .32));", "tr = T.direct(serre_u(T.arrondi(_haut(k, q[:, 0], q[:, 1]), ray, .32)));"),
])
print("ok")
