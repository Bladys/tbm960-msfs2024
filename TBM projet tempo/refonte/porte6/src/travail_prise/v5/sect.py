# coupes du bossage au bout bas/haut dans le repere (w, z) + carte de courbure du champ
import sys; import numpy as np, pieces6_prise as PR; from PIL import Image,ImageDraw
IN=25.4; out=sys.argv[1]; xs=[float(a) for a in sys.argv[2].split(",")]; E=16; im=Image.new("RGB",(45*E,62*E),"white"); D=ImageDraw.Draw(im)
import colorsys
for a,b in (eval(sys.argv[3]) if len(sys.argv)>3 else {}).items(): setattr(PR,a,b)
for k,x0 in enumerate(xs):
    x=PR.XC+x0; v=np.linspace(0,4,500); S=PR.surface(np.full(500,x),v); r=PR._repere(PR._lit(np.array([x]))); c=tuple(int(255*u) for u in colorsys.hsv_to_rgb(k/len(xs)*.8,1,.8))
    H=PR._hermite({a:np.repeat(b,300,0) for a,b in PR._lit(np.array([x])).items()},np.linspace(0,1,300)); f=lambda P:[(4*E+(p-r[0][0])@r[1][0]*IN*E,2*E-(p-r[0][0])@r[2][0]*IN*E) for p in P]
    D.line(f(H),fill=(190,190,190)); D.line(f(S),fill=c,width=2); D.text((30*E,(30+k)*E),"x %+.0f e %.3f"%(x0,PR._forme(x)),fill=c)
im.save(out)
