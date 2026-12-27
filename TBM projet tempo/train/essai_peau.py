import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"); sys.dont_write_bytecode = True
import numpy as np, cotes_train as K, peau_ventre as PV
def jeu(nom,p): print("%-34s H (%.2f %.2f %.2f) peau %.2f -> au-dessus de %.2f"%(nom,*p,PV.y_peau(p[0],p[2]),p[1]-PV.y_peau(p[0],p[2])))
M={b:K.etat(1,0,b) for b in (-28,0,28)}
for b in M:
    jeu("bout V2 braquage %d"%b,K._pt(M[b]["LEVIER_GALET_D"],K.BIELLE_DIR_AV)); jeu("liaison D braquage %d"%b,K._pt(M[b]["LEVIER_GALET_D"],K.bout_liaison(-1))); jeu("liaison G braquage %d"%b,K._pt(M[b]["LEVIER_GALET_G"],K.bout_liaison(1))); jeu("relais b %d"%b,K._pt(M[b]["LEVIER_RELAIS"],K.RELAIS_B)); jeu("relais a %d"%b,K._pt(M[b]["LEVIER_RELAIS"],K.RELAIS_A))
jeu("pivot relais",K.RELAIS_P); jeu("arbre dir bas",K.t(7.2,25.05,-.75)); jeu("bielle dir milieu",(K.BIELLE_DIR_AV+K.RELAIS_B)/2)
jeu("collier ressort",(-3.2,-23.1,-81.25)); jeu("patte B bout",K.PATTE_B["bout"])
for x in (6.5,8,10,11,12): print("x",x,[round(float(PV.y_peau(x,a)),2) for a in (-46,-50,-55,-60,-65,-70,-73)])
