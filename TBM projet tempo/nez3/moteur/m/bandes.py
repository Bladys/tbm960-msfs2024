import sys; sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/moteur/m')
from cyl import *
f=lambda x,y:(660+x/2.407,280+y/2.407); g=lambda x,y:(860+x/2.4375,380+y/2.4375)
for R in (8.6,9.0,9.5,10.2):
    print('R',R)
    for t,u in (('892 face plenum / bande', f(95,400)),('892 bande claire debut',f(150,500)),('892 bande claire fin',f(250,500)),('892 creux fin = bord voyant',f(290,500)),('892 vert bord gauche',f(303,500)),('892 vert bord droit',f(530,520))): dit(t,cyl('892',u,R))
    for t,u in (('880 joint rose coin',g(415,95)),('880 bord gauche du disque rouge',g(400,240)),('880 bord droit disque',g(610,330)),('880 lisere droit',g(660,330)),('880 vert bord gauche',g(290,640)),('880 vert bord droit',g(530,640)),('880 bande claire gauche',g(190,450)),('880 bande claire droite',g(290,450)),('880 coin joint bas',g(330,225)),('880 nervures droite',g(740,560)),('880 nervures droite fin',g(850,400))): dit(t,cyl('880',u,R))
