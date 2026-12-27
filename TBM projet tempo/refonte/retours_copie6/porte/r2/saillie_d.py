import sys; sys.path.insert(0,"refonte/retours_copie6/porte/r2"); from saillie import *
xs=np.arange(330,760)
for n,f in(("0 h 23 droite",Q+"w/n2/v20.jpg"),("reprise droite",Q+"r2/n/v20.jpg")):
    y=bord(f,xs,60,560,g); print([(int(x),float(v)) for x,v in zip(xs[::30],y[::30])]); mes(n,xs,y,(560,680),(385,535),[(400,264),(500,166)],((760,108),(250,575)))
