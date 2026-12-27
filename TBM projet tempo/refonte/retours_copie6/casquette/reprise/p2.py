p="reprise/forme_corps.py"; s=open(p,encoding="utf-8").read()
def ch(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:70]); s=s.replace(a,b)
i=s.index("    larg = np.linalg.norm(P1 - P0"); j=s.index("    en, lig = [], []")
s=s[:i]+'''    larg = np.linalg.norm(P1 - P0, axis=1); w0 = X0[2]; iN = int(round(UN * NU))
    t0 = unit(w0[1] - w0[0]); t1 = unit(w0[-1] - w0[-2]); k0 = s_(u, 0, .45)[:, None]; D0 = unit(t0 * (1 - k0) + unit(np.array([.10, .05, -1.0])) * k0); kg = s_(u, 0, .28)[:, None]; kw = s_(u, .36, .48)[:, None]; dg = unit(np.array([.80, -.42, .42])); D1 = unit((t1 * (1 - kg) + dg * kg) * (1 - kw) + np.where(ici[:, None], -nw, np.array([1.0, 0, 0])) * kw)
    m0 = np.linalg.norm(w0[1] - w0[0]) * NV; m1 = np.linalg.norm(w0[-1] - w0[-2]) * NV; ku = s_(u, .20, .50); M0 = (m0 * (1 - ku) + 1.15 * larg * ku) / NV; M1 = (m1 * (1 - ku) + np.interp(u, [UN, .62, .75, .9, 1], [1.7, 1.5, 1.05, .75, .5]) * ku) / NV
'''+s[j:]
i=s.index("    # l'arete, de la levre"); j=s.index("    nd = 22;")
s=s[:i]+'''    # l'arete : de la levre d'origine au nez, ou elle touche la paroi d'equerre ; dans la grille elle glisse vers la rive de la paroi
    LE = lisse_([C.LEV[7], C.LEV[8], C.LEV[9], *LEVRE, P1[iN]]); s9 = f_de(LE[2], w0[jl]); iu = np.arange(1, iN); x = iu / iN; jj = jl + (NV - jl) * GLISSE(x); j0 = np.minimum(np.floor(jj).astype(int), NV - 1); fr = jj - j0; g_ = jj < NV - 1.5; eq([J[iu + 2, j0][g_], J[iu + 2, j0 + 1][g_]], [(1 - fr)[g_], fr[g_]], np.full(int(g_.sum()), guide), LE[0](s9 + (1 - s9) * x)[g_])
    th = np.linspace(0, np.pi / 2, NV + 1); ib = np.flatnonzero((u > .62) & (u < .999)); wb = .02 * s_(u[ib], .62, .76) + .10 * s_(u[ib], .80, .92) + .5 * s_(u[ib], .93, .975)      # bourrelet de la descente : quart d'ellipse
    B_ = np.stack([P0[ib, None, 0] + (P1 - P0)[ib, None, 0] * (1 - np.cos(th)), P0[ib, None, 1] + (P1 - P0)[ib, None, 1] * (1 - np.cos(th)), P0[ib, None, 2] + (P1 - P0)[ib, None, 2] * np.sin(th) ** .9], -1); eq([f_(J[ib + 2][:, 1:-1])], [1], np.repeat(wb, NV - 1), B_[:, 1:-1].reshape(-1, 3))
'''+s[j:]
ch("RB = .46      # epaisseur du bourrelet devant la paroi (pouces)\n","LEVRE = [(18.7, 19.39, -119.52), (19.45, 19.19, -119.45), (20.1, 18.98, -119.22), (20.55, 18.80, -118.92)]\nGLISSE = lambda x: np.asarray(x) ** 1.7\n")
open(p,"w",encoding="utf-8").write(s)
