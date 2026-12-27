import re
Z="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src/"
f=Z+"bandeau.py"; s=open(f,encoding="utf-8",newline="").read(); a=s.index("    if H:                                              # tapis nervure du plancher"); b=s.index("range(28): x = 179"); b=s.index("\n",b)+1
s=s[:a]+s[b:]
v="plancher a tapis nervure, deux joues, plafond et fond ferme a 25 cm, tout en noir satine ; raccords arrondis. La tablette y glisse a plat, 5 mm au-dessus du tapis."; assert s.count(v)==1
s=s.replace(v,"plancher, deux joues, plafond et fond ferme a 25 cm, tout en noir satine ; raccords arrondis. Plancher lisse : le tapis nervure lu sur 01c (pas de 6,2 mm), peint dans la carte de relief, faisait un moire vu en rasant depuis le siege. La tablette y glisse a plat, 5 mm au-dessus.")
open(f,"w",encoding="utf-8",newline="").write(s)
f=Z+"construit.py"; s=open(f,encoding="utf-8",newline="").read()
v='MA.ajoute("casier", (50, 51, 54), .45, 0, .06, .05, ((84, 85, 87), .12), .18, ("grain", .28, .006), "interieur du casier, plastique noir satine")'; assert s.count(v)==1
s=s.replace(v,'MA.ajoute("casier", (40, 41, 43), .50, 0, .04, .04, ((66, 67, 69), .08), .12, ("grain", .75, .008), "interieur du casier, plastique noir satine ; grain a l\'echelle de sa densite de texture (.40)")')
v='fixe("DRO_012_FIXE", BA.logement, B.M(), .55, joints=.18)'; assert s.count(v)==1; s=s.replace(v,'fixe("DRO_012_FIXE", BA.logement, B.M(), .40, joints=.18)'); open(f,"w",encoding="utf-8",newline="").write(s)
f="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils/construit.py"; s=open(f,encoding="utf-8",newline="").read(); v='{"SOL_001"}, {"CON_006"}]'; assert s.count(v)==1; s=s.replace(v,'{"SOL_001"}, {"CON_006"}, {"CON_010"}]'); open(f,"w",encoding="utf-8",newline="").write(s)
