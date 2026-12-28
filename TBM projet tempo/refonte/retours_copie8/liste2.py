import json,re
L=json.load(open("cockpit_d/comportements/commandes.json",encoding="utf-8"))["commandes"]
Q="ALLUMAGE FUEL_SEL LUM_DISJONCTEURS PHARE_GIVRE DEGIV_MODE SEPARATEUR BOUDINS HELICE_DEGIV PAREBRISE PITOTS DESEMBUAGE CABINE_CTRL DUMP HOMESAFE MICRO SIEGES_MASTER PLAFONNIER_G FREIN_PARC VOLETS BYPASS VERROU_AIR_SECOURS GND_FEATHER COMPENSATEUR_PROFONDEUR MASQUE_VOLANT_G HORAMETRE".split()
for c in L:
    if c["composant"] in Q: print(c["composant"],"|",(" ".join("%s: %s"%(k[:14],v) for k,v in c.get("codes",{}).items())).replace("L:1:TBM960_","~").replace(", number","")[:230],"|",str(c.get("parametres"))[:150].replace("L:1:TBM960_","~"))
