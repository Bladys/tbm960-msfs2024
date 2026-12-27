import json
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_train/"
L=[]
for t in (0,10,25,40,55,70,85,100):
    e={"TRAIN":float(t),"AMORTISSEUR":0.0}
    L.append(dict(nom="c1_%03d"%t,centre=(0,-30,-62),dir=(.80,-.28,.52),large=62,ratio=.72,soleil=(.7,-.1,.5),avec_sol=False,etat=e))
    L.append(dict(nom="c2_%03d"%t,centre=(0,-30,-66),dir=(.12,-1,.10),large=62,ratio=.72,soleil=(.3,-.7,.5),avec_sol=False,etat=e))
    L.append(dict(nom="c3_%03d"%t,centre=(0,-30,-66),dir=(-.75,-.35,-.55),large=62,ratio=.72,soleil=(-.6,-.3,-.5),avec_sol=False,etat=e))
json.dump(L,open(T+"lot1.json","w"))
