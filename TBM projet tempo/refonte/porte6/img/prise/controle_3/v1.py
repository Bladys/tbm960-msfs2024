exec(open("ras.py").read())
import time; t=time.time()
S=scene()
q,_=K.vers_carte(CR[None]); nout=-K.normale(q,K._CX)[0]
# 1. dehors a travers la glace, comme 930 creux cote vitre : depuis l'avant-gauche, un peu dessous
c,ea,eb,n=np.load("axes.npy")
e=CR+unit(np.array((.85,-.35,.0)))*20
rend(S,e,CR,f=1.25,taille=(1100,900),soleil=(.8,.35,-.45),etiq=ETIQ).save("v_dehors.jpg",quality=92); print(e.round(1),time.time()-t)
# 2. oeil du pilote
rend(S,OEIL,CR,f=1.45,taille=(1100,900),soleil=(-.3,.75,.55),etiq=ETIQ).save("v_pilote.jpg",quality=92)
print(time.time()-t)
