import sys, json, math
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, cotes_train as K, peau_ventre as PV
np.set_printoptions(precision=3,suppress=True)
print("a   xch   y_ventre  y_peau(xch) y_peau(xch/2) y_peau(0) droite_ch  normale(xch)")
for a in (-45.05,-46,-48,-50,-55,-60,-65,-70,-75,-77,-78,-80,-80.7,-83,-85,-87.3,-91.8):
    x=K.x_charniere(a); q,d=K._charniere(1); k=(a-q[2])/d[2]; p=q+k*d
    print("%7.2f %.3f %.3f %.3f %.3f %.3f | %s | %s"%(a,x,K.y_ventre(a),PV.y_peau(x,a),PV.y_peau(x/2,a),PV.y_peau(0,a),p,PV.normale_peau(x,a)))
for c in (1,-1):
    print("c",c,"accroche",K.accroche(c),"ouverte",K._pt(K.m_porte(c,K.ouverture(c)),K.accroche(c)),"levier",K._bout(c,0),"L",K.L_BIELLE[c],"course",K.COURSE[c],"repos",K._REPOS[c])
print("course arbre",K.COURSE_ARBRE)
P=K.profil_came(25); print("profil came (y,a) rel. arbre"); 
for f,p in zip(np.linspace(92,108.5,25),P): r=p-np.array(K.ARBRE[1:]); print("%.2f sigma %.2f  dy %.3f da %.3f r %.3f ang %.1f"%(f,K.angle_arbre(f),*r,np.hypot(*r),math.degrees(math.atan2(r[1],-r[0]))))
print("avant 92 : galet en H")
for f in range(70,93,2): p=K.galet(f); r=p[1:]-np.array(K.ARBRE[1:]); print(f,"%.3f %.3f r %.3f"%(*r,np.hypot(*r)))
# etats portes
for k in (0,.02,.05,.1,.15,.2,.3): phi=K.angle_jambe(k); s=K.angle_arbre(phi); print("k",k,"phi %.2f sigma %.2f G %.2f D %.2f"%(phi,s,K.angle_porte(1,s),K.angle_porte(-1,s)))
