# bounding boxes of the official TBM 960 logo (path text as returned by WebFetch from tbm.aero)
import re,math
P={
'TBM_M':"M213.21,0H188.77A6,6,0,0,0,184,2.86,4,4,0,0,0,180.42,0h-24.1c-1.52,0-4.19.36-5.78,4.19s-9.42,22.42-9.42,22.42h10.81l6.47-15.16s.77-3.92,5.74-3.92h9.21c1.07,0,4.19.37,2.51,4.06-1.87,4.24-6.29,15-6.29,15h10.85l6.47-15.16s.77-3.92,5.74-3.92h9.21c1.07,0,4.19.37,2.51,4.06-1.87,4.24-6.29,15-6.29,15h10.83s7.41-17.38,8.39-20S217.4,0,213.21,0",
'TBM_B':"M139.12,0H77.86L66.61,26.61h62.84c1.43,0,5.66-2.31,7.54-5.83,2-3.68,1.48-8.57-2.49-8.57,9.3,0,12.4-12.27,4.62-12.21",
'9':"M167.13,33.78c-1.1-1.66-3.13-2.6-6-2.6h-17c-.43,0-4.4.19-6.28,3.44-.13.22-.4.91-.49,1.11l-1.28,3c-.46,1.13-1.17,3.78.2,5.81,1.1,1.64,3.21,2.46,6.1,2.46h15.56l-1.5,3.59c-.35.88-1.88,2.46-5.26,2.39H130l-2.17,5.16h26.69a7.47,7.47,0,0,0,6.27-3.25s.46-1,1.08-2.42c1.9-4.32,5.63-12.89,5.64-12.91a6.62,6.62,0,0,0-.38-5.82",
'6':"M167.68,55.59c1.11,1.66,3.13,2.6,6,2.6h17c.43,0,4.4-.19,6.29-3.43.13-.23.39-.92.48-1.12l1.28-3c.46-1.13,1.17-3.78-.19-5.8-1.11-1.65-3.22-2.47-6.1-2.47H176.93l1.49-3.59c.35-.88,1.88-2.46,5.26-2.39h21.13L207,31.19H180.3A7.46,7.46,0,0,0,174,34.44c0,.05-.46,1-1.09,2.43-1.9,4.31-5.63,12.88-5.64,12.9a6.62,6.62,0,0,0,.38,5.82",
'0':"M239.12,33.79c-1.11-1.63-3.12-2.55-6-2.55h-17a7.12,7.12,0,0,0-6.67,4.56c-5.85,13.6-6.12,14.24-6.12,14.25a6.38,6.38,0,0,0,.35,5.75c1.11,1.62,3.11,2.35,6,2.35h17c.43,0,4.25,0,6.25-3.23.14-.23.45-.82.56-1.05,5.76-13.59,6-14.23,6-14.24a6.77,6.77,0,0,0-.4-5.84",
}
tok=re.compile(r'[A-Za-z]|-?(?:\d+\.\d+|\.\d+|\d+)')
def nums(seq): return seq
def parse(d):
    # split arc flags are not glued here (written 0,0,0) so a simple tokenizer is enough
    t=tok.findall(d); i=0; x=y=0; pts=[]; cmd=None; sx=sy=0; last=None
    n={'M':2,'L':2,'H':1,'V':1,'C':6,'S':4,'A':7}
    while i<len(t):
        if t[i].isalpha(): cmd=t[i]; i+=1
        k=n[cmd.upper()]; a=[float(v) for v in t[i:i+k]]; i+=k
        rel=cmd.islower(); C=cmd.upper(); ox,oy=(x,y) if rel else (0,0)
        if C in'ML': x,y=ox+a[0],oy+a[1]; pts.append((x,y)); last=None
        elif C=='H': x=ox+a[0]; pts.append((x,y)); last=None
        elif C=='V': y=oy+a[0]; pts.append((x,y)); last=None
        elif C in'CS':
            if C=='C': c1=(ox+a[0],oy+a[1]); c2=(ox+a[2],oy+a[3]); e=(ox+a[4],oy+a[5])
            else:
                c1=(2*x-last[0],2*y-last[1]) if last else (x,y); c2=(ox+a[0],oy+a[1]); e=(ox+a[2],oy+a[3])
            for s in range(1,41):
                u=s/40; b=lambda p0,p1,p2,p3:(1-u)**3*p0+3*(1-u)**2*u*p1+3*(1-u)*u*u*p2+u**3*p3
                pts.append((b(x,c1[0],c2[0],e[0]),b(y,c1[1],c2[1],e[1])))
            x,y=e; last=c2
        elif C=='A': x,y=ox+a[5],oy+a[6]; pts.append((x,y)); last=None
    return pts
allp={}
for k,d in P.items():
    p=parse(d); allp[k]=p
    print(k,'x %.2f..%.2f  y %.2f..%.2f  w %.2f h %.2f'%(min(a for a,_ in p),max(a for a,_ in p),min(b for _,b in p),max(b for _,b in p),max(a for a,_ in p)-min(a for a,_ in p),max(b for _,b in p)-min(b for _,b in p)))
T=[(71.47,0),(3.28,0),(0,7.99),(28.23,7.99),(20.33,26.61),(31.36,26.61),(39.26,7.99),(68.01,7.99)]
print('T x 0..71.47, y 0..26.61')
n960=allp['9']+allp['6']+allp['0']
print('960 x %.2f..%.2f y %.2f..%.2f'%(min(a for a,_ in n960),max(a for a,_ in n960),min(b for _,b in n960),max(b for _,b in n960)))
tbm=T+allp['TBM_B']+allp['TBM_M']
print('TBM x %.2f..%.2f'%(min(a for a,_ in tbm),max(a for a,_ in tbm)))
print('slant of T stem deg from vertical', math.degrees(math.atan2(28.23-20.33,26.61-7.99)))
W=0.53
print('scaled to 0.53 m wide: total height %.4f, TBM width %.4f height %.4f, 960 width %.4f height %.4f'%(W*58.19/240,W*(max(a for a,_ in tbm))/240,W*26.61/240,W*(max(a for a,_ in n960)-min(a for a,_ in n960))/240,W*27.01/240))
