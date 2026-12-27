from crete3 import *
from crete2 import ray
print("t980 : arete paroi/face, haut puis coins")
for px in [(260, 140), (300, 138), (340, 141), (380, 145), (405, 152), (425, 200), (455, 285), (500, 400), (540, 480), (555, 515)]: print(px, ray(r980, px, (-2.6, -3, -3.5, -4, -4.5)))
print("t980 : bord bas de la baie vitree (tablette) : arete vive (430,590)-(515,602), bas de la glace"); 
for px in [(385, 588), (430, 592), (480, 598), (515, 603), (250, 545), (200, 535)]: print(px, ray(r980, px, (-1.5, -2, -2.6, -3, -3.5, -4)))
print("n330 : bord avant de la glace")
for px in [(400, 410), (408, 440), (402, 490), (390, 520), (340, 545), (330, 555), (200, 556), (50, 556)]: print(px, ray(r330, px, (-1.0, -1.5, -2, -2.6, -3, -3.5)))
print("fente courbe t980"); 
for px in [(521, 530), (518, 555), (505, 590)]: print(px, ray(r980, px, (-2.6, -3, -3.5, -4)))
print("poignee t980 : fente (402,302)-(427,360) ; facette (455,287) (487,370) (440,385)")
for px in [(402, 302), (427, 360), (405, 297), (445, 385), (455, 287), (487, 370), (371, 176), (456, 197), (529, 442)]: print(px, ray(r980, px, (-1.5, -2, -2.6, -3, -3.5, -4)))
