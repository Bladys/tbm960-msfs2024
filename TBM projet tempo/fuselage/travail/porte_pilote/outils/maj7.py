from rempl import rempl
rempl("60_champs.py", [
 ("FENTE_AIR = np.array([(23.72, 13.11, -118.03), (23.82, 12.82, -117.96), (23.94, 12.37, -118.00), (24.0, 11.92, -118.23), (24.04, 11.52, -118.59), (24.11, 11.09, -118.94), (24.2, 10.74, -119.23), (24.2, 10.47, -119.57)])",
  "FENTE_AIR = np.array([(23.62, 13.13, -118.22), (23.72, 12.82, -118.19), (23.84, 12.37, -118.25), (23.92, 11.93, -118.42), (24.0, 11.52, -118.69), (24.08, 11.10, -119.01), (24.145, 10.76, -119.32), (24.17, 10.50, -119.62)])"),
 ("def fente_air(P, q, l=.095, prof=.17):", "def fente_air(P, q, l=.13, prof=.18):"),
 ("np.abs(P[k] - ", "np.abs(P[k] - ") if False else ("evidement de la fente courbe : largeur 2 l autour de sa ligne, prof sous la paroi", "logement de la fente courbe et de sa bague : largeur 2 l autour de sa ligne, prof sous la paroi")])
t = open("blocs/70_details.py", encoding="utf8").read(); i = t.index("    A, B_ = [], []                                                                   # fond noir de la fente"); j = t.index("def placard_limites():")
t = t[:i] + '''    return dict(p=m, nom="PP_COUTURES", os_=PP, atlas="C", densite=1.6, niv=1, ouvert=1, eclate=(-15, 0, 0), ref="[M] t980_pilote_z, hls_vyb", libelle="Couture contrastée de l'accoudoir et rainure du panneau avant")


def pt_qvd(q, v, d):
    """point du montant oblique : q le long du montant, v en travers (repere de la poignee de maintien), d sous la peau"""
    a, y = -129.2 + .809 * q + .588 * v, 22.2 - .588 * q + .809 * v; x = np.linspace(17.0, 26.0, 451); r = REL(np.stack([x, np.full(451, y), np.full(451, a)], 1))[2] - d; i = max(int((r > 0).argmax()), 1); return np.array([x[i - 1] + (x[i] - x[i - 1]) * r[i - 1] / (r[i - 1] - r[i]), y, a])


def bords_embrasure():
    """bord net de l'embrasure tout autour de la glace, bague et fond noir de la fente d'air courbe, doublure noire de la fente de la poignee de maintien"""
    s = np.unique(np.round(np.r_[np.arange(0, 3.1, .5), np.linspace(3.1, 21.5, 8), np.arange(21.5, 26.2, .55), np.linspace(26.2, 34.0, 4), np.arange(34.0, 38.6, .65), np.arange(38.6, 46.0, .9), np.linspace(46.4, 62.5, 7), np.arange(62.5, TV0 - .2, .5)], 3)); s = s[np.r_[True, np.diff(s) > .2]]; W0 = T._dehors(CV0); C_, W_ = (np.stack([np.interp(s, LV0, np.r_[A[:, k], A[:1, k]]) for k in (0, 1)], 1) for A in (CV0, W0)); W_ /= np.linalg.norm(W_, axis=1, keepdims=True); wi, pw = paroi_v(s); n = len(s); PR = np.zeros((n, 7, 2))
    for k, (d, c) in enumerate(((-1.70, -.03), (-1.64, .009), (-1.47, .011), (-1.395, .0), (-1.36, -.05), (-1.36, -.14), (-1.62, -.14))): PR[:, k, 0] = wi + pw * (-2.6 - d) - c * np.sqrt(1 + pw * pw); PR[:, k, 1] = d
    p = moulure_v(C_, PR, "garniture_claire", True, W=W_); A = FENTE_AIR; h = np.eye(3) * .05; N = np.stack([paroi(REL(A + v)) - paroi(REL(A - v)) for v in h], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); t = np.gradient(A, axis=0); t -= (t * N).sum(1, keepdims=True) * N; t /= np.linalg.norm(t, axis=1, keepdims=True); b = np.cross(N, t); f = np.arange(30, 151, 30) * RAD
    P, U_, Z_ = [list(x) for x in (A, b, N)]; e = lambda i, sg: [(A[i], sg * (math.cos(v) * b[i] + math.sin(v) * t[i]), N[i]) for v in f]; R = list(zip(A, b, N)) + e(-1, 1) + list(zip(A[::-1], -b[::-1], N[::-1])) + e(0, -1)          # tour de la fente : (ligne, direction, normale)
    p = p + coque(np.array([[c + x * u + z * v for x, z in ((.092, -.150), (.092, .0), (.100, .012), (.116, .016), (.150, .010), (.168, -.014), (.125, -.150))] for c, u, v in R]), "garniture_claire", ferme=True)
    B_ = A.copy(); B_[0] -= .07 * t[0]; B_[-1] += .07 * t[-1]; p = p + coque(np.stack([B_ + x * b + z * N for x, z in ((-.105, -.148), (.105, -.148), (.105, -.132), (-.105, -.132))], 1), "noir_mat")
    p = p + coque(np.array([[pt_qvd(q, v, d) for v, d in ((-.775, -1.670), (-.06, -1.670), (-.06, -1.818), (-.078, -1.818), (-.078, -1.686), (-.775, -1.686))] for q in np.linspace(-.185, 3.235, 5)]), "noir_mat")
    return dict(p=X.lisse(p, 55), nom="PP_BORDS_EMBRASURE", os_=PP, atlas="C", densite=1.2, eclate=(-9, 1, 0), ref="[M] t980_pilote_z [P] poignee_porte_pilote, n964bl_46_pilote", libelle="Bord de l'embrasure de la glace, fente d'air courbe du montant avant et fente de la poignée de maintien")


''' + t[j:]
t = t.replace("L.append(coutures()); L.append(placard_limites()); return L", "L += [coutures(), bords_embrasure(), placard_limites()]; return L")
compile(t, "70", "exec"); open("blocs/70_details.py", "w", encoding="utf8", newline="\n").write(t); print("ok")
