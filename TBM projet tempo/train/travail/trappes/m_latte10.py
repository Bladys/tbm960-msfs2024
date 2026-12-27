# -*- coding: utf-8 -*-
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
Z=lambda P: T1("09_70ynwe",P)
print("DROITE, bord avant de la latte (points 09) -> (u, a) pour v apparent donne")
for p in [(167,453),(167,470),(169,485),(173,500),(178,520),(184,540),(190,555),(196,568)]:
    r=Z([p])[0]; print(p,"3l (%.1f;%.1f)"%tuple(r)," ".join("v%.3f:(%.2f;%.2f)"%(v,*ab(-1,np.array(r),v=v)) for v in (.20,.25,.30,.34)))
print("haut du bord avant : (198,446)",[("u%.2f"%u,np.round(ab(-1,np.array(Z([(198,446)])[0]),u=u),3)) for u in (.22,.25)],"pli (176,450)",[("u%.2f"%u,np.round(ab(-1,np.array(Z([(176,450)])[0]),u=u),3)) for u in (.26,.30)])
print("ligne claire du pli :"); 
for p in [(200,500),(212,525),(235,570),(262,615)]: print("  ",p,[("u%.2f"%u,np.round(ab(-1,np.array(Z([p])[0]),u=u),3)) for u in (.27,.30,.34)])
print("trou du tube (171.5,427)",np.round(ab(-1,np.array(Z([(171.5,427)])[0]),u=.115),3),"bords du trou x 157..186 y 411..444")
print("bout de la lame, bord arriere (160,480) (166,515) (172,555)",[np.round(ab(-1,np.array(Z([p])[0]),v=.17+.035),2) for p in [(160,480),(166,515),(172,555)]])
print("vis : (184,512) (215,562)",[[np.round(ab(-1,np.array(Z([p])[0]),v=v),2) for v in (.22,.25,.28)] for p in [(184,512),(215,562)]])
