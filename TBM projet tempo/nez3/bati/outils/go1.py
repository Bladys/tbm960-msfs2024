from q2 import *
def g(s,y,x=13.5): return V(x,y,s)
for n in ('874','906','877','865'):
    print(n,'gousset coins',[(k,)+tuple(pr(n,V(*c)[None])[0,:2].round(0)) for k,c in dict(av_bas=(13.6,-3,32.9),av_haut=(13.9,3.7,32.9),ar_haut=(13.2,3.7,35.85),ar_bas=(13.2,-2.5,35.85),trou=(13.6,-.75,34.25)).items()],'gaine 35.2',pr(n,V(14.05,2.1,35.2)[None])[0,:2].round(0))
