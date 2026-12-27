p="refonte/porte6/img/prise/controle_2/t/vues.py"; s=open(p,encoding="utf-8").read()
add='''import math as _m
_e1=n(Mc-(Mc@ax)*ax); _e2=n(Wg-(Wg@ax)*ax-(Wg@_e1)*_e1)
def _d(th,el): t,p=_m.radians(th),_m.radians(el); return (_e1*_m.cos(t)+_e2*_m.sin(t))*_m.cos(p)+ax*_m.sin(p)
V["u_photo"]=(1.0,c0+_d(-22,-38)*.72/I,c0-ax*3.6+Wg*3.2,(0,1,0),1.05,(6,5),n(_d(-10,20)+np.array([0,.8,0])),c0+_d(-40,10)*.7/I,True)
V["siege55"]=(.55,oeil,None,(0,1,0),1.4,(4,3),n(np.array([-.2,.8,-.5])),oeil+np.array([-4,8,-4]),False)
Zm=None
'''
s=s.replace("Zm=None\n",add,1); s=s.replace("Cv=g(ci) if ci is not None else A@H(c0)","Cv=g(ci) if ci is not None else A@H(c0-ax*2+Wg*2)")
open(p,"w",encoding="utf-8").write(s)
