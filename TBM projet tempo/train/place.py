# ou est le ventre par rapport a l'essieu ? trois photos, repere de la jambe J (unites brutes), inclinaison 14,6 deg
import json,math,numpy as np, lit2 as L
c,s=math.cos(math.radians(14.6)),math.sin(math.radians(14.6))
av=lambda X:np.array([X[0], X[1]*c+X[2]*s, -X[1]*s+X[2]*c])          # J -> axes avion, origine = axe de jambe a hauteur d'essieu
ess=av([0,0,.29])
def sur(k,m,da):
    """point du rayon situe a da (pouces bruts) devant l'essieu, en axes avion relatifs a l'essieu"""
    p0=L.P(k,m,2,0.0); p1=L.P(k,m,2,5.0); q0=av(p0)-ess; q1=av(p1)-ess; t=(da-q0[2])/(q1[2]-q0[2]); return q0+t*(q1-q0)
def surx(k,m,x):
    p=L.P(k,m,0,x); return av(p)-ess
print("AOPA coins hauts avant des trappes")
for m,n in (((1027.6,2420),"droite"),((2735,2367),"gauche")):
    for da in (0.8,1.35,2.0): print("  ",n,da,np.round(sur("aopa",m,da),2))
W=lambda x0,y0,w:(lambda X,Y:(x0+X*w/1172,y0+Y*w/1172))
h=W(1050,1700,600); 
print("F-HAHF : ligne haute de la porte gauche (x=6) et ventre")
for n,m in dict(av_haut=h(106,180),av_bas=h(103,315),ar_haut=h(1032,208),ar_bas=h(1025,352),jante=(980+241*650/1172,1650+726*650/1172)).items(): print("  ",n,np.round(surx("fhahf",m,6.0 if n!="jante" else 2.2),2))
print("N961PG : porte droite (x=-6)")
for n,m in dict(av_bas=(4701,2435),av_haut=(4699,2349),ar_haut=(4120,2356),ar_bas=(4120,2443),jante=(4701,2680),porte_g_av=(4726,2420),porte_g_av_haut=(4724,2352)).items(): print("  ",n,np.round(surx("n961",m,-6.0 if "_g" not in n and n!="jante" else (6.0 if "_g" in n else -2.2)),2))
