from pts import *
S=Scene()
S.vue("q01_marches_dessus",(47,-30,-218),(.55,.75,.36),46,ratio=.85,etat=dict(PORTE_CABINE=1))
S.vue("q02_marches_dessous",(42,-28,-218),(.62,-.60,.50),52,ratio=.8,etat=dict(PORTE_CABINE=1),soleil=(.75,.1,.45))
S.vue("q07_porte_cab_dedans",(36,42,-218),(.45,-.86,.24),62,ratio=.8,etat=dict(PORTE_CABINE=1),soleil=(.75,-.35,.45))
S.vue("q08_seuil_coin",(17.5,-14,-235),(.74,.58,.34),22,ratio=.8,etat=dict(PORTE_CABINE=1),soleil=(.85,.35,.35))
