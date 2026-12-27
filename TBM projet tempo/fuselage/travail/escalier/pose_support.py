import sys; sys.path.insert(0,".")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from pose_platine import kt,n2,np
# x mesures par rapport a la vis b (24,21 dans le modele, y -0,11) ; KT : tout au plan -195,9 ; N2PD : au plan du mur, par rapport au bord droit du montant (23,72)
b=kt((1157.5,1450),-195.9); r=lambda x,y,a=-195.9:np.round(kt((x,y),a)-b+np.array([24.21,-.11]),2)
for n,p in {"vis c1":(1072,572),"vis c2":(1157,572),"languette g":(1040,590),"languette bas g":(1048,608),"languette bas d":(1120,612),"languette d":(1128,600),"recoin d haut":(1190,575),"recoin d bas":(1190,618),"bord garniture vertical":(1100,680),"coin":(1105,642),"coin2":(1130,630),"bord 3":(1165,626),"bord 4":(1190,618),"bord 5":(1215,600),"bord 6":(1240,585),"bord 7":(1262,583),"oeil":(1279,528),"crete col":(1150,436),"dessous col":(1130,553),"bande bord g":(1030,650),"bande bord d":(1092,690),"noir haut 1":(1060,392),"noir haut 2":(1150,381),"noir haut 3":(1190,396),"noir haut 4":(1215,425),"noir haut 5":(1262,432),"noir haut 6":(1283,452)}.items(): print("KT  %-24s"%n,r(*p).tolist(), "  au plan -196,6",r(*p,-196.6).tolist())
e=n2((787,330),-195.9); s=lambda x,y:np.round(n2((x,y),-195.9)-np.array([e[0]-23.68,0]),2)
for n,p in {"bord d montant":(787,330),"coin":(783,280),"bord 2":(800,264),"bord 3":(825,253),"bord 4":(850,240),"bord 5":(868,225),"bord 6":(875,213),"vis possible":(790,225),"vis possible 2":(765,220)}.items(): print("N2  %-24s"%n,s(*p).tolist())
