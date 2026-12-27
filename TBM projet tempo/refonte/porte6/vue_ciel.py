# comme vue.py, mais a la lumiere du ciel seule (ombres cuites bien visibles) : vue_ciel.py <projet/> <sortie> [anim=ANIM:t@MODULE] nom=o:t:champ ...
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR,S0=sys.argv[1:3]; V=sys.argv[3:]; sys.argv=sys.argv[:1]; sys.path.insert(0,T+"refonte/exterieur/travail")
import rendu; rendu.PROJET=PR; from rendu import Scene,rend,regarde
AN={}
for v in [v for v in V if v.startswith("anim=")]: a,m=v[5:].split("@"); a,t=a.split(":"); AN.setdefault(m,{})[a]=float(t)
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],AN,livree=None,niveau=0,dossier=PR+"model",q=2048); rendu.FORCE_SOLEIL=0.; 
for v in V:
    if v.startswith("anim="): continue
    n,r=v.split("="); o,t,c=r.split(":"); rend(S,regarde(tuple(map(float,o.split(","))),tuple(map(float,t.split(","))),float(c)),1200,800,S0+"/%s.jpg"%n,mode="jeu",ombres=False,expo=1.5); print(n,flush=True)
