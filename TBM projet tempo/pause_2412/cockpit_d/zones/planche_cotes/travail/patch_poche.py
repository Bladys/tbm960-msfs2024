import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/construit.py"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
c=open(S,encoding="utf-8").read()
c=une(c,'PLAN = dict(bas=BAS, colonne=COL, fond=FOND)','CASQUE = (-319.6, -280.6); _a, _b = float(COL.v[1]), float(COL.v[2]); POCHE = R.Plan("poche", o=COL.p(*CASQUE, S.N_COL - S.POCHE_F - float(S.recul(CASQUE[1]))), v=(0, _a + S.PLI_T * _b, _b - S.PLI_T * _a), n=(0, _b - S.PLI_T * _a, -(_a + S.PLI_T * _b))); PLAN = dict(bas=BAS, colonne=COL, fond=FOND, poche=POCHE)')
open(S+".neuf","w",encoding="utf-8").write(c); os.replace(S+".neuf",S); print("ok")
