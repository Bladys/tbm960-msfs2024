import json,sys
T="1400x1000"
def c(ce,d,l,f=35,**k): return dict(cam=dict(centre=ce,dir=d,large=l,focale=f),taille=T,**k)
V=dict(
 m_hub_g=c([25,19,-185],[1,.15,.1],26,50), g_hub_f1=c([25,23,-156],[1,.1,.12],9,50), p_hub_d={"cam":{"photo":"n961pg","centre":[-24,18,-205],"large":60}}, p_hublot23={"cam":{"photo":"n330kt","centre":[24,18,-195],"large":40}},
 h_joint1705_bas=c([25.5,-7.5,-170.5],[1,.12,.12],16), h_joint1961_bas_d=c([-25.5,-8,-196.1],[-1,.12,-.12],16), h_joint1461_bas=c([25.5,-7.5,-146.1],[1,.12,.12],16),
 g_joint_toit=c([13.2,34,-170.5],[.4,.85,.3],9,50), g_joint_flanc=c([26,2,-146],[1,.1,.15],9,50),
 g_pb_bas_c=c([0,20.8,-97.5],[.1,.65,.75],9,50), g_coin_pb_g=c([23.5,15.8,-126.5],[.85,.45,.25],9,50), g_fen_pil_ar=c([25,11.5,-140],[1,.2,-.1],9,50), m_pb_face=c([0,25,-108],[0,.75,.65],40,50),
 g_kar_nez_g=c([25,-13,-126],[.7,.25,.68],12,50), m_cone=c([8,8,-350],[.9,.3,-.3],26,50), h_cone_plaque=c([8,8,-350],[.9,.3,-.3],12),
 kar_vis=c([27,-11.5,-165],[1,.3,.3],9,60),
 griffe_miroir=c([28,-12,-165],[1,.45,.1],16,mode="miroir"), griffe_sans_aile=c([28,-12,-165],[1,.45,.1],16,mode="miroir",garde="PEAU_,KARMAN_,VITRE_"), griffe_vecteur=c([28,-12,-165],[1,.45,.1],16,mode="zebre"),
 griffe_miroir_d=c([-28,-12,-165],[-1,.45,.1],16,mode="miroir"), griffe_sans_aile_d=c([-28,-12,-165],[-1,.45,.1],16,mode="miroir",garde="PEAU_,KARMAN_,VITRE_"),
 capot_jeu=c([25,3,-76],[1,.15,.35],26,50), capot_zebre=c([25,3,-76],[1,.15,.35],26,50,mode="zebre"), av_coffre=c([24,8,-88],[1,.35,.3],44,mode="zebre"),
 joueur1_ferme={"cam":"user1"}, joueur2={"cam":"user2"})
json.dump(V,open(sys.argv[1],"w"),indent=0)
