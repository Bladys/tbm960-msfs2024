import os, re
F="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/textes.py"; s=open(F,encoding="utf-8").read(); n=0
for mot in ("DISPLAY","BACKUP","BARO","SEATS HTRS","MASTER"):
    s,k=re.subn(r't\(C, (-?[\d.]+), ([\d.-]+), "%s", ([\d.]+)\)'%re.escape(mot), r'tc(C, \1, \2, "%s", \3)'%mot, s); n+=k
q='      # b : graisse des plaques DE ICE'; assert s.count(q)==1
s=s.replace(q,'; tc = lambda p, u, v, s, h: g.texte(p, u, v, s, h, "centre", "gras", etroit=.945)      # tc : titres des colonnes, 1,3 a 1,5 fois plus d\'encre que le maigre sur les photos E et V (travail/encre.py) ; CB LIGHT reste maigre (1,04). b : graisse des plaques DE ICE')
open(F+".neuf","w",encoding="utf-8").write(s); os.replace(F+".neuf",F); print(n)
