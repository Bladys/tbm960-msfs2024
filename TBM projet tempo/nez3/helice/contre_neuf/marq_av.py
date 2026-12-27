import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from vrillage_video_av import *
w=g0.x; f,rv,t=np.exp(w[0]),w[1:4],w[4:7]; Rb,ab=w[7:9]; b=np.radians(w[9]); np.save("cam_av.npy",w)
def surf(r,q):
    ex,inn=K.section(r,80); a=ex[0]; F=(ex[-1]+inn[-1])/2; c=np.hypot(*(F-a)); u=(F-a)/c; s=(ex-a)@u; o=np.argsort(s); return np.array([np.interp(q,s[o],ex[o,0]),np.interp(q,s[o],ex[o,1])]),c
def inv(P):
    X=C([P])[0]; best=None
    for r0,q0 in ((44,2),(35,3),(24,3),(16,3),(20,1)):
        s=least_squares(lambda k: proj(pts((surf(k[0],k[1])[0][None],np.zeros((0,2))),k[0],b,Rb,ab),f,rv,t)[0]-X,[r0,q0])
        if best is None or s.cost<best.cost: best=s
    r,q=best.x; return "R%.2f q%.2f (%.0f%%)%s"%(r,q,100*q/surf(r,max(q,0))[1],"" if best.cost<.1 else " res %.1f"%np.sqrt(2*best.cost))
u=lambda px: (180+(px[0]-121)/9,360+(px[1]-151)/9)
G={"bout du caoutchouc":[u((200,155)),u((330,150)),u((420,190))],"bord caoutchouc":[u((640,340)),u((840,520)),u((1021,740)),u((1230,910))],"zone epaisse":[u((860,640)),u((1021,770)),u((1201,930))],"film":[u((1130,691)),u((1310,871)),u((1430,1000))],
"metal bord interieur":[(71.7,140),(70.3,180),(72.3,200),(78.3,221.7),(100,260),(128.3,300),(156.7,331.7),(179.3,355)],"autocollant bouts":[(188.7,298),(248.7,350)],"autocollant cotes":[(228,313),(208,330)],
"argent/noir":[(72.7,148.3),(120,142.5),(165,137.3)],"noir/blanc":[(70.7,156),(120,153),(173.3,151.7)],"blanc/noir":[(70,165),(120,166),(186.7,170.7)]}
for k,v in G.items(): print("%-22s"%k," | ".join(inv(P) for P in v))
