import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
from camera import *
from scipy.optimize import least_squares
C={k:Cam(k) for k in ('fhahf554','n961pg','oeemh','n330kt','n960dh','fhahf651')}
SIG=dict(fhahf554=1.5,n961pg=3,oeemh=3.5,n330kt=3,n960dh=3,fhahf651=2)
def tri(obs,x0=(248,15,-180),prior=None):
    """obs : [(photo, cote, (u,v)[,sigma])] ; cote +1 gauche -1 droite ; meme point symetrique"""
    def res(p):
        e=[]
        for o in obs:
            k,s,uv=o[:3]; sg=o[3] if len(o)>3 else SIG[k]
            e+=list((C[k].proj([[p[0]*s,p[1],p[2]]])[0]-uv)/sg)
        if prior is not None: e+=[(p[i]-prior[i][0])/prior[i][1] for i in range(3) if prior[i]]
        return np.array(e)
    r=least_squares(res,x0,x_scale=10); J=r.jac; cov=np.linalg.pinv(J.T@J); return r.x,np.sqrt(np.diag(cov)),res(r.x)
def dit(n,obs,**k):
    p,s,e=tri(obs,**k); print('%-26s x %.2f(%.2f) y %.2f(%.2f) a %.2f(%.2f) | |y|=%.3f m bras %.3f m | res/sig %s'%(n,p[0],s[0],p[1],s[1],p[2],s[2],p[0]*.0254,arm(p[2]),np.round(e[:2*len(obs)],1).tolist())); return p
if __name__=='__main__':
    dit('bout, coin BA',[('fhahf554',1,(2336.5,918)),('n961pg',-1,(388.7,1631.3)),('oeemh',1,(3586,1414.3)),('oeemh',-1,(317.8,1465.2))])
    dit('bout, coin BF',[('fhahf554',1,(2457,929)),('n961pg',-1,(266.7,1646.7)),('oeemh',1,(3627,1417.4)),('oeemh',-1,(372.6,1467.4))])
    dit('bout BA sans oeemh',[('fhahf554',1,(2336.5,918)),('n961pg',-1,(388.7,1631.3))])
    dit('bout BF sans oeemh',[('fhahf554',1,(2457,929)),('n961pg',-1,(266.7,1646.7))])
