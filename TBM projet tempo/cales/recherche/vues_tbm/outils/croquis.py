"""croquis cote des cales vues sous F-HAHF / N2PD + silhouettes des autres types (Pillow)"""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
K=2; W,H=2800,2150
im=Image.new("RGB",(W*K,H*K),(250,250,247)); d=ImageDraw.Draw(im)
ROUGE=(170,20,20)
def F(t,b=False): return ImageFont.truetype("C:/Windows/Fonts/"+("arialbd.ttf" if b else "arial.ttf"),int(t*K))
def T(x,y,s,t=20,c=(20,20,20),b=False,a="la",fond=None):
    if fond:
        q=d.textbbox((x*K,y*K),s,font=F(t,b),anchor=a); d.rectangle([q[0]-6,q[1]-4,q[2]+6,q[3]+4],fill=fond)
    d.text((x*K,y*K),s,font=F(t,b),fill=c,anchor=a)
def L(P,c=(20,20,20),w=2,ferme=False):
    P=[(float(x)*K,float(y)*K) for x,y in P]; P=P+[P[0]] if ferme else P; d.line(P,fill=c,width=max(1,int(w*K)),joint="curve")
def G(P,f,c=(20,20,20),w=2):
    P=[(float(x)*K,float(y)*K) for x,y in P]; d.polygon(P,fill=f)
    if w: d.line(P+[P[0]],fill=c,width=int(w*K),joint="curve")
def fl(p,q,s,t=19,dec=(0,0),c=ROUGE,a="mm",ext=()):
    p=np.array(p,float); q=np.array(q,float)
    for a_,b_ in ext: L([a_,b_],(200,130,130),1)
    L([p,q],c,1.5); u=(q-p)/max(np.linalg.norm(q-p),1e-6); n=np.array([-u[1],u[0]])
    for o,s_ in ((p,1),(q,-1)): G([o,o+s_*u*11+n*4,o+s_*u*11-n*4],c,c,0)
    m=(p+q)/2+np.array(dec); T(m[0],m[1],s,t,c,True,a,fond=(250,250,247))
def cadre(x,y,w,h,t): L([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],(150,150,150),1.5,True); T(x+14,y+10,t,24,(20,20,20),True)
def contour(b,ang,r,canal,ncote,pas,prof=3.0,ds=0.35):
    """section : triangle isocele de base b (vive), pente ang, coins arrondis r ; canal de bande en creux de prof, ncote nervures de chaque cote"""
    A=np.array([[0,0],[b,0],[b/2,b/2*np.tan(ang)]]); an=[ang,ang,np.pi-2*ang]; P=[]
    for i in range(3):
        p,q=A[i],A[(i+1)%3]; u=(q-p)/np.linalg.norm(q-p); nx=np.array([u[1],-u[0]]); la=r/np.tan(an[i]/2); lb=r/np.tan(an[(i+1)%3]/2); D=np.linalg.norm(q-p); f=D-la-lb; arc=r*(np.pi-an[(i+1)%3]); arc0=r*(np.pi-an[i]); mid=f/2
        for v in np.arange(-arc0/2,f+arc/2,ds):
            if v<0: th=v/r; c=p+u*la-nx*r; m=np.array([nx[0]*np.cos(th)-nx[1]*np.sin(th),nx[0]*np.sin(th)+nx[1]*np.cos(th)]); X=c+m*r; N=m
            elif v<=f: X=p+u*(la+v); N=nx
            else: th=(v-f)/r; c=q-u*lb-nx*r; m=np.array([nx[0]*np.cos(th)-nx[1]*np.sin(th),nx[0]*np.sin(th)+nx[1]*np.cos(th)]); X=c+m*r; N=m
            z=abs(v-mid)-canal/2
            if z<0: e=prof
            elif z<ncote*pas: e=prof*(1-abs(np.sin(np.pi*z/pas))**0.75)
            else: e=prof*(1-abs(np.sin(np.pi*min((z-ncote*pas)/pas,0.5)))**0.75)
            P.append(X-N*e)
    return np.array(P)
S,r,ANG=198.,22.,np.radians(60.); P=contour(S,ANG,r,35,5,12.4); PL=contour(S,ANG,r,0,0,1)
print("grande : largeur %.1f hauteur %.1f"%(np.ptp(PL[:,0]),np.ptp(PL[:,1])))
b2,r2,A2=176.,20.,np.radians(62.5); Q=contour(b2,A2,r2,34,5,11.9); QL=contour(b2,A2,r2,0,0,1); print("petite : largeur %.1f hauteur %.1f"%(np.ptp(QL[:,0]),np.ptp(QL[:,1])))
T(30,16,"Wheel chocks really seen under TBM aircraft. Reference: F-HAHF (TBM 960), EBACE Geneva, 23 May 2023, photos EB237554 and EB237651",26,b=True)
T(30,54,"All figures in mm. Own measurements on photos: solved cameras, main tyre 17.6 in as the scale, overall scale error +-4 %. Plate boss, rib count, white strip tip and handle size: same block family under N2PD (EBACE 2018).",19,(70,70,70))
# ---------- A
cadre(30,95,1200,965,"A. End view, LARGER size (left wheel of F-HAHF)")
s=3.75; ox,oy=300,865; X=lambda p:(ox+p[0]*s,oy-(p[1])*s); sin,cos=np.sin(ANG),np.cos(ANG)
L([(110,oy),(1190,oy)],(90,90,90),2.5); G([X(p) for p in P],(52,51,50),(10,10,10),2)
tri=[X((0,0)),X((S,0)),X((S/2,S*sin))]; L(tri,(150,150,200),1,True)
u=np.array([cos,sin]); n=np.array([-u[1],u[0]])
for sg in (0,1):
    a,b=S/2-13,S/2+13; q=[u*a-n*3,u*b-n*3,u*b-n*1.8,u*a-n*1.8]; q=[np.array([S-x,y]) for x,y in q] if sg else q; G([X(p) for p in q],(245,190,0),(200,140,0),3)
cx,cy=S/2,57
def cerc(c,R,f_,w=2,col=(10,10,10)): G([X((c[0]+R*np.cos(a),c[1]+R*np.sin(a))) for a in np.linspace(0,2*np.pi,90)],f_,col,w)
cerc((cx,cy),29.5,(176,178,180)); cerc((cx,cy),14.5,(200,202,204),1.5)
x0,x1=X((PL[:,0].min(),0))[0],X((PL[:,0].max(),0))[0]
fl((x0,oy+44),(x1,oy+44),"165 +-6  (widest point, ~20 above ground)",20,(0,20),ext=[((x0,oy-75),(x0,oy+52)),((x1,oy-75),(x1,oy+52))])
fl((tri[0][0],oy+104),(tri[1][0],oy+104),"sharp triangle side 198 +-8 (construction only)",18,(0,20),(90,90,150),ext=[(tri[0],(tri[0][0],oy+110)),(tri[1],(tri[1][0],oy+110))])
yt=X((0,PL[:,1].max()))[1]; xt=95; fl((xt,oy),(xt,yt),"152 +-5",20,(0,0),ext=[((xt-8,yt),(X((S/2,0))[0],yt))])
xd=tri[0][0]-28; fl((xd,oy),(xd,X((0,cy))[1]),"57 +-6",18,(-2,-126),ext=[(X((cx,cy)),(xd-8,X((0,cy))[1]))])
xe=tri[1][0]+45; ye=X((0,S/2*sin))[1]; fl((xe,oy),(xe,ye),"86 +-4",18,(0,-40),ext=[(X((S-S/2*cos,S/2*sin)),(xe+8,ye))])
T(X((cx,cy))[0],X((0,cy-36))[1],"end plate dia. 58-61, boss 28",18,(255,235,150),True,"mm")
T(820,205,"strip 25-27 wide, stuck in a flat channel",18,(140,90,0),True); T(820,228,"33-36 wide, ~3 (+-1) below the rib crests",18,(140,90,0),True); L([(905,254),X((S-S/2*cos-2,S/2*sin+3))],(200,140,0),1.5)
T(930,290,"slope 60.6 deg (+-1.5)",18,b=True)
T(60,140,"rounded crown, no flat; smooth",18,b=True); T(60,163,"on ~10-20, then ribs",18,b=True); L([(335,155),X((S/2-5,150))],(20,20,20),1.5)
T(60,203,"5 ribs each side of the strip,",18,b=True); T(60,226,"pitch 12.5-13.5 (+-1), depth ~3",18,b=True); T(60,249,"(+-1); rounded, symmetrical:",18,b=True); T(60,272,"on a 60 deg face they look like steps",18,b=True); L([(385,284),X((67,113))],(20,20,20),1.5)
T(1000,oy-160,"corner radius",18,b=True); T(1000,oy-137,"~22 (+-4)",18,b=True); L([(998,oy-125),X((S-13,12))],(20,20,20),1.5)
# ---------- B
cadre(1250,95,1520,600,"B. View along the aircraft axis: sloping face with the strip, and the handle")
s=2.25; ox,oy=1345,575; X=lambda p:(ox+p[0]*s,oy-p[1]*s); hh=151
L([(1270,oy),(2420,oy)],(90,90,90),2.5)
G([X((0,1.5)),X((1.5,0)),X((298.5,0)),X((300,1.5)),X((300,hh-1.5)),X((298.5,hh)),X((1.5,hh)),X((0,hh-1.5))],(52,51,50))
for k in range(5):
    for sg in (-1,1):
        a=(S/2+sg*(17.5+12.4*(k if sg>0 else k)))*sin
        if 4<a<hh-4: L([X((1,a)),X((299,a))],(18,18,18),2.2); L([X((1,a+1.7)),X((299,a+1.7))],(95,95,95),1)
za,zb=(S/2-13)*sin,(S/2+13)*sin; zm=(za+zb)/2
G([X((3,za)),X((297,za)),X((297,zb)),X((3,zb))],(245,190,0),(200,140,0),1); G([X((3,za)),X((20,za)),X((26,zm)),X((20,zb)),X((3,zb))],(238,238,238),(170,170,170),1)
M=(176,178,180); G([X((-5,cy-29.5)),X((0,cy-29.5)),X((0,cy+29.5)),X((-5,cy+29.5))],M); G([X((-9,cy-14.5)),X((-5,cy-14.5)),X((-5,cy+14.5)),X((-9,cy+14.5))],(200,202,204)); G([X((300,cy-29.5)),X((305,cy-29.5)),X((305,cy+29.5)),X((300,cy+29.5))],M)
def ovale(Rm):
    c=305+37; hL=26; a=np.linspace(0,np.pi,40); return [X(p) for p in [(c+Rm*np.cos(t),cy+4+hL+Rm*np.sin(t)) for t in a]+[(c-Rm*np.cos(t),cy+4-hL-Rm*np.sin(t)) for t in a]]
G(ovale(37),M); G(ovale(25),(250,250,247))
fl((X((0,0))[0],oy+36),(X((300,0))[0],oy+36),"300  (measured 294 to 316)",20,(0,20),ext=[(X((0,0)),(X((0,0))[0],oy+44)),(X((300,0)),(X((300,0))[0],oy+44))])
xa,xb=X((305,0))[0],X((379,0))[0]; yy=X((0,151))[1]; fl((xa,yy),(xb,yy),"74-77",19,(0,-17),ext=[((xa,X((0,cy+20))[1]),(xa,yy-6)),((xb,X((0,cy))[1]),(xb,yy-6))])
xg=xb+30; fl((xg,X((0,cy+4-63))[1]),(xg,X((0,cy+4+63))[1]),"126-127",19,(8,0),ext=[(X((342,cy+67)),(xg+6,X((0,cy+67))[1])),(X((342,cy-59)),(xg+6,X((0,cy-59))[1]))])
for i,z in enumerate(["Steel handle, galvanised, 12 round bar:","oblong ring welded on edge to the","plate; its plane contains the rod axis,","so it sticks out of the end. Any angle:","vertical (F-HAHF right fwd), tilted","16-20 deg (right aft), 45 deg or flat","(N2PD, F-HEGM). Handle inboard on","F-HAHF mains, plain plate outboard."]): T(2425,205+i*24,z,18,b=(i==0))
T(1275,143,"white tip 13-25 long at one end of the strip (N2PD, F-HEGM 2019; not resolved on F-HAHF)",17,(70,70,70)); L([(1390,166),X((10,zb-4))],(140,140,140),1.2)
T(1275,662,"Strip full length of the block (294 on N2PD, 276 visible on F-HAHF). Yellow on F-HAHF; yellow or red on N2PD (one face bare); red on F-HEGM 2019. One strip per sloping face. Ends cut square.",17,(70,70,70))
# ---------- C
cadre(1250,715,1520,700,"C. Position against the main tyre (side view of the LEFT wheel, true to scale)")
s=1.3; ox,oy=2060,1318; X=lambda p:(ox+p[0]*s,oy-p[1]*s); R=223.5; hc=190.5
t=np.linspace(0,2*np.pi,400); q=np.c_[R*np.cos(t),hc+R*np.sin(t)]; q[:,1]=np.maximum(q[:,1],0); G([X(p) for p in q],(70,68,66)); cerc((0,hc),112,(205,205,200),1.5); cerc((0,hc),30,(120,120,118),1.5)
L([(1270,oy),(2755,oy)],(90,90,90),2.5); P0=P-np.array([S/2,0])
for xc in (-249,274):
    G([X((p[0]+xc,p[1])) for p in P0],(40,39,38),(0,0,0),1.5); cerc((xc,cy),29.5,M,1.5)
    for sg in (-1,1): a=np.array([-S/2,0])+u*86-n*2; b=np.array([-S/2,0])+u*112-n*2; L([X((xc+sg*a[0],a[1])),X((xc+sg*b[0],b[1]))],(245,190,0),4.5)
fl((X((-249,0))[0],oy+34),(ox,oy+34),"249 (+-8)",18,(0,19),ext=[(X((-249,cy)),(X((-249,0))[0],oy+42)),((ox,X((0,hc))[1]),(ox,oy+42))]); fl((ox,oy+34),(X((274,0))[0],oy+34),"274 (+-8)",18,(0,19),ext=[(X((274,cy)),(X((274,0))[0],oy+42))])
fl((2600,oy),(2600,X((0,hc))[1]),"hub 190",18,(0,40),ext=[((ox,X((0,hc))[1]),(2608,X((0,hc))[1]))]); fl((2700,oy),(2700,X((0,hc+R))[1]),"414",18,(0,0),ext=[((ox,X((0,hc+R))[1]),(2708,X((0,hc+R))[1]))])
for i,z in enumerate(["Right wheel: 239 ahead,","240-246 behind.","Forward left and both right","blocks touch the tyre; aft","left gap ~20 (+-8).","Contact ~79 above ground,","on the strip. Axis parallel to","the axle (0-3 deg). Right ones","centred on the tyre, left ones","shifted 45 (fwd) and 107 (aft)","inboard (+-15).","4 loose blocks: no rope,","no bar. Nose wheel of F-HAHF","not chocked (N2PD: 6 blocks,","nose included)."]): T(1272,762+i*24,z,17.5,b=True)
T(X((-249,0))[0],X((0,190))[1],"<- nose",18,(70,70,70),a="mm"); T(2360,800,"tyre 17.6 in = 447 free dia.",18,b=True)
# ---------- D
cadre(30,1080,1200,1040,"D. SMALLER size of the same family; E. other types (all at one scale)")
s=1.15
def pose(ox,oy,pts,f_,c=(20,20,20)): G([(ox+x*s,oy-y*s) for x,y in pts],f_,c,1.5)
ox,oy=65,1345; pose(ox-12,oy,Q,(52,51,50)); w=b2; G([(ox-12+(w/2+39*np.cos(a))*s,oy-(54+39*np.sin(a))*s) for a in np.linspace(0,6.3,60)],(190,192,194),(20,20,20),1.5); L([(45,oy),(300,oy)],(90,90,90),2)
for i,(z,bb) in enumerate([("150 +-5 wide x 144 +-4 high, slope ~62.5 deg, PLAIN plate dia. 77-80,",True),("plate centre 54 above ground, rib pitch 12.2, strip 23-26 wide centred 81-85 high,",False),("5 ribs each side of the strip (construction: base 176 sharp, corner radius 20).",False),("Seen: right forward block of F-HAHF (140-149 x 137-151, plate 77-80); aft nose block",False),("of N2PD (best close-up). Larger size there: 151-160 high, plate 61, boss 28.",False),("Both sizes are mixed under one aircraft: most likely equipment of the Geneva show or handler",False),("(same blocks under other aircraft in the 2019 photo EB190162), not of Daher.",False)]): T(285,1130+i*26,z,18,b=bb)
def ligne(y): L([(45,y),(1215,y)],(215,215,215),1.2)
ligne(1368); y=1548; L([(45,y),(1215,y)],(90,90,90),2)
pose(70,y,[(0,0),(107,0),(107,69),(85,91),(22,91),(0,69)],(232,190,40)); T(70,y+8,"107 x 91",17,ROUGE,True); T(70,1380,"N4MD (TBM 960), Stuart 2024: yellow painted timber (4x4),",17,b=True); T(70,1402,"2 bevelled top edges, black stencil, yellow rope through a hole",17)
pose(250,y,[(0,0),(324,0),(324,91),(0,91)],(232,190,40)); L([(250,y-69*s),(250+324*s,y-69*s)],(120,95,10),1.2); T(250,y+8,"324 long at the nose, 468 at the mains (+-10 %)",17,ROUGE,True)
pose(800,y,[(0,0),(140,0),(132,60),(8,60)],(150,150,150)); T(790,1380,"OE-EMH, Aubenas 2024: low grey block,",17,b=True); T(790,1402,"white wing logo, yellow-green rope; nose only",17); T(790,y+8,"base ~140, top ~125, height ~60 (+-15 %)",17,ROUGE,True)
ligne(1592); y=1862; L([(45,y),(1215,y)],(90,90,90),2)
pose(70,y,[(0,0),(396,0),(216,184),(180,184)],(45,45,48)); T(290,y-85,"TBM",30,(235,235,235),True,"mm"); T(335,y-48,"960",26,(200,30,30),True,"mm"); T(70,1602,"N330KT, N960DH: Daher show wedge, matt black,",17,b=True); T(70,1624,"'TBM' white, '960' red",17,b=True); T(70,y+8,"base 391-402, height 181-186, flat top ~35, length 334-349 (+-4 %)",17,ROUGE,True)
for x in (660,945): pose(x,y,[(0,0),(165,0),(118,121),(47,121)],(40,40,40))
L([(745,y-12),(1050,y-12)],(214,180,40),7)
for x in np.arange(750,1046,14): L([(x,y-15),(x+6,y-9)],(30,30,30),2)
T(650,1602,"D-FOXX, N960SA (TBM 960): black rubber pair joined by a",17,b=True); T(650,1624,"yellow / black twisted rope lying on the ground on the",17,b=True); T(650,1646,"outboard side; orange-yellow or pale strip",17,b=True); T(650,y+8,"height ~121-130 (+-15); set 604 (nose), 660 (main) overall",17,ROUGE,True)
ligne(1905)
for i,z in enumerate(["Also seen, rough only (1024 px photos): OE-EMH 2026 large worn smooth black wedges, light-blue rope through the ends;","HB-KJT tan / ochre triangular blocks with a black hole (nose), black rubber with whitish rope (mains);","N96RN, N940DD, N940PK, N930SA (Gloucestershire): small yellow metal angles, inverted V, ~80-92 wide x 53-64 high (+-15),","light-blue rope; N910RW same shape, white; OK-PEL low yellow block at one wheel; C-GNKW, N27RJ low black blocks;","D-FEAG black with orange strip and round bright end plates (nose);","2-TBMI (TBM 910, UK): red triangular prisms, white label, whitish rope through them, ~200 long x 110 x 80-95 (+-15 %);","TBM 700 of the French Air Force: red hollow truncated triangles, ~180 base x 150 high, hole ~60 (+-15 %), red / white cord.","TBM 960 and TBM 930 PIM: no dimension and no part number of chocks (chock all wheels to tie down, remove before taxi)."]): T(45,1916+i*24.5,z,17)
# ---------- F
cadre(1250,1435,1520,685,"F. Colours read on the photos (sRGB) and construction rule")
for i,(c,z) in enumerate([("#100E0D","rubber in the shade of the wing, all photos (same as the tyre); catalogue picture in the sun #28271F"),("#6B502B","yellow strip of F-HAHF in the shade of the wing"),("#B67E00","yellow strip of N2PD in better light; catalogue picture #FBB401"),("#6D0711","red strip of N2PD in the shade"),("#45464D","galvanised plates in the shade (#1E2831 to #45464D): dull zinc, no paint")]):
    G([(1275,1482+i*44),(1355,1482+i*44),(1355,1516+i*44),(1275,1516+i*44)],c); T(1370,1488+i*44,c+"   "+z,19)
for i,z in enumerate(["Larger size: equilateral triangle, sharp side 198, corners rounded R 22 -> 165.8 wide x 149.5 high (measured 165 +-6 x 152 +-5).","Around the section: 3 x (channel 35 + 2 x 5 ribs of 12.4 + smooth crown ~9) = 3 x 168.","Ground face: notches 12-13 apart and a ~24 wide yellowish band show under one N2PD block: probably ribs + strip there too.","Smaller size: base 176 sharp, slopes 62.5 deg, corners R 20 -> 150 wide x 145.8 high.","Rod on the centroid: 57 above ground by geometry, 50 to 65 measured.","Steel parts as on Tarmac Equipements OPCEC30: rod through the block, plate + ring welded at one end, plate screwed on at the other.","The maker of the Geneva blocks is not identified; the present catalogue block (300 x 155 x 130) has 3 ribs each side, not 5.","Contact (tyre R 223.5, hub at 190.5): the face just touches when plate centre to hub = 247 (larger) or 241 (smaller)."]): T(1272,1712+i*30,z,18.5)
for i,z in enumerate(["Sources: Wikimedia Commons EB237554, EB237651 (F-HAHF), BL7C0504, BL7C0508 (N2PD), EB190162 (F-HEGM and neighbours), N4MD, N330KT,","N960DH, OE-EMH; Flickr N960SA (jersey-airport, 3 Feb 2023), D-FOXX (markp51, 3 July 2026). Nothing here is official Daher data.","Outlines of the pair with rope are indicative (height measured, section not)."]): T(1272,1972+i*25,z,17,(70,70,70))
im=im.resize((W,H),Image.LANCZOS); im.save(sys.argv[1]); print(sys.argv[1],im.size)
