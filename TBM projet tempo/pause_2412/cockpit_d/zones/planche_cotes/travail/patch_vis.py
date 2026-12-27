import os
F="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/construit.py"; s=open(F,encoding="utf-8").read()
a='P.vis_bombee(6.2).pose("PLC_VIS_%02d" % (i + 1)'; assert s.count(a)==1
s=s.replace(a,'P.vis_bombee(6.2, cle=2.3, fin="vis_cuivree" if i in CUIVREES else "vis_brunie").pose("PLC_VIS_%02d" % (i + 1)')
b='\n\ndef platine_haute('; assert s.count(b)==1
s=s.replace(b,'''
# vis bombees : gris brun presque neutre sur la photo 03b (109, 108, 102 a cote d'une tole claire) ; une seule a la tete cuivree, en bas a droite de la colonne gauche
MA.ajoute("vis_brunie", (74, 70, 64), .42, .85, usure=((170, 156, 138), .45), libelle="visserie brunie"); MA.ajoute("vis_cuivree", (112, 86, 68), .40, .85, usure=((186, 144, 110), .50), libelle="visserie brunie, tete usee cuivree"); CUIVREES = {21}
'''+b,1)
open(F+".neuf","w",encoding="utf-8").write(s); os.replace(F+".neuf",F); print("ok")
