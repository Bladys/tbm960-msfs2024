from qui2 import *
import sys
print('--- petits triangles sombres autour du hublot de l issue au LOD1')
o,c_,f=(-5,0.7,-4.6),(-0.6,0.42,-4.62),14
c=cam(o,c_,f,900,560)
qui(1,c,[(343,166),(310,163),(527,165),(341,279),(527,278),(566,186),(573,200)])
print('--- gouverne au LOD1, cote droit')
c=cam((-5,2.6,-10.5),(0,1.5,-9.6),26,900,560)
qui(1,c,[(385,150),(405,190),(395,165),(377,160)])
