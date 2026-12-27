import math
# N330KT: wheel frame from the flange ellipse (axes 142.30/122.98 px, minor axis 28.1 deg below horizontal)
k=142.30/165.1; s=math.sqrt(1-(122.98/142.30)**2); t=math.radians(28.1)
sp=s*math.cos(t); phi=math.asin(sp); se=s*math.sin(t)/math.cos(phi); eps=math.asin(se)
print('azimuth %.1f deg ahead of beam, elevation %.1f deg, %.3f mm/px'%(math.degrees(phi),math.degrees(eps),1/k))
cx,cy=251.74-70,558.62-390      # flange centre in tread crop
Lf=47.5                           # outer edge of the near flange, mm from the wheel mid-plane
def proj(F,L,U):
    return cx+k*(-F*math.cos(phi)+(L-Lf)*math.sin(phi)), cy-k*(-F*math.sin(phi)*math.sin(eps)-(L-Lf)*math.cos(phi)*math.sin(eps)+U*math.cos(eps))
def circ(L,r,n=720): return [proj(r*math.cos(a),L,r*math.sin(a)) for a in (2*math.pi*i/n for i in range(n))]
def dist(P,pts):
    q=0
    for x,y in pts: q+=min((x-a)**2+(y-b)**2 for a,b in P)
    return math.sqrt(q/len(pts))
groove=[(98.3,46.7),(76.7,66.7),(62.5,85),(55,95.3),(45.8,113.3),(32.1,150),(29.2,168.3),(29,180.8)]
mould=[(68.3,146.7),(80.0,115.0),(95,90.0)]
best=[]
for L in range(-40,61,2):
    for r in [x*0.5 for x in range(300,372)]:
        best.append((dist(circ(L,r,360),groove),L,r))
best.sort(); print('groove line best fits (rms px, lateral mm, radius mm):'); 
for b in best[:8]: print('  %.2f  L=%d  r=%.1f'%b)
for L in (10,15,20,25,30,35,40):
    b=min(x for x in best if abs(x[1]-L)<=0.5 or x[1]==L) if any(x[1]==L for x in best) else None
    if b: print('  L=%d best rms %.2f r=%.1f'%(L,b[0],b[2]))
# silhouette
sil=[(16.0,136),(15.5,144),(15.2,152),(15.2,160),(15.2,168),(15.3,176),(16,184),(16.8,192)]
for R0 in (173,176,180):
    for Rc in (50,67,90,130):
        env=[]
        for i in range(140,230):
            a=math.radians(i); m=None
            for L in range(-50,51,2):
                r=R0-L*L/(2*Rc); x,y=proj(r*math.cos(math.radians(180-i)+0),L,r*math.sin(math.radians(180-i)))
        # horizontal extent of the tyre at each row
        rows={}
        for L in range(-50,51,2):
            r=R0-L*L/(2*Rc)
            for x,y in circ(L,r,1440):
                j=int(round(y))
                if x<120: rows[j]=min(rows.get(j,999),x)
        d=[rows.get(int(y),999)-x for x,y in sil]
        print('R0=%d crown radius=%d: model minus seen edge, px'%(R0,Rc),' '.join('%.1f'%q for q in d))
