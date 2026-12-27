# -*- coding: utf-8 -*-
"""Complete sol_mesure.json : cameras, instants du train, corrections. Verifie aussi ce que donne un reglage partiel (hauteur seule, hauteur + roulis)."""
import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, json
from mesures import SOL
f='mesure_sol/sol_mesure.json'; S=json.load(open(f,encoding='utf-8')); c=S['plan_chariot']; P=lambda x,a:c['y0']+c['par_x']*(x-150)+c['par_a']*(a+58.4)
W={'AV_G':(168.2,-31.3),'AR_G':(168.6,-86.0),'AV_D':(131.8,-30.6),'AR_D':(131.4,-85.7)}; besoin={k:float(P(x,a)-SOL(a)) for k,(x,a) in W.items()}; H=float(P(150,-58.4)-SOL(-58.4)); r=c['par_x']; t=c['par_a']+.005345
print('besoin par roue (in) :',{k:round(v,2) for k,v in besoin.items()},'; H %.2f'%H)
print('hauteur seule, erreur restante :',{k:round(v-H,2) for k,v in besoin.items()}); print('hauteur + roulis :',{k:round(v-H-r*(W[k][0]-150),2) for k,v in besoin.items()}); print('hauteur + roulis + tangage :',{k:round(v-H-r*(W[k][0]-150)-t*(W[k][1]+58.4),2) for k,v in besoin.items()})
cam=lambda n:dict(zip(('oeil_x','oeil_y','oeil_a','rot_1','rot_2','rot_3','focale_px','cx','cy'),np.round(np.load('mesure_sol/%s.npy'%n)[:9],5).tolist()))
S['cameras']={'convention':'pouces, repere H ; vecteur de rotation en radians (cam.py) ; pixels, u vers la droite, v vers le bas','p1_cable.png':cam('p1_cam1'),'p2_groupe.png':cam('p2_cam3'),'p3_cale.png':cam('p3_cam1')}
S['train']={'TRAIN_AVANT_s':round(float(np.load('mesure_sol/p3_t.npy')),3),'AMORTISSEUR_PRINCIPAL_G_s':round(float(np.load('mesure_sol/p1_amort_g.npy')),4),'prevu':{'TRAIN_AVANT_s':11.24,'AMORTISSEUR_PRINCIPAL_s':1.3336}}
S['corrections_mesurees_sur_ce_parking']={'chariot':{'hauteur_po':round(H,2),'roulis_deg_gauche_haute':round(float(np.degrees(np.arctan(r))),2),'tangage_deg_nez_haut':round(float(np.degrees(np.arctan(c['par_a'])-np.arctan(-.005345))),2),'pivot_H':[150,round(float(SOL(-58.4)),2),-58.4],'par_roue_po':{k:round(v,2) for k,v in besoin.items()}},
 'cable_fixe':{'relevement_a_la_jonction_84_-76_po':.53,'par_pouce_vers_l_avant':.0466,'par_pouce_vers_la_gauche':-.0068,'ecart_restant_max_po':.19},'cales_avant':{'noeud':'CALES_POINT','translation_actuelle_m':[0,-.38569,-.034552],'translation_abaissee_5mm_m':[0,-.390529,-.035812]}}
json.dump(S,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1); Z=json.load(open(f,encoding='utf-8')); print('relu :',list(Z),len(Z['points']),'points'); print(json.dumps(Z['cameras'],ensure_ascii=False)[:900])
# pente uniforme : effet de la pesanteur laterale sur l'assiette
hcg=4.457*12; dl=.01*hcg/(2*76.26)/.43; print('pente uniforme de 1 %% : jambes +-%.3f in, soit %.2f in au chariot'%(dl*5.2,dl*5.2*150/76.26))
