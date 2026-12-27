exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/essai.py").read())
c=PR.coupe(); rim=PR._pied(PR._stade(PR.R0,46)); print("L3 l fin g",c["p"],"v du bord du creux",rim[1].min(),rim[1].max(),"x",rim[0].min(),rim[0].max())
for a,b in PR.mesures().items(): print("  ",a,b)
