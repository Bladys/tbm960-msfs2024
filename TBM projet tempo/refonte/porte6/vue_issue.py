import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; n,D=sys.argv[1:3]; sys.argv=sys.argv[:1]; sys.path.insert(0,T+"refonte/exterieur/travail")
import rendu; PR=T+"cockpit_d/integration/final/projet/"; rendu.PROJET=PR; from rendu import Scene,rend,regarde
S=Scene(["FUSELAGE","PORTES","CABINE"],{"PORTES":{"ISSUE_SECOURS":4.0}},livree=None,niveau=0,dossier=(D if D!="-" else PR+"model"),q=2048)
for v,o,t,c in (("issue",(.18,.62,-3.95),(-.05,.05,-4.85),.55),): rend(S,regarde(o,t,c),1200,680,T+"refonte/porte6/img/c6b/%s_%s.jpg"%(v,n),soleil=(.5,.8,-.2),mode="jeu",ombres=False); print("ok",n)
