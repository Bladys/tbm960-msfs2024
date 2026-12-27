"""Side profile, to scale, of the three split flap fairings at UP / TAKE-OFF / LANDING in aircraft axes, from N700EL (TO), N883CA (LDG) and the UP gap read on N850BL / D-FHMS.  1.5 px = 1 mm"""
import sys; sys.dont_write_bytecode=True
O_='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/'; sys.path.insert(0,O_+'outils/')
import io,contextlib,numpy as np
with contextlib.redirect_stdout(io.StringIO()): import axe_trois_positions as X
from PIL import Image, ImageDraw, ImageFont
D=X.D; N=X.N; A=X.A; L=D.L; Rm=X.Rm; S=1.5e3; a0,a1=5.08,6.30; z1,z0=.10,-.43
f=ImageFont.truetype('arial.ttf',20); g_=ImageFont.truetype('arial.ttf',15); W=int((a1-a0)*S)+170; H=int((z1-z0)*S); im=Image.new('RGB',(W,3*H+70),'white'); d=ImageDraw.Draw(im)
d.text((12,8),'TBM flap fairings, side profile at 1.5 px = 1 mm, nose to the LEFT.  grey = fixed half on the wing, green = moving half UP, orange = TAKE-OFF 10 deg, red = LANDING 34 deg',fill=0,font=f)
d.text((12,36),'points : circles read on N700EL (TBM 700, TO), squares on N883CA (TBM 850, LDG) ; lines = one rigid shape turned about the cross ; error +-15 mm ; same wing and fairings on the 960',fill=(90,90,90),font=f)
C={'OUTER':(5.435,-.239),'MIDDLE':(5.573,-.313),'ROOT':(5.681,-.371)}; ref={'OUTER':5.421,'MIDDLE':5.548,'ROOT':5.690}
FIX={'OUTER':[(5.421,-.020),(5.146,-.034),(5.285,-.080),(5.421,-.098)],'MIDDLE':[(5.546,-.029),(5.243,-.041),(5.451,-.101),(5.550,-.113)],'ROOT':[(5.690,-.035),(5.313,-.068),(5.541,-.114),(5.690,-.124)]}
SF={'OUTER':[],'MIDDLE':[(5.341,-.043),(5.447,-.038)],'ROOT':[(5.444,-.044),(5.541,-.040)]}
P0={}
for i,k in enumerate(('OUTER','MIDDLE','ROOT')):
    y=D.RT[k][0]; oy=70+i*H; pt=lambda q:(60+(q[0]-a0)*S,oy+(z1-q[1])*S); c=np.array(C[k]); te=A.TE(y); s=A.section(y,6.5,2.0,0.); O0,zt0=N.axe(y,0.)
    for a in np.arange(5.1,6.31,.05): p=pt((a,0)); d.line((p[0],oy,p[0],oy+H),fill=(236,236,236)); 
    for a in np.arange(5.1,6.31,.1): p=pt((a,0)); d.text((p[0]-16,oy+H-38),'%.1f'%a,fill=(120,120,120),font=g_); d.text((p[0]-22,oy+H-20),'a %.0f'%(43.25-a/.0254),fill=(60,90,200),font=g_)
    d.line((0,oy,W,oy),fill=0); p=pt((a0,0)); d.line((60,p[1],W,p[1]),fill=(200,200,255)); d.text((62,p[1]-18),'height of the stowed trailing edge',fill=(120,120,220),font=g_)
    # rows : UP position of every point of the moving half , in (arm , z-zTE) , from both pictures
    s_=[ (n,uv) for n,uv in dict(L.T[k][1])['aft']]; TT=None
    fT=[N.plan(D.pT,u,y+.05) for u in D.RT[k][1]]; aT=np.mean([q[0] for q in fT]); sl=s[1]; o=np.argsort(sl[0]); zT=fT[0][1]-np.interp(fT[0][0],sl[0][o],sl[1][o]); 
    if D.RL[k][0] is not None: fL=[D.planL(D.pL,u,-y) for u in D.RL[k][0]]; aL=np.mean([q[0] for q in fL]); zL=fL[0][1]-np.interp(fL[0][0],sl[0][o],sl[1][o]); P0[k]=(aT-aL,zL)
    else: aL=aT-np.mean([v[0] for v in P0.values()]); zL=np.mean([v[1] for v in P0.values()])
    nT={'OUTER':[('front edge top',(2413,2107)),('front edge low',(2421,2141)),('rear low corner',(2310,2160)),('rear tip',(2288,2134))],'MIDDLE':[('front edge top',(2309.5,2186.5)),('front edge low',(2315,2225)),('rear low corner',(2186,2245)),('rear tip',(2162,2215))],'ROOT':[('front edge top',(2210.5,2262)),('front edge low',(2218,2295)),('rear low corner',(2084,2317)),('rear tip',(2059,2289))]}[k]
    T={n:N.plan(D.pT,u,y+.05)-[aT-ref[k],zt0+zT] for n,u in nT}; G={n:D.planL(D.pL,u,-y)-[aL-ref[k],zt0+zL] for n,u in s_}
    U={}
    for n in ('front edge top','front edge low','rear low corner','rear tip'):
        u=[c+(T[n]-c)@Rm(-10.).T,c+(G[n]-c)@Rm(-34.).T]; U[n]=np.mean(u,0); print('%-7s %-16s UP from TO arm %.3f z %.3f | from LDG arm %.3f z %.3f | mean arm %.3f (a %.1f) z-zTE %.3f'%(k,n,*u[0],*u[1],U[n][0],43.25-U[n][0]/.0254,U[n][1]))
    for ang,col,nm in ((0,(0,140,60),'UP'),(10,(240,140,0),'TO'),(34,(210,20,20),'LDG')):
        poly=[c+(U[n]-c)@Rm(ang).T for n in ('front edge top','front edge low','rear low corner','rear tip')]; q=[pt(v) for v in poly]; d.line(q+[q[0]],fill=col,width=3)
        t=c+(np.array([te,0.])-c)@Rm(ang).T; p=pt(t); d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=col); d.text((p[0]+8,p[1]-10),'TE %s %.3f / %.3f'%(nm,t[0],t[1]),fill=col,font=g_); print('      TE %s arm %.3f (a %.1f) z %.3f'%(nm,t[0],43.25-t[0]/.0254,t[1]))
        lo=[(a,np.interp(a,sl[0][o],sl[1][o])-zt0) for a in np.linspace(ref[k]+.02,te,20)]; d.line([pt(c+(np.array(v)-c)@Rm(ang).T) for v in lo],fill=col,width=1)
    for n,v in T.items(): p=pt(v); d.ellipse((p[0]-6,p[1]-6,p[0]+6,p[1]+6),outline=(200,110,0),width=2)
    for n,v in G.items(): p=pt(v); d.rectangle((p[0]-5,p[1]-5,p[0]+5,p[1]+5),outline=(160,0,0),width=2)
    q=[pt(v) for v in FIX[k]]; d.polygon(q,outline=(90,90,90)); d.line(q+[q[0]],fill=(90,90,90),width=4); [d.ellipse((pt(v)[0]-6,pt(v)[1]-6,pt(v)[0]+6,pt(v)[1]+6),fill=(90,90,90)) for v in SF[k]]
    lo=[(a,np.interp(a,sl[0][o],sl[1][o])-zt0) for a in np.linspace(a0,ref[k],20)]; d.line([pt(v) for v in lo],fill=(90,90,90),width=1)
    p=pt(c); d.line((p[0]-14,p[1],p[0]+14,p[1]),fill=0,width=3); d.line((p[0],p[1]-14,p[0],p[1]+14),fill=0,width=3); d.text((p[0]+18,p[1]-10),'axis %.3f (a %.1f) , %.3f m below TE level'%(c[0],43.25-c[0]/.0254,-c[1]),fill=0,font=f)
    e=(5.7339-.0630*y,-.217*A.c(y)); p=pt(e); d.line((p[0]-9,p[1]-9,p[0]+9,p[1]+9),fill=(120,0,160),width=2); d.line((p[0]-9,p[1]+9,p[0]+9,p[1]-9),fill=(120,0,160),width=2); d.text((p[0]-330,p[1]-6),'axis found by the dimensions agent',fill=(120,0,160),font=g_)
    if k=='OUTER':
        h=L.T[k][1]['rail']; 
        for (n,u),r in zip(h,(.025,.0055)): v=D.planL(D.pL,u,-y)-[aL-ref[k],zt0+zL]; p=pt(v); d.ellipse((p[0]-r*S,p[1]-r*S,p[0]+r*S,p[1]+r*S),outline=(0,120,200),width=2); print('      rail',n,np.round(v,3),'a %.1f'%(43.25-v[0]/.0254))
    d.text((W-380,oy+10),'%s fairing  |Y| %.2f m  x %.1f in'%(k,y,y/.0254),fill=0,font=f)
im.save(O_+'profils_carenages_volet_UP_TO_LDG_axes_avion.png'); print(im.size)
