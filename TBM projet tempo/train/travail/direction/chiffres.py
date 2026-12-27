import sys; sys.dont_write_bytecode=True; sys.path.insert(0,r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, math
import cotes_train as K
np.set_printoptions(precision=3,suppress=True)
f=lambda p: np.round(np.array(p),3)
print("ORIGINE",f(K.ORIGINE)); print("axe jambe dans H",f(K._AX), "dt Z",f(K.dt(0,0,1)))
print("PIVOT H",f(K.PIVOT))
for c in (1,-1):
    print("arbre",c,"bas",f(K.t(c*7.2,25.05,-.75)),"haut",f(K.t(c*7.2,31.45,-.75)),"liaison H",f(K.bout_liaison(c)),"T",f(K.h(*K.bout_liaison(c))))
print("V2 H",f(K.BIELLE_DIR_AV),"T",f(K.h(*K.BIELLE_DIR_AV)))
print("RELAIS a,b,p",K.RELAIS_A,K.RELAIS_B,K.RELAIS_P,"T",f(K.h(*K.RELAIS_A)),f(K.h(*K.RELAIS_B)),f(K.h(*K.RELAIS_P)))
print("dist pivot-a",np.linalg.norm(K.RELAIS_A-K.RELAIS_P),"pivot-b",np.linalg.norm(K.RELAIS_B-K.RELAIS_P))
print("PEDALES",f(K.PEDALES_LOIN)); d=K.PEDALES_LOIN-K.RELAIS_A; print("dir ressort",f(d/np.linalg.norm(d)),"L",np.linalg.norm(d))
d=K.RELAIS_B-K.BIELLE_DIR_AV; print("bielle L",np.linalg.norm(d),"dir",f(d/np.linalg.norm(d)))
print("amort fixe H",f(K.t(*K.AMORT["fixe"])),"mobile",f(K.t(*K.AMORT["mobile"])),"dist",np.linalg.norm(np.array(K.AMORT["fixe"])-np.array(K.AMORT["mobile"])))
for b in (-28,-20,-10,0,10,20,28):
    M=K.etat(1,0,b,0); g=K.angle_leviers(b)
    v1=K._pt(M["LEVIER_GALET_D"],K.BIELLE_DIR_AV); rb=K._pt(M["LEVIER_RELAIS"],K.RELAIS_B); ra=K._pt(M["LEVIER_RELAIS"],K.RELAIS_A); R=M["LEVIER_RELAIS"]; ang=math.degrees(math.atan2(R[0,2],R[0,0]))
    a1=K._pt(M["JAMBE"],K.t(*K.AMORT["fixe"])); m1=K._pt(M["TOURNANT"],K.t(*K.AMORT["mobile"]))
    ld=K._pt(M["LEVIER_GALET_D"],K.bout_liaison(-1)); lg=K._pt(M["LEVIER_GALET_G"],K.bout_liaison(1))
    print("braq %4d leviers %.2f v2 %s relaisB %s A %s ang %.2f Lbielle %.3f amort %.3f  liaisonD T %s G %s"%(b,g,f(v1),f(rb),f(ra),ang,np.linalg.norm(v1-rb),np.linalg.norm(a1-m1),f(K.h(*ld)),f(K.h(*lg))))
print("galet T", K.DIR_GALET, "levier L", K.LEVIER_L)
