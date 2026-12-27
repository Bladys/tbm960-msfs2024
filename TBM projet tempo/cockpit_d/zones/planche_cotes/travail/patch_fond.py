import os
F="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/structure.py"; s=open(F,encoding="utf-8").read(); assert s.count("+ 4.0, 62.4)")==1 and s.count("- 4.0, 62.4)")==1
s=s.replace("+ 4.0, 62.4)","+ 4.0, 64.4)").replace("- 4.0, 62.4)","- 4.0, 64.4)"); open(F+".neuf","w",encoding="utf-8").write(s); os.replace(F+".neuf",F)
G="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/construit.py"; t=open(G,encoding="utf-8").read()
a='MA.ajoute("face_grise", (84, 85, 88), .32, libelle="face grise de DUMP"); MA.ajoute("face_claire", (120, 123, 129), .26, libelle="face claire d\'ANCILL")'; assert t.count(a)==1
t=t.replace(a,'MA.ajoute("face_grise", (150, 153, 155), .32, libelle="face grise de DUMP"); MA.ajoute("face_claire", (206, 209, 213), .26, libelle="face claire d\'ANCILL"); MA.ajoute("face_micro", (92, 93, 96), .32, libelle="face de MICRO")      # plus claires que lues sur les photos : au fond d\'un puits, l\'ombre cuite en retire plus de la moitie')
open(G+".neuf","w",encoding="utf-8").write(t); os.replace(G+".neuf",G)
H="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/places.py"; u=open(H,encoding="utf-8").read(); b='"face_legende", nom="MICRO"'; assert u.count(b)==1
u=u.replace(b,'"face_micro", nom="MICRO"'); open(H+".neuf","w",encoding="utf-8").write(u); os.replace(H+".neuf",H); print("ok")
