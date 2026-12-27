import os
F="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/construit.py"; s=open(F,encoding="utf-8").read()
q='ALLUMES = set()                                          # voyants montres allumes dans les images\n'; assert s.count(q)==1
s=s.replace(q,q+'''# au sol, reseau de bord alimente, train verrouille bas, tout le degivrage sur OFF (couleurs de voyants.json)
SCENES = {"sol": {"GAU_001_LUM", "DRO_004_LUM", "GAU_012_LUM_BLANC", "GAU_003_LUM_BLANC", "GAU_038_LUM_OFF", "GAU_016_LUM_MICRO", "GAU_018_LUM_BLANC", "GAU_019_LUM_MAN", "GAU_020_LUM_OFF", "GAU_021_LUM_BLANC", "GAU_022_LUM_BLANC", "GAU_023_LUM_BLANC", "GAU_024_LUM_OFF", "GAU_025_LUM", "GAU_026_LUM", "GAU_027_LUM", "CEN_040_LUM_NORM", "CEN_045_LUM_VERT", "CEN_046_LUM_BLANC"}}
''')
q2='vide(); monte(); B = '; assert s.count(q2)==1
s=s.replace(q2,'ALLUMES |= SCENES.get(opt.get("allume", ""), set()); vide(); monte(); B = ')
open(F+".neuf","w",encoding="utf-8").write(s); os.replace(F+".neuf",F)
G="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/cuit.py"; t=open(G,encoding="utf-8").read(); q3='if "images" in opt: RE.prepare('; assert t.count(q3)==1
t=t.replace(q3,'K.ALLUMES |= K.SCENES.get(opt.get("allume", ""), set())\n'+q3); open(G+".neuf","w",encoding="utf-8").write(t); os.replace(G+".neuf",G); print("ok")
