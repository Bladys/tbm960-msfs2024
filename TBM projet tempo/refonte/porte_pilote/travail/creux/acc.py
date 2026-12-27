exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
try: P.trous_()
except Exception as e: print(e)
f_acc,f_bas=P.f_acc,P.f_bas
for a in (-138,-136.5,-134.9,-133,-131.5,-129.9,-128,-126):
    print("a",a,"x_fond %.2f"%P.x_fond(a))
    for x in np.arange(21.6,24.3,.3):
        y=np.arange(8,0,-.01); X=np.c_[np.full(len(y),x),y,np.full(len(y),a)]; A,B=f_acc(X)<0,f_bas(X)<0; ya=y[A.argmax()] if A.any() else None; yb=y[B.argmax()] if B.any() else None; print("   x %.1f  dessus acc %s  dessus bas %s %s"%(x,ya and round(ya,2),yb and round(yb,2),"<<" if ya and yb and abs(ya-yb)<.08 else ""))
