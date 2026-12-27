import json
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
R={"TRAIN":0.0,"AMORTISSEUR":0.0}; S={"TRAIN":100.0,"AMORTISSEUR":68.0}; V={"TRAIN":100.0,"AMORTISSEUR":0.0}
L=[]
def a(nom,centre,d,large,et,ratio=.72,soleil=(.5,-.5,.6),sol=False,**k):
    e=dict(et); e.update(k.pop("e",{})); L.append(dict(nom=nom,centre=centre,dir=d,large=large,ratio=ratio,soleil=soleil,avec_sol=sol,etat=e,**k))
a("q_c2_000",(0,-30,-66),(.12,-1,.10),62,R,px=1300,quoi="982:588,1013:615,1020:617,845:742,870:770,1000:571,1000:580,960:570,540:105,290:410,735:360,1040:690,980:735")
a("d24_charniere_ar",(6.2,-26.5,-85.5),(.15,-1,-.1),9,R,soleil=(-.6,-.6,.4))
a("d25_charniere_mil",(6.1,-25.5,-64.5),(.15,-1,-.1),9,R,soleil=(-.6,-.6,.4))
a("d26_chrome",(0,-35.5,-49.6),(-.6,-.1,-.8),12,V,ratio=1.0,soleil=(-.6,.4,-.6))
a("d27_moteur_ouvert",(0,-14,-64),(.75,.62,.25),52,S,ratio=.7,soleil=(.6,.7,.2),e={"PORTE_GAUCHE":100.0,"PORTE_DROITE":100.0})
json.dump(L,open(T+"lot4.json","w"))
