import sys
sys.dont_write_bytecode=True
sys.path.insert(0,sys.argv[1])
from vecteur import *
R=sys.argv[1]+'/ref/'
image(traits('frein_couple',v0=37.273*12.6+40),(-5,5,-5.5,5),130,R+'v_couple.png')
image(traits('frein_plateau',v0=16.847*12.6+21),(-5,5,-5,5.5),130,R+'v_plateau.png')
