import json
CO=["CONDUIT","SORTIES","VOLETS","VERIN_SEP","PLENUM","TUYERE"]
V=[dict(nom="gauche", centre=(6,-13,-49), dir=(1,-.12,.10), large=48, ratio=.62, cache=["CAPOT"]),
   dict(nom="droite", centre=(-6,-13,-49), dir=(-1,-.12,.10), large=48, ratio=.62, cache=["CAPOT"]),
   dict(nom="dessous", centre=(0,-18,-49), dir=(0,-1,.02), large=50, ratio=.8, haut=(0,0,1), cache=["CAPOT"]),
   dict(nom="avg", centre=(0,-16,-46), dir=(.75,-.62,.62), large=46, ratio=.7, cache=["CAPOT"]),
   dict(nom="avd", centre=(0,-16,-46), dir=(-.75,-.62,.62), large=46, ratio=.7, cache=["CAPOT"]),
   dict(nom="arg", centre=(4,-16,-56), dir=(.62,-.62,-.62), large=40, ratio=.7, cache=["CAPOT","CLOISON","CALC","BOITIER_ALL"]),
   dict(nom="conduit", centre=(0,-15,-37), dir=(.9,-.35,.35), large=46, ratio=.62, seul=CO),
   dict(nom="conduit_ar", centre=(0,-17,-44), dir=(.55,-.35,-.8), large=30, ratio=.75, seul=CO),
   dict(nom="coupe", centre=(0,-15.5,-32), dir=(1,0,0), large=52, ratio=.42, seul=CO+["BATI","GAINES_ANTIF","CLOISON_MOTEUR","CARTER_GAZ","TUBES_DR"], coupe=[0,-1,0.0]),
   dict(nom="radiateur", centre=(15,-18,-58), dir=(-.55,-.55,.35), large=22, ratio=.75, cache=["CAPOT","CONDUIT","SORTIES","PLENUM"]),
   dict(nom="radiateur_ext", centre=(16,-18,-58), dir=(.9,-.3,.35), large=24, ratio=.75, cache=["CAPOT"]),
   dict(nom="cloison", centre=(0,-6,-75), dir=(.12,-.15,1), large=52, ratio=.8, seul=["CLOISON_PARE","FAISCEAUX","CALC","BOITIER_ALL","RADIATEUR","BATI","SILENT"]),
   dict(nom="cloison_ar", centre=(3,-6,-78), dir=(.35,.1,-1), large=44, ratio=.8, seul=["CLOISON_PARE","CALC","BOITIER_ALL"]),
   dict(nom="bouche", centre=(0,-15,-8), dir=(.02,-.02,1), large=24, ratio=.6)]
json.dump(V,open("vues_entour.json","w")); print(len(V))
