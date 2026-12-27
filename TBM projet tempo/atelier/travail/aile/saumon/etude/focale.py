# pour plusieurs focales : camera ajustee sur les contours, puis poses libres du phare et du feu, profondeur sous la peau
import sys, io, contextlib
src=open(sys.argv[2]+"/pose6.py",encoding="utf-8").read(); src=src[:src.index("R0=Rphare(")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
an=np.linspace(-90,90,9); pts=np.array([(.885-.885*math.cos(rad(a)),.885*math.sin(rad(a)),h) for a in an for h in (0,.43)]+[inc_(s,z,.12) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,1.95) for z in (.54,-.54)]+[(1.45,z,1.95) for z in (.54,-.54)]+[(x_,z,2.33) for x_ in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)])
Bn=np.stack([[0,0,-1.0],[0,1.0,0],[1.0,0,0]],1); c0=c2.copy()
for ff in (1500,1800,2100,2400,2800,3200,3600,4200,5000):
    lf=math.log(ff)
    # depart : garder le centre de visee, avancer la camera
    R=Ro.from_rotvec(c0[:3]).as_matrix(); D0=(np.array([240.,3.8,-137.])-c0[3:6]); C1=np.array([240.,3.8,-137.])-D0*ff/math.exp(c0[6]); g=lambda p: res(np.r_[p,lf])[:-1]
    q=least_squares(g,np.r_[c0[:3],C1],loss="soft_l1",x_scale=np.array([.01,.01,.01,1,1,1]),max_nfev=300); c2=np.r_[q.x,lf]
    r=[dcourbe(FENp,proj(c2,F3,WN),True),dcourbe(JIp,proj(c2,C3,WN),True),dcourbe(JEp,proj(c2,C3,WN),True),dcourbe(boud,proj(c2,B3,WN))]; ef=[np.sqrt((a**2).mean()) for a in r]
    x,ep=ajuste(VPH,IPH,np.r_[238.2,3.93,-137.0,Ro.from_matrix(Rphare(rad(6),rad(-2.7),rad(6.7))).as_rotvec()]); Rp=Ro.from_rotvec(x[3:]).as_matrix(); n=Rp[:,2]; y,en=ajuste(LN,IN,np.r_[241.07,4.37,-138.65,Ro.from_matrix(Ro.from_euler("z",6.2,degrees=True).as_matrix()@Bn).as_rotvec()]); Rn=Ro.from_rotvec(y[3:]).as_matrix()
    print("f %d centre %s cout %.1f | fen %.1f ji %.1f je %.1f bou %.1f | phare %s lacet %.1f site %.1f marge %.2f eff %.1f | feu %s Z %s X %s marge %.2f eff %.1f"%(ff,np.round(c2[3:6],1),2*q.cost,*ef,np.round(x[:3],2),math.degrees(math.atan2(-n[0],n[2])),math.degrees(math.asin(n[1])),prof(coins@Rp.T+x[:3]).max(),np.sqrt((ep**2).mean()),np.round(y[:3],2),np.round(Rn[:,2],2),np.round(Rn[:,0],2),prof(pts@Rn.T+y[:3]).max(),np.sqrt((en**2).mean())))
