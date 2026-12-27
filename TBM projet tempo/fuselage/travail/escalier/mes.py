# -*- coding: utf-8 -*-
"""mesures sur N2PD (camera n2_E, repere local de l'escalier) : px d'origine -> point sur un plan"""
import sys, json, numpy as np
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import mouv_fus_escalier as K
X=json.load(open("n2_vues.json")); cam=X["cameras"]["n2_E"]; Ei=np.linalg.inv(K.E0); POS=(Ei@np.r_[cam["pos"],1])[:3]; R=np.array(cam["R"])@K.E0[:3,:3]; f=cam["f"]; k1=-.015
def ray(x,y,dist=True):
    X_,Y_=(x-1920)/f,(y-2880)/f
    if dist:
        a,b=X_,Y_
        for _ in range(6): g=1+k1*(a*a+b*b); a,b=X_/g,Y_/g
        X_,Y_=a,b
    d=np.array([X_,Y_,1.])@R; return d/np.linalg.norm(d)
def plan_f(x,y,z,dist=True): d=ray(x,y,dist); t=(z-POS[2])/d[2]; return (POS+t*d)[:2]
def plan(x,y,o,n,dist=True): d=ray(x,y,dist); t=np.dot(np.asarray(o)-POS,n)/np.dot(d,n); return POS+t*d
def proj(P):
    P=np.atleast_2d(np.asarray(P,float)); Q=(P-POS)@R.T; x,y=Q[:,0]/Q[:,2],Q[:,1]/Q[:,2]; g=1+k1*(x*x+y*y); return np.stack([1920+f*x*g,2880+f*y*g],1)
# planches : (vue, origine du detourage, facteur affiche -> vue)
PL={"n4":("n2_bas",0,0,.725),"n5":("n2_bas",520,60,.725),"n2":("n2_mi",230,60,.589),"n3":("n2_mi",620,60,.514)}
def px(p,X_,Y_): v,x0,y0,k=PL[p]; q=X["vues"][v]; s=q["w"]/1200; return q["x0"]+(x0+X_*k)*s, q["y0"]+(y0+Y_*k)*s
def m(p,pts,z,nom=""):
    r=[plan_f(*px(p,*q),z,dist=False) for q in pts]; print(nom,"f=%.2f"%z," ".join("(%.2f;%.2f)"%tuple(q) for q in r)); return r
mi=lambda X_,Y_:(850+X_/3.2,4350+(Y_-198)/3.2); ba=lambda X_,Y_:(1000+(X_-567)/3.04,4850+(Y_-755)/3.04)      # n2_mi_av.jpg et n2_bas_av.jpg -> px d'origine
def mo(c,pts,z,nom=""): r=[plan_f(*c(*q),z) for q in pts]; print(nom,"f=%.2f"%z," ".join("(%.2f;%.2f)"%tuple(q) for q in r)); return r
if __name__=="__main__":
    print("camera locale",np.round(POS,1),"px/po a la marche",np.round(np.linalg.norm(proj([(12,-10,7)])-proj([(12,-10,6)])),1))
    mo(mi,[(575,485),(580,430),(600,400),(705,340),(860,232),(1010,130),(1045,97),(1070,97),(1100,120),(1135,178)],6.3,"joue mi, bord haut")
    mo(mi,[(1070,165)],6.2,"axe P1 (rondelle)"); mo(mi,[(800,130),(860,130),(905,90),(935,77),(965,95),(975,115)],7.1,"bossage P1")
    mo(ba,[(602,803)],6.2,"axe P2 (rondelle)"); mo(ba,[(0,1390),(170,1255),(370,1090),(430,1000),(480,890),(530,790),(565,740),(600,728),(622,745)],6.3,"joue basse, bord haut")
    mo(ba,[(610,860),(575,990),(570,1045)],6.3,"joue basse, bord arriere"); mo(ba,[(0,1490),(560,1060)],6.2,"tapis bas")
    mo(ba,[(395,640),(470,740),(490,855),(410,835),(375,690)],7.11,"facette du pied"); mo(ba,[(405,560),(435,512),(470,525),(440,590),(410,606)],7.38,"trou du pion")
    mo(ba,[(558,290),(698,317)],7.0,"butees"); mo(ba,[(500,390),(605,380),(565,740)],7.38,"ame, dos")
    m("n5",[(200,727),(200,697),(200,760),(185,727),(216,727)],-8.1,"galet"); m("n5",[(145,675),(185,672),(190,735),(150,742)],-7.6,"bloc du pied arriere")
    m("n5",[(140,735),(132,855),(45,930),(75,810),(100,775),(122,690)],-6.46,"joue basse arriere"); m("n5",[(95,640),(125,612),(20,960),(45,960),(165,262),(200,240)],-7.06,"barre arriere : cran, bouts")
    m("n5",[(187,667)],-8.05,"trou pres du bout"); m("n5",[(285,340),(255,437),(227,537)],-7.6,"trous longue poche"); m("n5",[(285,340),(255,437),(227,537)],-8.0,"trous longue poche (surface)")
