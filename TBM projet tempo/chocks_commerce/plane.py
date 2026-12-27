import numpy as np
def homog(q,L,Wt):
    d=np.array([(0,0),(L,0),(L,Wt),(0,Wt)],float); A=[];b=[]
    for (x,y),(u,v) in zip(q,d):
        A.append([x,y,1,0,0,0,-u*x,-u*y]); b.append(u); A.append([0,0,0,x,y,1,-v*x,-v*y]); b.append(v)
    h=np.linalg.solve(np.array(A),np.array(b)); return np.array([[h[0],h[1],h[2]],[h[3],h[4],h[5]],[h[6],h[7],1]])
def m(Hm,p): v=Hm@np.array([p[0],p[1],1.]); return v[:2]/v[2]
print('30 cm: image -> face plane (mm): u along the block from the far end of the band, v across, 0 = upper edge of the band, + towards the ground')
H30=homog([(626,501),(1614.5,945.5),(1543.5,1072.5),(598,591)],296,25.3)
for n,p in {'far cap tip':(665.5,342),'far apex':(705,308),'far apex left':(690,314),'near cap tip':(1727,705),'near cap top':(1757,656),'near toe tip (1440,1318)':(1440,1318),'near toe bottom':(1446,1333.5),'far toe':(542,760),'far toe bottom':(545,773.75),'near recess top G':(1613,944),'near recess bottom H':(1550,1085),'far recess top':(625,500),'far recess bottom':(590.5,602)}.items():
    print(f'  {n:26s}',m(H30,p).round(1))
print('45 cm'); H45=homog([(392.2,591.9),(1658,951.3),(1626.4,1073.6),(377.5,665.1)],446,25.3)
for n,p in {'far cap':(416,458),'far apex':(445,441),'near cap':(1755,716),'near apex left':(1772,697),'near toe':(1564.5,1300),'near toe bottom':(1568,1323),'far toe':(346.5,793),'far toe bottom':(352,811)}.items():
    print(f'  {n:26s}',m(H45,p).round(1))
print('24 cm'); H24=homog([(691.2,571.6),(1652.2,951.7),(1599.6,1069.2),(671.3,652.6)],236,19.1)
for n,p in {'far apex':(750,340),'near apex':(1822,612),'near toe':(1500,1385),'far toe':(607,860)}.items():
    print(f'  {n:26s}',m(H24,p).round(1))
