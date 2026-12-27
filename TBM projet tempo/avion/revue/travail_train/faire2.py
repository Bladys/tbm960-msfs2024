import json
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
R={"TRAIN":0.0,"AMORTISSEUR":0.0}; S={"TRAIN":100.0,"AMORTISSEUR":68.0}; V={"TRAIN":100.0,"AMORTISSEUR":0.0}
L=[]
def a(nom,centre,d,large,et,ratio=.72,soleil=(.5,-.5,.6),sol=False,**k):
    e=dict(et); e.update(k.pop("e",{})); L.append(dict(nom=nom,centre=centre,dir=d,large=large,ratio=ratio,soleil=soleil,avec_sol=sol,etat=e,**k))
# pose au sol
a("d04_face",(0,-38,-48),(.04,-.03,1),40,S,ratio=1.0,soleil=(.35,.25,.9),sol=True)
a("d05_34g",(0,-38,-50),(.62,-.02,.78),40,S,ratio=1.0,soleil=(.7,.25,.65),sol=True)
a("d06_droite",(0,-38,-52),(-1,.0,.12),44,S,ratio=.95,soleil=(-.75,.3,.5),sol=True)
a("d07_arriere",(0,-36,-56),(.35,.0,-1),40,S,ratio=1.0,soleil=(.5,.3,-.8),sol=True)
a("d08_contact",(0,-51,-46.3),(1,.06,.25),17,S,ratio=.6,soleil=(.7,.4,.5),sol=True)
# train rentre, de pres
a("d01_ferme",(0,-26,-66),(0,-1,.02),34,R,ratio=1.4,soleil=(-.5,-.7,.3))
a("d02_bord_avant",(0,-25,-48),(.35,-.9,.45),18,R,soleil=(-.4,-.6,.5))
a("d03_fente",(0,-27,-89),(-.35,-.85,-.45),20,R,soleil=(-.3,-.8,.2))
# puits
a("d10_dessous",(0,-20,-69),(0,-1,.05),50,V,ratio=.6,soleil=(.1,-.9,.2))
a("d11_vers_arriere",(0,-17,-88),(0,-.35,1),16,V,ratio=.8,focale=24,soleil=(.1,-.6,.8))
a("d12_vers_avant",(0,-16,-55),(.05,-.45,-1),18,V,ratio=.8,focale=24,soleil=(-.1,-.6,-.8))
a("d13_phare",(1.82,-27.9,-46.96),(.05,.03,1),9,S,ratio=1.0,soleil=(.35,.35,.9))
json.dump(L,open(T+"lot2.json","w"))
