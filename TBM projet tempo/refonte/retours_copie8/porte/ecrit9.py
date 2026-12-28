f="refonte/porte6/src/pieces6_porte8.py"; t=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global t; assert t.count(a)==n,(t.count(a),a[:70]); t=t.replace(a,b)
# plan exact autour de la bague de la bouche d'air
r("return _smin(_smin(d1, d3, .42), (X - C) @ n, .85)","h = (X - C) @ n; ro = np.linalg.norm((X - C) - h[..., None] * n, axis=-1); w = _s(ro, 1.12, 1.62); return h * (1 - w) + _smin(_smin(d1, d3, .42), h, .85) * w")
# pied du S : il s'enfonce dans la paroi avant de finir
r("BORD_S = [(-124.15, 4.12), (-123.35, 4.26)","BORD_S = [(-124.35, 4.02), (-123.45, 4.20)")
open(f,"w",encoding="utf-8",newline="\n").write(t)
f="refonte/porte6/src/pieces6_porte.py"; t=open(f,encoding="utf-8").read()
r("P8().accoudoir()[0] + P8().trait_pied() + P8().coupe_basse()","P8().accoudoir()[0] + P8().coupe_basse()")
open(f,"w",encoding="utf-8",newline="\n").write(t)
f="refonte/porte6/src/pieces6_fente.py"; t=open(f,encoding="utf-8").read(); r("H_P, B0, B1, M_A, R_P, L_P = .45,","H_P, B0, B1, M_A, R_P, L_P = .10,"); open(f,"w",encoding="utf-8",newline="\n").write(t)
f="refonte/retours_copie8/porte/apercu_mod.py"; t=open(f,encoding="utf-8").read()
r('g=~np.isin(Ob,cache)&(mt[T]!="vitre")','g=~np.isin(Ob,cache)&~np.isin(mt[T],["vitre","couture"])')
r('h=max(i.height for i in I); o=','''if v=="bout": I=photo(w1,P1,(40,1780,340,2080),2.6)+[libre((6,8,-140),(22,3.2,-141),1.6)]
if v=="pied": I=[libre((8,10,-122),(23,4.2,-123.8),2.2),libre((9,6,-112),(22,4,-117.5),1.5)]
h=max(i.height for i in I); o=''')
open(f,"w",encoding="utf-8",newline="\n").write(t)
