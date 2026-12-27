from ventre import *
v="3l95vt"
print("portes : bords bas, plan y")
for n,X,Y,y in [("droite av bas ext",150,668,-30.2),("droite av bas int",195,600,-30.2),("droite ar bas ext",355,920,-31.6),("gauche av bas ext",940,640,-30.2),("gauche av bas int",880,590,-30.2),("gauche ar bas ext",862,938,-31.6),("gauche ar bas int",808,925,-31.6)]:
    r=plan("aopa",px(v,X,Y)[1],1,y); print("%-22s"%n,np.round(r,2))
print("portes : bord haut avant, plan a=-45.5")
for n,X,Y in [("droite haut ext",68,265),("droite haut int",130,390),("droite bas ext",150,668),("droite bas int",195,600),("gauche haut ext",938,240),("gauche haut int",880,400),("gauche bas ext",940,640),("gauche bas int",880,590),("trait noir haut d",65,262),("sangle orange d",125,320),("sangle orange g",897,305),("vis bas ferrure",930,232)]:
    r=plan("aopa",px(v,X,Y)[1],2,-45.5); print("%-22s"%n,np.round(r,2))
print("F-HAHF : detail du ventre", np.round(plan("fhahfG",(1598,1815),0,0.0),2), np.round(plan("fhahfG",(1598,1815),0,8.0),2))
