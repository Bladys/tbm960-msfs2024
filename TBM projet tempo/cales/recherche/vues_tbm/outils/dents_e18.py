"""positions des dents (nervures) lues sur les loupes, ramenees au plan de la face d'extremite ; + erreur par tirages"""
import numpy as np, json, sys, io, contextlib
sys.path.insert(0,sys.path[0]); from pose_e18 import coupe
import mesure_e18 as M
p=json.load(open(sys.path[0]+"/pose_e18.json")); mm=25.4
def muet(*a):
    with contextlib.redirect_stdout(io.StringIO()): return M.bloc(*a)
def pente(nom,U,sens):
    U=np.array(U); a,b=np.polyfit(U[:,1],U[:,0],1); print(nom,"pente %.1f deg"%np.degrees(np.arctan(1/abs(a))),"points",U.round(0).tolist()); d=np.hypot(*np.diff(U,axis=0).T); print("    pas successifs (mm)",d.round(1).tolist())
g,u,n,k=muet("av",(4537,2699.8),(4609,2704.5),{},M.avD); nn=n if n[0]>0 else -n; k_=nn@g
# longueur du bloc avant : sommet proche (4567,2612.5) -> sommet lointain (4627,2594.5) a la meme hauteur
s0=coupe(p,(4567,2612.5),n,k)[0]; h=s0[1]
s1=coupe(p,(4627,2594.6),[0,1,0],h)[0]; print("hauteur du sommet proche %.0f mm ; sommet lointain a la meme hauteur : longueur %.0f mm, direction de l'arete %s"%(h*mm,np.linalg.norm(s1-s0)*mm,((s1-s0)/np.linalg.norm(s1-s0)).round(2)),"; long. suivant la normale %.0f mm"%((s1-s0)@nn*mm))
for L in (300,):
    o=g+nn*L/mm; f=lambda q:[((X:=coupe(p,q,nn,k_+L/mm)[0])-o)@u*mm, X[1]*mm]
    pente("cale avant, bout lointain (L=%d)"%L,[f(q) for q in [(4632,2595),(4637,2597.5),(4641,2604),(4645.5,2610.5),(4649.5,2617),(4653.7,2623),(4665,2640),(4668.5,2648),(4672.3,2654.5),(4675,2659.5),(4678,2665),(4678,2672)]],1)
    print("    sommet lointain, hauteur",round(f((4627,2594.5))[1]),"point bas droit",np.round(f((4675,2678))))
g,u,n,k=muet("ar",(4303,2676.0),(4372,2681.3),{},M.arD); f=lambda q:[((X:=coupe(p,q,n,k)[0])-g)@u*mm, X[1]*mm]
pente("cale arriere, flanc arriere (vers la queue)",[f(q) for q in [(4331.3,2602),(4326,2605.5),(4322.8,2611),(4319,2616),(4315.3,2621.5),(4306,2637),(4303,2643),(4300,2649),(4297.5,2654)]],-1)
pente("cale arriere, flanc cote pneu",[f(q) for q in [(4346,2604),(4350,2609.5),(4353.5,2614.5),(4357,2620),(4371,2648.5),(4373.5,2654),(4377,2660),(4380.7,2667),(4381,2674)]],1)
b1=f((4360.8,2631)); b2=f((4367,2642.7)); print("bande jaune : largeur le long de la pente %.0f mm, milieu a %.0f mm du sol"%(np.hypot(b1[0]-b2[0],b1[1]-b2[1]),(b1[1]+b2[1])/2)); 
w1=(4375,2628);
# bande vers le fond : longueur visible non mesurable (cachee par le pneu)
rng=np.random.default_rng(1); D=[]
for i in range(300):
    q=np.array(p)*1.0; q[0]*=1+rng.normal(0,.01); q[4:7]+=rng.normal(0,1,3)*np.array([3,.7,2])*.5; M.p=list(q); e=lambda a,b,s=1.0:(a+rng.normal(0,s),b+rng.normal(0,s))
    g,u,n,k=muet("ar",e(4303,2676.0),e(4372,2681.3),{},M.arD); f=lambda Q:[((X:=coupe(list(q),Q,n,k)[0])-g)@u*mm, X[1]*mm]; a=f(e(4338,2601)); b=f(e(4297,2664)); c=f(e(4381,2670)); d=np.array([f(t) for t in M.arD]); A=np.c_[2*d,np.ones(len(d))]; s=np.linalg.lstsq(A,(d**2).sum(1),rcond=None)[0]
    g,u,n,k=muet("av",e(4537,2699.8),e(4609,2704.5),{},M.avD); a2=f(e(4567,2612.5)); d2=np.array([f(t) for t in M.avD]); A=np.c_[2*d2,np.ones(len(d2))]; s2=np.linalg.lstsq(A,(d2**2).sum(1),rcond=None)[0]
    D.append([a[1],c[0]-b[0],2*np.sqrt(s[2]+s[0]**2+s[1]**2),s[1],a2[1],2*np.sqrt(s2[2]+s2[0]**2+s2[1]**2),s2[1]])
D=np.array(D); print("arriere : hauteur, largeur hors tout, disque, hauteur du disque ; avant : hauteur, disque, hauteur du disque"); print("moyenne",D.mean(0).round(1)); print("ecart-type",D.std(0).round(1))
