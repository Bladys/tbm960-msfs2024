import numpy as np
M=np.load('cam838.npz')['M']
arm=np.array([3.0,3.25,3.5,3.75,4.0,4.25,4.5,4.75,5,5.25,5.5,5.75,6,6.25,6.5,6.75,7,7.25,7.5,7.75,8])
top=np.array([.453,.474,.496,.656,.792,.898,.971,1.006,1.009,1.010,1.010,1.010,1.009,1.006,1.006,1.006,1.001,.990,.981,.971,.960])
bot=-np.array([.597,.599,.597,.598,.598,.601,.604,.607,.610,.610,.609,.601,.589,.569,.545,.509,.471,.435,.390,.331,.268])
def solve(uv,surf):
    x=5.0
    for _ in range(60):
        z=np.interp(x,arm,surf)
        A=np.array([[M[0,0],M[1,0]],[M[0,1],M[1,1]]]); b=np.array(uv)-M[3]-M[2]*z
        xy=np.linalg.solve(A,b); x=xy[0]
    return xy[0],xy[1],z
for n,uv,s in [
 ('COM2 pied avant',(119.8,324.2),top),('COM2 pied milieu',(120.5,324.0),top),('COM2 pied arriere',(121.4,323.4),top),
 ('TAS haut milieu',(107.6,329.7),top),('TAS haut avant',(106.0,330.2),top),('TAS haut arriere',(109.4,329.5),top),
 ('XPDR haut avant',(92.0,337.4),top),('XPDR haut milieu',(93.6,336.9),top),('XPDR haut arriere',(95.2,336.1),top),
 ('TAS bas milieu',(111.9,349.3),bot),('TAS bas avant',(110.3,349.9),bot),('TAS bas arriere',(113.6,349.0),bot),
 ('XPDR bas 1 milieu',(52.8,371.3),bot),('XPDR bas 1 avant',(50.8,372.3),bot),('XPDR bas 1 arriere',(54.8,370.3),bot),
 ('XPDR bas 2 milieu',(59.4,374.4),bot),('XPDR bas 2 avant',(57.4,375.4),bot),('XPDR bas 2 arriere',(61.4,373.4),bot),
 ('COM1 pied',(133.7,344.3),bot),('COM1 coin avant',(133.1,344.8),bot),('COM1 coin arriere',(134.4,343.8),bot)]:
    x,y,z=solve(uv,s); print(f'{n:22s} arm {x:5.2f}  lateral {y:+5.2f} (+ = gauche)  z {z:+.2f}')
# hauteur du mat COM2: extremite haute (121.3,319.0) au-dessus du pied, y=0
def onplane(uv,y):
    A=np.array([[M[0,0],M[2,0]],[M[0,1],M[2,1]]]); return np.linalg.solve(A,np.array(uv)-M[3]-M[1]*y)
for n,uv in [('COM2 haut mat avant',(121.3,319.2)),('COM2 bout tige',(125.4,316.8)),('COM2 pied avant',(119.5,324.3)),('COM2 pied arriere',(121.4,323.5)),
             ('COM1 bas mat',(135.9,346.5)),('COM1 bout tige',(138.5,344.5)),('COM1 pied avant',(133.1,344.8)),('COM1 pied arriere',(134.4,343.8)),('arete dorsale debut',(130.7,315.1))]:
    x,z=onplane(uv,0); print(f'{n:22s} plan de symetrie: arm {x:5.2f} z {z:+.2f}')
