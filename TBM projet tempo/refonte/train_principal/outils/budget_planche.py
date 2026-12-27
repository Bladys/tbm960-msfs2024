# surface ponderee de la planche J (pouces carres de la table avant x densite^2) et pixels par mm attendus
import re, sys
L = [l.split() for l in open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/train_principal/travail/cachees_avant.txt", encoding="utf-8")]; A = {re.sub("_G$", "", q[0]): (float(q[5]), float(q[6]), float(q[7]), q[2], int(q[3])) for q in L if len(q) >= 8 and q[3].isdigit()}
D = eval(sys.argv[1]) if len(sys.argv) > 1 else {}; tot = 0; T = []
for n, (a, c, d, pl, t) in A.items():
    if pl != "J" or n.startswith("PUITS_") or n in ("PORTE_SUPPORT_AR", "PORTE_SUPPORT_AV"): continue
    d = D.get(n, d); w = a * d * d; tot += w; T.append((w, n, a, c, d))
T.sort(reverse=True)
for w, n, a, c, d in T[:int(sys.argv[2]) if len(sys.argv) > 2 else 30]: print("%-26s %7.1f in2 (cache %6.1f) d %.2f -> %7.1f" % (n, a, c, d, w))
for f in (.72, .76, .80): print("rempli %.2f : %.2f px/mm" % (f, (f * 4096 ** 2 / tot) ** .5 / 25.4))
print("total pondere", round(tot))
