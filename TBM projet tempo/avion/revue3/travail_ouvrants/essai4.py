from pts import *
S=Scene()
S.vue("q24_poignee_pil",(26,5.5,-129.5),(1,.10,.25),14,ratio=.7,L=1100,etat=dict(PORTE_PILOTE=1) if False else {},soleil=(.75,.5,.45))
S.vue("q25_phare",(26,-5,-127.5),(1,.05,.2),9,ratio=.8,L=1100,etat={},soleil=(.75,.5,.45))
S.vue("q26_seuil",(17,-15,-238),(.55,.75,.30),13,ratio=.8,L=1100,etat=dict(PORTE_CABINE=1),soleil=(.6,.6,.45))
S.vue("q27_issue_ouverte",(-24,14,-183),(-1,.12,.25),46,ratio=.8,L=1100,etat=dict(ISSUE_SECOURS=1),soleil=(-.75,.6,.45))
S.vue("q28_oxy",(-26,-16,-207),(-.95,.05,-.25),26,ratio=.8,L=1100,etat=dict(TRAPPE_OXYGENE=1),soleil=(-.75,.6,.1))
