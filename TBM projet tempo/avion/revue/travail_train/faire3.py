import json
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
R={"TRAIN":0.0,"AMORTISSEUR":0.0}; S={"TRAIN":100.0,"AMORTISSEUR":68.0}; V={"TRAIN":100.0,"AMORTISSEUR":0.0}
L=[]
def a(nom,centre,d,large,et,ratio=.72,soleil=(.5,-.5,.6),sol=False,**k):
    e=dict(et); e.update(k.pop("e",{})); L.append(dict(nom=nom,centre=centre,dir=d,large=large,ratio=ratio,soleil=soleil,avec_sol=sol,etat=e,**k))
# noms de pieces d'abord (rapide)
a("q_c2_025",(0,-30,-66),(.12,-1,.10),62,{"TRAIN":25.0,"AMORTISSEUR":0.0},px=1300,quoi="330:180,300:250,540:105,290:410,610:330,680:420,520:240,955:857,1030:640,840:610,420:97")
a("q_c3_025",(0,-30,-66),(-.75,-.35,-.55),62,{"TRAIN":25.0,"AMORTISSEUR":0.0},px=1300,quoi="215:170,325:225,390:220,440:285,1050:510,1125:530")
# video 6:50 (derriere le puits, vers l'avant)
a("d14_video650",(0,-20,-56),(-.03,-.28,-1),58,S,ratio=.5625,focale=24,soleil=(.2,-.2,-1))
a("d15_dessous_droite",(-3,-21,-62),(-.5,-1,.25),26,V,ratio=.75,soleil=(-.4,-.8,.5))
a("d16_dessous_gauche",(3,-21,-62),(.6,-1,.1),26,V,ratio=.75,soleil=(.5,-.8,.3))
a("d17_compas",(0,-36,-45),(.75,.05,.8),17,S,ratio=1.0,soleil=(.7,.3,.6))
a("d18_compas_arriere",(0,-35,-50),(-.7,.1,-.8),17,S,ratio=1.0,soleil=(-.6,.4,-.6))
a("d19_braq_g",(0,-38,-48),(.35,.0,1),40,S,ratio=1.0,soleil=(.5,.3,.8),e={"BRAQUAGE":28.0})
a("d20_braq_d",(0,-38,-48),(.35,.0,1),40,S,ratio=1.0,soleil=(.5,.3,.8),e={"BRAQUAGE":-28.0})
a("d21_direction_g",(0,-16,-62),(.0,-1,.35),34,S,ratio=.75,soleil=(.1,-.9,.4),e={"BRAQUAGE":28.0})
a("d22_direction_d",(0,-16,-62),(.0,-1,.35),34,S,ratio=.75,soleil=(.1,-.9,.4),e={"BRAQUAGE":-28.0})
a("d23_bords",(0,-27,-84),(.5,-.8,-.4),28,V,ratio=.75,soleil=(.5,-.7,-.4))
json.dump(L,open(T+"lot3.json","w"))
