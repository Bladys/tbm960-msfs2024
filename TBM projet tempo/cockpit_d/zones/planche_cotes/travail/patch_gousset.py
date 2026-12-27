import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/structure.py"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
t=open(S,encoding="utf-8").read()
t=une(t,"(9.0, 3.07), (7.0, 3.07), (6.2, 2.98), (5.5, 2.74), (4.9, 2.40), (4.45, 2.05), (CONSOLE / 25.4, 1.88)]","(8.2, 3.07), (7.0, 3.05), (6.4, 3.01), (5.9, 2.92), (5.4, 2.77), (4.9, 2.55), (4.5, 2.32), (CONSOLE / 25.4, 2.18)]")
open(S+".neuf","w",encoding="utf-8").write(t); os.replace(S+".neuf",S); print("ok")
