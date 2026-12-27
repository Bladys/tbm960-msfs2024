import os
F="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/construit.py"; s=open(F,encoding="utf-8").read()
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:80]); return t.replace(a,b)
s=une(s,"from atelier import *\nimport atelier as A,","import atelier as A\nHOR = \"TBM960_ECRAN_HOR\"                                # afficheur du compteur d'heures : page de g3000, 512 x 125 pixels\nif HOR not in A.ECRANS: A.ECRANS += (HOR,); A.COMMUNES += (HOR,)\nfrom atelier import *\nimport")
s=une(s,'lcd = F.quad(-21.3, 21.3, -5.2, 5.2, -.25, "CKP_VERRE", True)','lcd = F.quad(-21.3, 21.3, -5.2, 5.2, -.25, HOR, True)')
s=une(s,'            if "GRAV" in o.name: o.hide_render = False\n','            if "GRAV" in o.name: o.hide_render = False\n            if o.name == "GAU_015_VERRE": o.hide_render = o.name not in ALLUMES      # la page ne se montre que dix secondes apres le poussoir DISPLAY ; au repos on voit l\'afficheur gris violet derriere\n')
open(F+".neuf","w",encoding="utf-8").write(s); os.replace(F+".neuf",F); print("ok")
