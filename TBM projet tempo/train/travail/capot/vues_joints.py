import json
TR=["TRAPPE_","PUITS_","CAPOT_INF","VIROLE","VIS_CAPOT","ATTACHE","VENTRE","OUIES","DRAINS","GOULOTTE_V"]
V=[dict(nom="cl_av", centre=(0,-15,-75), dir=(0,-.10,1), large=22, ratio=.95, seul=["CLOISON_PARE","FAISCEAUX","PUITS_","VERIN_","TRAPPE_POU","DIR_","ATTACHE_FERR"]),
   dict(nom="cl_avg", centre=(7,-13,-74), dir=(.35,-.1,1), large=12, ratio=.95, cache=["CAPOT","CONDUIT","SORTIES","PLENUM","CAISSON","RADIATEUR"]),
   dict(nom="cl_avd", centre=(-7,-13,-74), dir=(-.35,-.1,1), large=12, ratio=.95, cache=["CAPOT","CONDUIT","SORTIES","PLENUM","CONDENSEUR"]),
   dict(nom="caisson_b", centre=(14.5,-13,-67), dir=(-.75,-.55,.45), large=14, ratio=.8, seul=["CAISSON","ATTACHE","CLOISON_PARE","RADIATEUR"]),
   dict(nom="caisson_c", centre=(14.5,-13,-67), dir=(-.5,-.9,-.2), large=14, ratio=.8, seul=["CAISSON","ATTACHE","CLOISON_PARE"]),
   dict(nom="seuil", centre=(4.8,-24.3,-45.5), dir=(-.35,-.8,-.55), large=5.0, ratio=.8, seul=TR),
   dict(nom="seuil_d", centre=(-4.8,-24.3,-45.5), dir=(.35,-.8,-.55), large=5.0, ratio=.8, seul=TR),
   dict(nom="charn", centre=(6.2,-24.5,-49), dir=(-.75,-.65,-.05), large=7.0, ratio=.7, seul=TR),
   dict(nom="charn_ext", centre=(6.4,-24.5,-48), dir=(.35,-.95,.25), large=6.0, ratio=.7, seul=TR),
   dict(nom="cp49", centre=(6.2,-24.2,-47.0), dir=(0,0,1), large=3.4, ratio=.8, seul=TR, coupe=[2,-1,-47.0]),
   dict(nom="cp52", centre=(6.2,-24.2,-52.0), dir=(0,0,1), large=3.4, ratio=.8, seul=TR, coupe=[2,-1,-52.0]),
   dict(nom="cpx", centre=(3.0,-24.0,-45.2), dir=(1,0,0), large=3.4, ratio=.8, seul=TR, coupe=[0,-1,3.0]),
   dict(nom="arriere", centre=(6.4,-24.6,-76.6), dir=(-.7,-.7,.15), large=7.0, ratio=.7, seul=TR),
   dict(nom="arriere_ext", centre=(8,-24.8,-77), dir=(.5,-.85,.2), large=12.0, ratio=.7, seul=TR)]
json.dump(V,open("vues_joints.json","w")); print(len(V))
