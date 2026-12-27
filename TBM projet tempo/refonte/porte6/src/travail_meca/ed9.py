f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_mecanisme.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b,n)
r('Q_TIGE[0], 11.75, 16, 15.7','Q_TIGE[0], 11.9, 16, 16.2'); r('l, 11.75, _poly(23, 20.0','l, 11.9, _poly(23, 20.4'); r('_poly(15.8, 15.5, 4.9, .7)','_poly(15.8, 16.0, 4.9, .7)')
r('.071, 12, "alu_brosse", .02)','.062, 12, "alu_brosse", .02)'); r('[(y, h, 3.0), (y + 3, .5, 5.5), (y - 3, .5, 5.5)]','[(y, h, 2.3), (y, h * .55, 2.6), (y + 2, .5, 4.5), (y - 2, .5, 4.5)]'); r('5.7 / MM, 1.2 / MM','5.7 / MM, 1.0 / MM')
r('max(H / 2 + 1.5, 11.0)','max(H / 2 + 1.5, 13.0)')
open(f,"w",encoding="utf-8").write(s)
f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_meca/passages.py"; s=open(f).read()
# pas plus fins, distances minimales
r('[.14+.52*x for x in(.05,.1,.15,.2,.25,.3,.35,.4,.45,.5,.6,.7,.8,.9,1)]','[round(.14+.52*x,3) for x in np.linspace(.03,1,28)]')
r('            if (np.minimum','''            if t in (0,.05,.1,.14) or .14<t<.45:
                a_,b_=(i,j) if P[i][1]!="FUSELAGE" else (j,i)
                if P[a_][1]!="FUSELAGE" and P[b_][1]=="FUSELAGE" and not P[a_][0].startswith("PP_CORDON") and not (np.minimum(B[a_][2],B[b_][2])<np.maximum(B[a_][1],B[b_][1])-.4).any():
                    C=B[a_][0]; m_=((C>B[b_][1]-.4)&(C<B[b_][2]+.4)).all(1); C=C[m_][::2]; arbre=ar(b_); d=min(((arbre.find_nearest(c,.6)[3] or 9)*25.4 for c in C.tolist()),default=99); k_=(P[a_][0],P[b_][0]); DM[k_]=min(DM.get(k_,(99,0)),(round(d,2),round(t,3)))
            if (np.minimum''')
s+='print("plus petites distances mobile / fixe (mm, t), sommets :"); [print("   %-20s %-20s %6.2f a t %.3f"%(*k,*v)) for k,v in sorted(DM.items(),key=lambda x:x[1])[:26]]\n'
open(f,"w").write(s)
