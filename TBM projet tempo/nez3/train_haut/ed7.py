S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a); assert n == 1, (f, n, a[:100]); t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print(f, len(L))
rempl("pieces_train_soute.py", [
 ('P = souple([(6.93, -15.70, -75.12), (6.62, -16.10, a), (6.20, -16.66, a), (5.70, -17.04, a), (5.20, -17.30, a), (4.80, -17.38, a)], .8); p = balaye(P, .055, 6, "cable_blanc"); M = repere((4.77, -17.38, a), (-1, 0, 0))',
  'B = tra(5.55, -17.33, 0) @ rot("Z", 29); p = balaye(souple([(6.95, -15.55, -75.12), (6.92, -16.0, a), (6.70, -16.42, a), (6.42, -16.60, a), (6.12, -16.76, a)], .5), .055, 6, "cable_blanc"); M = B @ repere((.75, .22, a), (-1, 0, 0))          # B : couche contre l\'arrondi de la levre, hors du passage de la fourche rentree'),
 ("    q = [(4.02, -17.60, -74.12), (4.02, -17.585, -74.70), (4.02, -17.57, -75.02), (4.02, -17.50, -75.10), (4.02, -17.24, -75.11)]; return p + anneaux(", "    q = [(0, 0, -74.12), (0, .015, -74.70), (0, .03, -75.02), (0, .10, -75.10), (0, .36, -75.11)]; return p + (anneaux("),
 ('"alu_brut") + rivet(.09, .05, VISS).T(repere((4.02, -17.575, -74.40), (0, 1, 0)))', '"alu_brut") + rivet(.09, .05, VISS).T(repere((0, .025, -74.40), (0, 1, 0)))).T(B)')])
rempl("pieces_train_trappes.py", [
 ("VAGUE, MARGE_G = .028, .19 ", "VAGUE, MARGE_G = .046, .19 "),
 ("quatre files par vague : crete, flanc, creux, flanc", "six files par vague"),
 ("for n, q in enumerate((-1.0, 0.0, .85, 0.0)): point(x, y + n * pas / 4, VAGUE * w * q)", "for n, q in enumerate((-1.0, -.55, .45, .90, .45, -.55)): point(x, y + n * pas / 6, VAGUE * w * q)")])
