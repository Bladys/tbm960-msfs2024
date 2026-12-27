from pts import *
S=Scene()
S.vue("q10_montant_pil",(23.5,16,-143),(.70,.05,.72),34,ratio=.9,etat=dict(PORTE_PILOTE=1))
S.vue("q09_pil_dedans",(40,8,-119),(-.42,.12,-.90),44,ratio=.95,etat=dict(PORTE_PILOTE=1),soleil=(.75,.4,-.75),focale=35)
S.vue("q12_soute_ouverte",(27,-3,-81),(.80,.10,.55),50,ratio=.85,etat=dict(PORTE_COFFRE=1,TRAPPE_GPU=1))
S.vue("q13_gpu",(23,-24,-67),(.80,.05,.60),30,ratio=.9,etat=dict(PORTE_COFFRE=1,TRAPPE_GPU=1))
S.vue("q16_issue_dedans",(-14,6,-189),(.9,.3,.1),50,ratio=.8,etat=dict(ISSUE_SECOURS=1),focale=24)
