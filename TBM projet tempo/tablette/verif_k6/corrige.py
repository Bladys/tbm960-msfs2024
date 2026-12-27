import sys
t=open('../ecran_k6/TBM960_Tablette.js',encoding='ascii').read()
def r(a,b):
    global t
    assert t.count(a)==1,a
    t=t.replace(a,b)
r("function chargeBatterie(V) {","let chargeVue = false;\n\tfunction chargeBatterie(V) {\n\t\tif (V.batCharge > 0 || V.batNiveau > 0) { chargeVue = true; }")
r("return V.batVolts > 1 && (V.batCharge === 0 || V.batNiveau === 0) ? 0 : NaN;","return chargeVue && (V.batCharge === 0 || V.batNiveau === 0) ? 0 : NaN;")
r("const decharge = sens ? sens < 0 : courant && a > 0, chargeOui = sens ? sens > 0 : courant && a < 0,","const debite = courant && a > 0, chargeOui = !debite && (courant && a < 0 || sens > 0), decharge = debite || (!chargeOui && sens < 0),")
open('page_corrigee.js','w',encoding='ascii',newline='\n').write(t)
