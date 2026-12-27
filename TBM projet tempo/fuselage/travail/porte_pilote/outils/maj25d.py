def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("60_champs.py")
# la poignee de maintien n'existe que sur le montant oblique : ni ouverture ni relief de l'autre cote de la glace
t = rem(t, '''    return np.minimum(Q_HP[2] * np.clip((d + 3.30) / 1.05, 0, 1), np.maximum(Q_HP[1] * (q - Q_HP[0] - np.clip(v + 1.1, 0, 1.2)), 0))''', '''    return np.where(v > V_HP, np.minimum(Q_HP[2] * np.clip((d + 3.30) / 1.05, 0, 1), np.maximum(Q_HP[1] * (q - Q_HP[0] - np.clip(v + 1.1, 0, 1.2)), 0)), 0.0)''')
t = rem(t, '''D_HP = 1.86 ''', '''V_HP = -3.5                                                                          # et rien au-dela, en travers du montant : l'autre cote de la glace
D_HP = 1.86 ''')
t = rem(t, "np.maximum(np.maximum(Q_FP[0] - q, q - Q_FP[1]), -p - .30)); return g, o", "np.maximum(np.maximum(np.maximum(Q_FP[0] - q, q - Q_FP[1]), V_HP - v), -p - .30)); return g, o")
# normales de la poignee : seulement sur elle, pas sur la paroi entre son bord et la glace
t = rem(t, "((np.abs(pv - kv) < .02) & (kv > .0), True)", "((np.abs(pv - kv) < .02) & (kv > .0) & (REL(V)[2] < .03 - D_HP), True)")
t = rem(t, "f &= (kg > .01) == po", "f &= ((kg > .01) & (REL(G)[2] < .03 - D_HP)) == po")
# l'arete entre les deux pans de la paroi, en haut et le long du pan oblique, est suivie par le maillage
t = rem(t, "(nu, lambda P: fente_air(P, paroi(REL(P))), 0)]", "(nu, lambda P: fente_air(P, paroi(REL(P))), 0), (lambda P: paroi(REL(P)), lambda P: np.where((P[:, 1] > 17.0) & (P[:, 2] > -141.5), REL(P)[2] + 2.6, 9.0), 0)]")
ferme("60_champs.py", t)
t = ouvre("70_details.py")
t = rem(t, "    for u, c in ((-.17, -.03), (-.13, .012), (-.03, .016), (.025, .010), (.045, -.02), (.045, -.12), (-.10, -.12)): ", "    for u, c in ((-.21, -.09), (-.13, .015), (-.03, .019), (.025, .012), (.045, -.02), (.045, -.12), (-.10, -.14)): ")
ferme("70_details.py", t); print("ok")
