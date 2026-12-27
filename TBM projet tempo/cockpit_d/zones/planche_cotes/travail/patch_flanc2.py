import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/structure.py"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
t=open(S,encoding="utf-8").read()
t=une(t,"FLANC = 594.0                                            # bord exterieur sous la casquette (mm)","FLANC = 606.0                                            # bord exterieur sous la casquette (mm) : 23,86 po, derriere la vraie garniture (22,9 a 23,3) [M : photos A, D, E, 03a]")
i=t.index("FLANC_HAUT = ["); j=t.index("]",i)+1; t=t[:i]+"FLANC_HAUT = [(572.5, 13.95), (585.0, 13.2), (596.0, 12.2), (603.5, 11.0), (FLANC, 9.6)]"+t[j:]
t=une(t,"BORD_FLANC = [(23.0, 2.62), (22.1, 2.80)","BORD_FLANC = [(23.86, 2.42), (23.0, 2.62), (22.1, 2.80)")
open(S+".neuf","w",encoding="utf-8").write(t); os.replace(S+".neuf",S); print("ok")
