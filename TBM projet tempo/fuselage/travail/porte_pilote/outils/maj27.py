def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("30_cadre.py")
t = rem(t, "HT = [(-.02, -.88), (-.05, -1.02), (-.06, -1.24), (0.0, -1.50), (.29, -1.82), (.57, -2.12), (.81, -2.38), (1.0, -2.58), (1.11, -2.715), (1.15, -2.75)]  ", "HT = [(-.02, -.88), (-.05, -1.02), (-.05, -1.24), (.04, -1.50), (.33, -1.82), (.61, -2.12), (.85, -2.38), (1.03, -2.58), (1.12, -2.715), (1.15, -2.75)]  ")
t = rem(t, "HB = [(-.02, -.88)", "HV = [(.09, -.88), (.15, -1.02), (.235, -1.24), (.35, -1.50), (.51, -1.82), (.66, -2.12), (.85, -2.38), (1.03, -2.58), (1.12, -2.715), (1.15, -2.75)]                  # coin haut arriere : degage du coin de la garniture, qui sort en montant [M] bande claire plus large sur hahf_pilote et n960dh_pilote\nHB = [(-.02, -.88)")
t = rem(t, "(59.6, HA), (60.6, HA), (62.4, HT), (71.0, HT)", "(59.6, HA), (59.81, HA), (60.42, HV), (62.1, HV), (63.6, HT), (71.0, HT)")
ferme("30_cadre.py", t); print("ok")
