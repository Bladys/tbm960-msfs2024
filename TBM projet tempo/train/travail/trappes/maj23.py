F="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_trappes.py"; s=open(F,encoding="utf-8").read()
def ech(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
ech('"""Cordon de mastic creme etale a la main au pied de la rampe basse : large et irregulier a l\'avant de la porte gauche, simple filet a droite [P]."""','"""Cordon de mastic creme etale a la main au pied de la rampe basse de la porte gauche, large et irregulier a l\'avant [P]. A droite la photo ne montre aucune teinte de mastic : pas de cordon."""')
i=s.index("l = [.05, .17, .22"); j=s.index("; P = []",i); s=s[:i]+"l = [.05, .17, .22, .24, .17, .21, .16, .19, .13, .15, .11, .12, .09, .03]"+s[j:]
ech("R = [46.25, 46.92] + ([52.4, 56.5, 60.2, 62.6] if c > 0 else [51.0, 57.0]) + [66.44, 71.8, 78.4, 80.7];","R = [46.25, 46.92, 52.4, 56.5, 60.2, 62.6, 66.44, 71.8, 78.4, 80.7];")
ech('''        met(cordon(c), "MASTIC_" + n, "PORTE_" + n, "Cordon de mastic crème au pied de la rampe de la trappe %s" % cote, "[P]", (6 * c, -4, 0), 5)
''','''        if c > 0: met(cordon(c), "MASTIC_" + n, "PORTE_" + n, "Cordon de mastic crème au pied de la rampe de la trappe %s" % cote, "[P]", (6 * c, -4, 0), 5)
''')
open(F,"w",encoding="utf-8").write(s); print("ecrit",len(s))
