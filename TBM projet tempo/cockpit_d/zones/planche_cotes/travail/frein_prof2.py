# profil du chant avant sur la photo E (poignee OFF) : plan median x' = 0 ; hauteur le long de la lame et z'
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("frein_mes.py",encoding="utf-8").read().split("t=np.linspace(0,2*np.pi,181)")[0])
yc=2.07
print("d/x'",(J[1]-J[0]).round(2),"d/y'",(J[2]-J[0]).round(2),"d/z'",(J[3]-J[0]).round(2))
f=lambda X,Y,x=0.0: least_squares(lambda w:(px([(x,w[0],w[1])])[0]-(X,Y)),[0,25]).x
for y,xl,xr in ((740,800,857),(900,798,863),(1060,794,855),(1150,790,843),(1210,785,830)):
    a=f((xl+xr)/2,y); w=(xr-xl)/np.hypot(*(J[1]-J[0])); print("ligne %d : le long %.1f  z' %.1f  largeur vue %.2f mm"%(y,a[0]-yc,a[1],w))
for n,(X,Y) in {"coin arriere bas":(643,1266)}.items():
    for x in (-2.4,-1.8): a=f(X,Y,x); print(n,"x' %.1f le long %.1f z' %.1f"%(x,a[0]-yc,a[1]))
