import sys; sys.path.insert(0,W+"fus3/peau_livree/outils")
import camp as C
L=[]
for ph,c in (("fhahf554",1),("fhahf651",1),("n330kt",1),("n960dh",1),("oeemh",1)):
    p=C.S.flanc(13.6,-351.5,c); L.append((ph,p,"plaque G"))
p=C.S.flanc(15.2,-352.3,-1); L.append(("n961pg",p,"plaque D"))
planche(L, W+"fus3/peau_livree/img/plaques.jpg", demi=34, zoom=9, gamma=1.5, croix=False, cols=3)
L=[]
for ph,c in (("fhahf554",1),("fhahf651",1),("n330kt",1),("n960dh",1),("oeemh",1),("n961pg",-1)):
    p=C.S.flanc(12.2,-361.0,c); L.append((ph,p,"etoile cone"))
planche(L, W+"fus3/peau_livree/img/cone.jpg", demi=34, zoom=9, gamma=1.3, croix=True, cols=3)
