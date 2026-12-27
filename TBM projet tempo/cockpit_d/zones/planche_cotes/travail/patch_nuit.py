import os
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/cuit.py"; q=open(S,encoding="utf-8").read()
a='if "images" in opt: RE.prepare(opt.get("lumiere", "studio"), int(opt.get("ech", 64))); K.images(opt["images"], False, True, "_t")\n'; assert q.count(a)==1
q=q.replace(a,a+'if "nuit" in opt: G.matiere(Z_ + "/travail/atlas", nuit=float(opt.get("force", 1.1))); RE.prepare("nuit", int(opt.get("ech", 64))); K.images(opt["nuit"], False, True, "_n")      # gravures eclairees, poste dans le noir : a comparer a la photo 03f\n')
open(S+".neuf","w",encoding="utf-8").write(q); os.replace(S+".neuf",S); print("ok")
