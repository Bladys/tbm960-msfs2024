# plusieurs vues libres en un seul lancement : vues.py -- <blend> <dossier> <liste.json> [taille=900] [ech=24]
# liste : [{"nom","centre","dir","large","etat","seul","cache","focale","oeil"}]  (oeil : position de l'oeil, prioritaire sur dir)
import sys, os, json
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
A=sys.argv[sys.argv.index("--")+1:]; blend,out,lst=A[:3]; opt=dict(a.split("=",1) for a in A[3:]); src=opt.pop("src",W+"fus3/porte_pilote/src")
sys.path.insert(0,src); f=src+"/voir_fus.py"; sys.argv=["x","--",blend,out]+["%s=%s"%k for k in opt.items()]
ns={"__name__":"__main__","__file__":f}; exec(compile(open(f,encoding="utf8").read(),f,"exec"),ns)
import numpy as np
for v in json.load(open(lst,encoding="utf8")):
    ns["pose"](ns["K"].lit(v.get("etat","")))
    for o in ns["PIECES"]: o.hide_render=("seul" in v and not ns["choisi"](o,v["seul"].split(","))) or ("cache" in v and ns["choisi"](o,v["cache"].split(",")))
    c=np.array(v["centre"],float); 
    if "oeil" in v:                                  # vue depuis un point : largeur du cadre a la distance du centre
        e=np.array(v["oeil"],float); d=e-c; D=float(np.linalg.norm(d)); la=v["large"]; ns["vue"](v["nom"],tuple(c),tuple(d),la,focale=36*D/la,ratio=v.get("ratio",.8))
    else: ns["vue"](v["nom"],tuple(c),tuple(v["dir"]),v["large"],focale=v.get("focale",85),ratio=v.get("ratio",.8))
