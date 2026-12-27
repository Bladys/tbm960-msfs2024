W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/"
f=W+"src/pieces_fus_porte_pilote.py"; s=open(f,encoding="utf8",newline="").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('s = pas_s(pas=3.2, tol=.018, fin=.55); n = len(s); dc = d_tube(s)','s = pas_s(pas=4.0, tol=.025, fin=.6); n = len(s); dc = d_tube(s)')
r('s = pas_s(pas=3.2, tol=.018, fin=.55); h = ch(s); D0 = -.10 - 1.13 * h; k =','s = pas_s(pas=3.8, tol=.022, fin=.6); h = ch(s); D0 = -.10 - 1.13 * h; k =')
r('v = T.vis_fraisee(.44, "visserie", n=14); po2','v = T.vis_fraisee(.44, "visserie", n=13); po2')
r('tri=(4120, 4200, 1580)','tri=(4060, 4120, 1580)')
open(f,"w",encoding="utf8",newline="").write(s); compile(s,f,"exec"); print("ok")
