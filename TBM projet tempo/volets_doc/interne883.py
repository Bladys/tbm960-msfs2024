# carenage mobile interne au braquage atterrissage (N883CA) : angle et longueur
import math
for n,av,ar in (('interne',(1558,1509),(1637,1560)),('central',(1436,1443.5),(1505,1490)),('externe',(1303,1372),(1362,1414))):
    dx,dy=ar[0]-av[0],ar[1]-av[1]; print(n,'pente du dessous %.1f deg'%math.degrees(math.atan2(dy,dx)),'longueur px %.1f'%math.hypot(dx,dy),'m',round(math.hypot(dx,dy)/{'interne':257,'central':259,'externe':261}[n],3))
