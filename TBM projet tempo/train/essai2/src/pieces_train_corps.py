from geo import *; from formes import *; from fonte import *
import cotes_train as K, numpy as np
X=(1,0,0); Y=(0,1,0); Z=(0,0,1)
def pieces():
    z=K.PIVOT_T[2]
    col=cylindre((0,14.6,0),(0,24.6,0),K.R_CORPS,.05)
    tete=tourne([(24.3,0),(24.3,1.98),(25.2,2.02),(27.2,2.16),(29.0,2.2),(29.75,2.12),(29.95,1.95),(29.95,0)],repere((0,0,0),Y,X),0)
    bras=cylindre((-5.85,27.2,z),(5.85,27.2,z),1.10,.06); f=union(union(tete,col,r=.3),bras,r=.7)
    jupe=tourne([(14.2,0),(14.2,2.5),(15.2,2.55),(16.4,2.42),(17.4,2.1),(18.2,1.95),(18.2,0)],repere((0,0,0),Y,X),0); f=union(f,jupe,r=.3); f=moins(f,cylindre((0,13,0),(0,17.0,0),1.95,0),r=.03)
    o=coule(f,(-6.2,14,-2.8),(6.2,30.2,4.4),"JAMBE_CORPS",9000,"train_blanc",K.T2H,.06)
    P=tuyau([K.t(0,9,0),K.t(0,18,0)],K.R_TIGE,n=32,fin="chrome")
    return [dict(p=o,nom="JAMBE_CORPS",os_="JAMBE",libelle="Corps de l'atterrisseur",ref=""),dict(p=P,nom="PISTON",os_="COULISSANT",libelle="Tube coulissant",ref="")]
DECORS=[dict(nom="essai",sur="JAMBE_CORPS",o=K.t(0,21,-1.95),n=K.dt(0,0,-1),x=(1,0,0),l=2.2,h=1.4,libelle="Plaque d'essai")]
