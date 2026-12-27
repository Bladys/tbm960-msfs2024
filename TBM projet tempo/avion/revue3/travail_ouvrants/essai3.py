from pts import *
S=Scene()
S.vue("q21_levier_int",(33.5,45.5,-221),(.45,-.86,.10),15,ratio=.85,L=1100,etat=dict(PORTE_CABINE=1),soleil=(.75,-.35,.45))
S.vue("q22_bas_porte",(46,49,-226),(.40,-.80,-.10),16,ratio=.85,L=1100,etat=dict(PORTE_CABINE=1),soleil=(.75,-.35,.45))
S.vue("q23_levier_ferme",(22,10,-219),(-1,.25,.10),16,ratio=.85,L=1100,etat={},soleil=(-.75,.5,.3),focale=40)
