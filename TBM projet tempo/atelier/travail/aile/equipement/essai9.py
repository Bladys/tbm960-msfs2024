from bord import *
pr = lambda t, P: print(t, " ".join("(%.2f %.2f %.2f h%.2f)" % (p[0]-178, p[1], p[2], haut(p)[1]) if np.isfinite(p).all() else "(nan)" for p in P))
pr("langue, bord exterieur sur n694 (peau) s,y,a :", coupe(CA["n694"], N_([(1440,365),(1455,335),(1470,310),(1500,262),(1530,228),(1565,200),(1600,180)]), dans_aile, 900, 1700, 30000))
pr("langue, bord lointain sur a980 (peau, miroir) :", coupe(CA["a980"], A_([(290,250),(400,247),(520,250),(640,248),(735,240)]), dans_aile, 300, 1400, 30000))
pr("langue, bord interieur a980 :", coupe(CA["a980"], A_([(455,409),(430,383),(400,352),(370,330),(340,315),(300,303),(260,298),(225,295)]), dans_aile, 300, 1400, 30000))
# les memes sur le cylindre R 5.95 (silhouette/bord qui n'est pas sur la peau)
print("sur le cylindre 5.95 : n694", [cyl("n694", p, 5.95).round(2).tolist() for p in N_([(1440,365),(1470,310),(1500,262),(1530,228),(1565,200)])])
print("sur le cylindre 5.95 : a980", [cyl("a980", p, 5.95).round(2).tolist() for p in A_([(450,408),(420,372),(380,335),(340,315),(300,303)])])
