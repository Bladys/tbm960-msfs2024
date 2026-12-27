import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from mes import *
G=lambda x,y:np.array([(1700+x*1.28/4)/2,(420+y*1.28/4)/2]); D=lambda x,y:np.array([(60+(x*1.28-1060)/3)/2,(440+y*1.28/3)/2])
O,_=rayon("3l95vt",(586,469)); print("camera H",O.round(2))
# calage local : translation de l'image qui amene l'axe de charniere modele sur l'axe vu
for c,F,axe in ((1,G,(525,170)),(-1,D,(985,205))):
    m=proj("3l95vt",ouvre(c,0,0,-45.05))[0]; s=m-F(*axe); print("cote",c,"axe photo",F(*axe).round(1),"modele",m.round(1),"decalage",s.round(1))
    pts=dict(G=dict(vis1=(415,510),vis2=(390,680),vis3=(345,890),tube=(300,610),latte_h=(235,700),latte_b=(340,720),plateau_h=(170,1165),plateau_1=(172,1500),plateau_2=(180,1800),pointe=(470,560),peau1=(530,600),peau2=(555,1200),peau3=(565,1800)),D=dict(vis1=(1110,435),vis2=(1178,558),vis3=(1240,680),tube=(1262,500),latte_g=(1250,570),latte_d=(1330,560),lame_fin_h=(1235,590),lame_fin_b=(1255,760),plateau_h=(1440,920),plateau_1=(1500,1200),plateau_2=(1525,1400),peau1=(1060,600),peau2=(1150,1100),peau3=(1200,1390)))["G" if c>0 else "D"]
    for n,p in pts.items():
        q=F(*p)+s; print("  %-11s"%n,"px",F(*p).round(1)," (u,v) a b=0.1",coupe_a("3l95vt",q,c,-45.15)," b=0.5",coupe_a("3l95vt",q,c,-45.55)," b=1.6",coupe_a("3l95vt",q,c,-46.63)," b=2.1",coupe_a("3l95vt",q,c,-47.15)," b=2.7",coupe_a("3l95vt",q,c,-47.71)," b=3.1",coupe_a("3l95vt",q,c,-48.15))
