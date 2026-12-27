import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(A + "pieces_aile_saumon.py", [
 ("- .02 for k in q]), -.095); C = B - .22 * M_PHARE[:3, 1]; p = p + nappe(np.stack([A, B, C]), NOIR, (0, 1, 1))",
  """- .02 for k in q]), -.095)
    def sous(P): v = lin(-5, 6, 1101); S_ = pt(np.full(len(v), P[0]), v); i = int(np.argmin(((S_ - P) ** 2).sum(1))); return float((S_[i] - P) @ BOUT.normale(uvq([(P[0], v[i])]))[0])      # profondeur sous la peau
    C = np.array([b - max([.02] + [h for h in lin(.02, .22, 21) if sous(b - h * M_PHARE[:3, 1]) > .09]) * M_PHARE[:3, 1] for b in B]); p = p + nappe(np.stack([A, B, C]), NOIR, (0, 1, 1))      # le retour raccourcit au bout exterieur, ou la glace se releve : de .22 in partout, son coin la percait"""),
 ("def coupelle(n=12, k=1.0, m=9):", "def coupelle(n=16, k=1.0, m=12):"),
])
applique(A + "pieces_aile_peau.py", [
 ("p.normal[1] > .8 and p.center[0] > 199 * .0254 and max(abs(-c.y - float(f(c.x))) for c in q) < .02", "p.normal[1] > .9 and p.center[0] > 199 * .0254 and max(abs(-c.y - float(f(c.x))) for c in q) < .05"),
])
applique(A + "pieces_aile_gauchissement.py", [
 ('p = p + tige(-.04, .10, .018, 6, "acier_usine", ch=.008).T(repere(o, uni(o - S[j].mean(0))))', 'p = p + tige(-.04, .05, .018, 8, "acier_sombre", ch=.008).T(repere(o, uni(o - S[j].mean(0))))'),
])
