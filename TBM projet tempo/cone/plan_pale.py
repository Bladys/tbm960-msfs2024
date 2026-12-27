import numpy as np, sys, json
exec(open(sys.argv[1]+"/decoupe.py").read().split('print("a depuis')[0].replace("sys.argv[1]","sys.argv[1]"))
c25=[np.array(x) for x in json.load(open(sys.argv[2]+"/contour_25.json"))]
def cm(chs):
    P=np.concatenate([c25[i] for i in chs]); st=(488.8-P[:,1])/8.795; x=(P[:,0]-141.75)/8.795; o=np.argsort(st); return st[o],x[o]
stA,xA=cm([0,35,43,1]); stF,xF=cm([42,62])
print("contour Hartzell (station, r=st+2.5, BA, BF, largeur, milieu)")
for s in (3,4,5,5.5,6,6.5,7,7.5,8,9,10,12,14,17,20,24,28,32,36,40,42,43):
    a=np.interp(s,stA,xA); f=np.interp(s,stF,xF); print("  st %5.1f r %5.1f  BA %5.2f BF %5.2f  c %5.2f"%(s,s+2.5,a,f,a-f))
def surplan(px,cam,th):
    C,d=rayon(px,cam); et=np.array([0,-np.sin(th),np.cos(th)]); k=-(C@et)/(d@et); X=C+k*d; return X[0]*Rb, (X[1]*np.cos(th)+X[2]*np.sin(th))*Rb
C_=lambda P:(151.35+0.6*P[0],56.76+0.6*P[1])
BA=[(60.7,136.7),(58.7,160),(58.3,180),(60.7,200),(66,220),(73.3,240),(84.3,260),(98.3,280),(114,300),(130,320),(148.3,340),(175,360),(193,380),(211.7,401.7),(231.7,420),(253.3,441.7),(273.3,461.7),(336.7,521.7),(360,545),(380,568),(401,599)]
BF=[(164,136.7),(173.3,151.7),(185.7,170),(203.3,196.7),(220,223.3),(240,256.7),(260,291.7),(280,325),(300,356.7),(320,388.3),(340,416.7),(360,445),(380,476.7),(400,508.3),(420,541.7),(433,556.7),(446.7,571.7)]
th=PH+np.deg2rad(144)
for nom,L_ in (("BA",BA),("BF",BF)):
    print(nom,[tuple(np.round(surplan(C_(P),'v47',th),2)) for P in L_])
print("bandes : saumon/noir",[tuple(np.round(surplan(C_(P),'v47',th),2)) for P in ((73,148),(164,137))]," noir/blanc",[tuple(np.round(surplan(C_(P),'v47',th),2)) for P in ((71,157),(173,152))]," blanc/noir",[tuple(np.round(surplan(C_(P),'v47',th),2)) for P in ((71,165),(186,171))])
print("autocollant: haut-BA, bas-BF, centre",[tuple(np.round(surplan(C_(P),'v47',th),2)) for P in ((190,298),(247,350),(218,324),(202,331),(235,316))])
print("fin bouclier",np.round(surplan(C_((178.3,358.3)),'v47',th),2)," degivreur coin",np.round(surplan(C_((213,361)),'v47',th),2),np.round(surplan(C_((240,388)),'v47',th),2),np.round(surplan(C_((300,443)),'v47',th),2))
print("bouclier interieur",[tuple(np.round(surplan(C_(P),'v47',th),2)) for P in ((75,120),(71.7,140),(70.3,180),(72.3,200),(78.3,221.7),(100,260),(128.3,300),(156.7,331.7),(179.3,355))])
# pales haut / droite dans 1144 : silhouettes pres du pied, plan meridien
print("pale haute 1144 (plan meridien) gauche/droite:",[tuple(np.round(surplan(P,'v44',PH+np.deg2rad(72)),2)) for P in ((500,140),(545,140),(505,100),(546,100),(512,50),(549,50))])
