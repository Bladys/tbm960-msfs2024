from tri import *
for n,a,b in (('haut avant',(235,80),(310,345)),('bas avant',(360,155),(370,400)),('patte bas',(105,75),(130,372)),('bout avant poutre',(80,60),(105,360))):
    X,e=tri({'865':z865(a)[0],'906':z906(b)[0]}); print(n,np.round(X,2),'s %.2f'%(-3.85-X[2]),e)
C,D=rayon('865',z865((500,125),(330,90),(385,100),(435,108),(490,122)))
for x in (2.4,0,-2.0):
    for d in D:
        t=(x-C[0])/d[0]; X=rv(C+t*d)[0]; print('x=%.1f'%x,'s %.2f y %.2f'%(-3.85-X[2],X[1]),end=' ; ')
    print()
