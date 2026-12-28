S="refonte/porte6/src/pieces6_prise.py"; t=open(S,encoding="utf-8",newline="").read()
i=t.index("        z = np.flatnonzero(bas & ((Z[:, 0] > -121.5)"); j=t.index("          # contacts avec la glace et avec la droite",i)
new='''        A = np.linspace(-130, -114 if av else -147, 3000); c = np.stack([A, pt(A)], 1) + R * np.array([.178, 1.0]) * cs; z = np.flatnonzero(bas); dd = np.array([np.linalg.norm(Z[z] - p, axis=1).min() for p in c]); m = int(np.flatnonzero(dd > R)[-1]) if (dd > R).any() else 0; m = int(np.flatnonzero((dd[:-1] >= R) & (dd[1:] < R) & (np.abs(A[1:] + 130) > 7))[0]); C = c[m]; p1 = Z[z[np.argmin(np.linalg.norm(Z[z] - C, axis=1))]]; p0 = C - R * np.array([.178, 1.0]) * cs'''
new=new.replace("m = int(np.flatnonzero(dd > R)[-1]) if (dd > R).any() else 0; ","")
t=t[:i]+new+t[j:]; t=t.replace("; D = np.stack([-T[:, 1], T[:, 0]], 1); D *= np.sign(((Z.mean(0) - Z) * D).sum(1).mean())","").replace("; T = _u(np.roll(Z, -1, 0) - np.roll(Z, 1, 0))","").replace("; g = lambda p: (p[1] - pt(p[0])) * cs          # g : hauteur au-dessus de la droite","")
open(S,"w",encoding="utf-8",newline="").write(t)
