from haut import *
COIN = np.array([(48.2, -21.42, -124.98, 2.35), (49.0, -20.95, -125.55, 2.27), (49.9, -20.5, -126.0, 2.17), (50.7, -20.1, -126.4, 2.07), (51.5, -19.7, -126.75, 1.97), (52.2, -19.3, -127.1, 1.91), (52.9, -18.85, -127.48, 1.88), (53.6, -18.4, -127.76, 1.84), (54.2, -18.0, -127.82, 1.76), (54.8, -17.6, -127.62, 1.63), (55.4, -17.2, -127.27, 1.48),(56.1, -16.7, -126.85, 1.35), (56.8, -16.15, -126.37, 1.23)])
B = Boucle(contour("pare_brise_d"), [sP([KPB[0]])[0], sP([KPB[1]])[0], sP([(-15.3, 30.3, -127.0)])[0], sP([KPB[2]])[0], sP([KPB[3]])[0]], .3)
u=np.linspace(0,4,2001); q=B(u,0)
for s,x,a,d in COIN:
    P=np.array([-abs(x),a]); r=np.linalg.norm(q-P,axis=1); i=r.argmin(); v=P-q[i]; W=B.W; 
    # u fraction uniforme -> meme convention que table_u
    print("s %.1f  u=%.3f  e=%.2f d=%.2f"%(s,u[i],-r[i],d))
# bouts des levres le long du cote
print("coins contour", [B(np.array([k*1.0]),0)[0].round(2).tolist() for k in range(5)])
