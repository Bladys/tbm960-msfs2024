import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
def ecrit(n,t): open(S+n+".neuf","w",encoding="utf-8").write(t); os.replace(S+n+".neuf",S+n)
t=open(S+"structure.py",encoding="utf-8").read()
t=une(t,"PLI, PLI_D, PLI_T = -266.5, 1.5, .26                    # au-dessous de son bord droit, la tole de fond s'incline vers le nez : 0,26 mm par mm (14,6 degres)","PLI, PLI_D, PLI_T = -268.8, 1.5, .28                    # au-dessous de son bord droit, la tole de fond s'incline vers le nez : 0,28 mm par mm (15,6 degres)")
t=une(t,"bas = [x[1] < PLI - PLI_D - .2 and abs(x[0]) < 400 for x in V]","bas = [x[1] < PLI + PLI_D - .01 and abs(x[0]) < 400 for x in V]"); ecrit("structure.py",t)
f=open(S+"familles.py",encoding="utf-8").read()
f=une(f,'e, 1.1 if not haut else 1.3, "plastique_gris", h, haut)','e, .8, "plastique_gris", h, haut)'); ecrit("familles.py",f); print("ok")
