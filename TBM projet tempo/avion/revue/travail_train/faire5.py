import json
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
S={"TRAIN":100.0,"AMORTISSEUR":68.0}; V={"TRAIN":100.0,"AMORTISSEUR":0.0}
L=[]
def a(nom,centre,d,large,et,ratio=.72,soleil=(.5,.6,.5),sol=False,**k):
    e=dict(et); e.update(k.pop("e",{})); L.append(dict(nom=nom,centre=centre,dir=d,large=large,ratio=ratio,soleil=soleil,avec_sol=sol,etat=e,**k))
a("d30_jante_g",(1.9,-47.6,-46.3),(1,.06,.12),10.5,S,ratio=1.0,soleil=(.8,.5,.4),sol=True)
a("d31_jante_d",(-1.9,-47.6,-46.3),(-1,.06,.12),10.5,S,ratio=1.0,soleil=(-.8,.5,.4),sol=True)
a("d32_pneu_face",(0,-47.6,-46.3),(.25,.12,1),16,S,ratio=1.0,soleil=(.4,.5,.8),sol=True)
a("d33_bord_g",(6.4,-24.6,-62.6),(1,-.35,.15),11,V,soleil=(.7,-.4,.3))
a("d34_bord_g_ar",(6.4,-25.0,-74.0),(1,-.35,.15),11,V,soleil=(.7,-.4,.3))
a("d35_bord_d",(-6.4,-24.6,-64.0),(-1,-.35,.15),15,V,soleil=(-.7,-.4,.3))
a("d36_dedans_g",(6.4,-28.5,-66.0),(-1,-.12,.12),46,V,ratio=.45,soleil=(-.6,.3,.5))
a("d37_dedans_d",(-6.4,-28.5,-66.0),(1,-.12,.12),46,V,ratio=.45,soleil=(.6,.3,.5))
a("d38_nez_portes",(0,-26.5,-47.5),(.15,-.35,1),17,V,ratio=.8,soleil=(.3,.2,1))
json.dump(L,open(T+"lot5.json","w"))
