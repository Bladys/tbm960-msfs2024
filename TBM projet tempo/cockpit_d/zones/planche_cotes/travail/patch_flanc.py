import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/structure.py"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
t=open(S,encoding="utf-8").read()
i=t.index("FLANC_HAUT = lambda haut:"); j=t.index("\n",i)
t=t[:i]+"FLANC_HAUT = [(571.5, 13.85), (581.0, 13.0), (589.0, 12.0), (593.0, 10.9), (FLANC, 9.8)]      # du bord de la casquette au flanc, en une seule courbe : le fond noir reste derriere le bout de la casquette et la garniture de paroi"+t[j:]
t=une(t,"casq = lisse([(x + 4.0, vc(y) + 2.5) for x, y in CASQ[:-1]], pas) + FLANC_HAUT(haut)","casq = lisse([(x + 4.0, vc(y) + 2.5) for x, y in CASQ[:6]] + [(x, vc(y)) for x, y in FLANC_HAUT], pas)")
open(S+".neuf","w",encoding="utf-8").write(t); os.replace(S+".neuf",S); print("ok")
