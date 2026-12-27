# refait la part « panneau superieur » de sortie/gravures.json sans Blender ; sans argument : verifie seulement ; « ecrit » : remplace
import sys,json,os; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path[:0]=[T+"cockpit_d/zones/planche_centre/src/faux",T+"cockpit_d/zones/plafond/src",T+"cockpit_d/socle"]
import superieur as S, gravures as G
g=G.Lot("plafond"); S.gravures(g); n=json.loads(json.dumps(g.L)); f=T+"cockpit_d/zones/plafond/sortie/gravures.json"; J=json.load(open(f,encoding="utf-8")); a=J["gravures"][:len(n)]; d=[i for i in range(len(n)) if n[i]!=a[i]]; print(len(n),"gravures du panneau, differentes de la livraison :",len(d)); [print(a[i],"\n ->",n[i]) for i in d[:2]]
if "ecrit" in sys.argv: J["gravures"][:len(n)]=n; open(f+".neuf","w",encoding="utf-8").write(json.dumps(J,ensure_ascii=False,indent=1)); os.replace(f+".neuf",f); print("ecrit")
