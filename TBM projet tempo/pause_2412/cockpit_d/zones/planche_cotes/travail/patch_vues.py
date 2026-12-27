import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/apercu.py"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
c=open(S,encoding="utf-8").read()
c=une(c,"    for v in a[1:]: t = time.time(); print(dessine(","    V.update(ph_E=dict(oeil=(32.3, 8.1, -136.7), vise=(12.4, 2.75, -114.3), champ=9.5), ph_D=dict(oeil=(-.4, 20.7, -151.9), vise=(12.4, 2.9, -114.3), champ=8.5), ph_5d=dict(oeil=(-8.5, 14.6, -135.5), vise=(-13.2, 3.6, -114.6), champ=14), ph_A=dict(oeil=(-.9, 25.6, -153.0), vise=(-12.8, 2.7, -114.4), champ=5), ph_B=dict(oeil=(-3.3, 25.2, -153.2), vise=(5.6, 2.9, -114.3), champ=7), ph_Eg=dict(oeil=(32.3, 8.1, -136.7), vise=(5.6, 2.9, -114.3), champ=8), sous=dict(oeil=(20.0, -6.0, -132.0), vise=(9.5, 3.0, -114.4), champ=34), sous_d=dict(oeil=(-4.0, -4.0, -130.0), vise=(-11.5, 3.0, -114.4), champ=30))\n    for v in a[1:]: t = time.time(); print(dessine(")
open(S+".neuf","w",encoding="utf-8").write(c); os.replace(S+".neuf",S); print("ok")
