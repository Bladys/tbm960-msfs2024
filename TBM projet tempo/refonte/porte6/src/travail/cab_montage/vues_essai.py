# vues_essai.py <avant|apres> <mode> <largeur> nom... : memes cameras que les photos (src/travail/cameras.json) ou vues de controle
import sys, os, json, numpy as np
os.environ["ESSAI"]=sys.argv[1]; MO=sys.argv[2]; W=int(sys.argv[3]); noms=sys.argv[4:]
T="H:/TBM 980/TBM 960/TBM projet tempo/"; E=T+"refonte/porte6/src/travail/cab_montage/"; sys.path.insert(0,E); sys.dont_write_bytecode=True
import montage, rendu
from rendu import rend
C=json.load(open(T+"refonte/porte6/src/travail/cameras.json"))
def cam(o,c,hfov,roll=0,taille=(1200,800)):
    o,c=np.array(o,float),np.array(c,float); d=c-o; d/=np.linalg.norm(d); return [list(taille),[*o,np.arctan2(d[0],d[2]),np.arcsin(d[1]),.5/np.tan(np.radians(hfov)/2),roll]]
IN=.0254; h=lambda x,y,a:(x*IN,y*IN,a*IN)
C.update(plaf_poste=cam((.30,.57,-3.62),(.05,1.05,-3.20),95), plaf_jonction=cam((.25,.55,-3.30),(-.05,.95,-4.20),90), plaf_cab=cam((0,.55,-5.6),(0,.85,-3.9),85),
  montant_ar=cam((.20,.62,-3.40),(.60,.70,-4.05),75), montant_ar_d=cam((-.05,.65,-3.45),(-.62,.62,-4.0),75), porte_fen=cam(h(2,20,-140),h(24,12,-126),80), porte_bas=cam(h(3,14,-130),h(24,0,-126),85),
  masques=cam(h(0,22,-128),h(20,28,-150),80), tablette=cam(h(2,22,-135),h(22,8,-118),75), buse=cam(h(10,11,-126),h(23,5.5,-120),50), soleil=cam(h(6,20,-135),h(10,28,-105),80),
  palon=cam(h(8,14,-130),h(22,-6,-122),70), poignee=cam(h(6,16,-134),h(21,20,-128),55), prise_g=cam(h(30,22,-110),h(20,20,-128),55))
for tn,t in dict(pil=(.32,.566,-3.62),haut=(.05,.80,-3.70),av=(.25,.55,-3.05),dr=(.10,.60,-3.35)).items():
    for dn,d in dict(ar=(0,0,-1),g=(1,0,0),d=(-1,0,0),h=(.02,1,.02),av=(0,0,1)).items(): C[tn+"_"+dn]=cam(t,np.array(t)+d,90,0,(800,800))
C.update(masque_g=cam(h(4,27,-138),h(18.5,26.5,-154),55), marche=cam(h(10,10,-122),h(23,-6,-121),70), marche2=cam(h(14,4,-132),h(23,-7,-120),60), fente=cam((.30,.62,-3.55),(.36,.99,-3.45),75), coin_av=cam(h(8,20,-128),h(23,15,-113),55))
C.update(prise_oeil=cam((.32,.566,-3.62),h(21,20,-128),45), prise_dehors=cam(h(34,23,-116),h(20,21,-128),48), prise_dessous=cam(h(13,9,-130),h(21,20,-128),45))
C.update(trap_d=cam((0,.62,-4.45),h(-14,30,-215),14), trap_g=cam((0,.62,-3.9),h(14,30.4,-190),16), cab_ar=cam((0,.62,-4.45),(0,.62,-6.2),75), cab_g=cam((-.25,.60,-4.9),(.6,.55,-4.5),80), hub=cam((.05,.60,-4.35),(.60,.50,-4.35),55), jonct=cam((0,.40,-4.05),(0,.80,-4.35),80))
C.update(bouche_pres=cam(h(2,20,-192),h(7.2,31.5,-184.4),32), soute_pres=cam(h(0,22,-222),h(8,24,-250),60), masque_c6=cam(h(4,27,-138),h(18.5,26.5,-154),45), arche_pres=cam(h(0,22,-215),h(10,27,-241),60))
FOND=(1.,0,1.) if os.environ.get("FOND") else None
S=rendu.Scene(["FUSELAGE","EMPENNAGE","PORTES","CABINE","CAPOT","COCKPIT","AILE_GAUCHE"],{},livree="RAYSTUDIO_N530VX",niveau=0,q=2048)
os.makedirs(E+"vues",exist_ok=True)
for n in noms:
    (w0,h0),x=C[n]; o=np.array(x[:3]); yw,pi,f,ro=x[3:7]; F=np.array([np.sin(yw)*np.cos(pi),np.sin(pi),np.cos(yw)*np.cos(pi)]); r=np.cross(F,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,F); r=r*np.cos(ro)+u*np.sin(ro)
    Hh=int(W*h0/w0); K=np.r_[o,F,r,.5/f*Hh/W]; rend(S,K,W,Hh,E+"vues/%s_%s_%s%s.jpg"%(os.environ["ESSAI"],MO,n,"_f" if FOND else ""),soleil=(.5,.8,-.2),mode=MO,ombres=False,fond=FOND); print(n,flush=True)
