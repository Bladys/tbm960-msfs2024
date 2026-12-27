import sys; sys.path.insert(0, 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/arriere/outils')
from cam import *
c, s = .958, .285
def uw(X): return (round((X[0] - 7.2) * c - (X[1] - 10.15) * s, 2), round((X[0] - 7.2) * s + (X[1] - 10.15) * c, 2), round(X[2], 2))
def XY(u, w, a): return (7.2 + u * c + w * s, 10.15 - u * s + w * c, a)
print('oreille 2 bord avant 872'); print([uw(plan('872', q, 'a', -60.32)) for q in ((1063, 518), (1050, 530), (1043.6, 541), (1038, 555), (1033, 569), (1031.6, 579), (1034, 587), (1042, 591.4))])
print('oreille 2 bord arriere 872'); print([uw(plan('872', q, 'a', -60.52)) for q in ((1066, 518), (1059, 529), (1053, 539), (1047, 551), (1042, 565), (1040, 575), (1041, 583), (1045, 590))])
# colonne 2 : axe suppose
for n in ('865', '872'):
    print(n, 'colonne 2 haut/bas', proj(n, XY(2.093, 1.8, -61.33))[0, :2].round(1), proj(n, XY(2.093, 0.3, -61.33))[0, :2].round(1), proj(n, XY(2.093, -1.5, -61.33))[0, :2].round(1))
print('880 col1', proj('880', XY(1.584, 1.8, -58.54))[0, :2].round(1), proj('880', XY(1.584, -1.5, -58.54))[0, :2].round(1), 'col2', proj('880', XY(2.093, 1.8, -61.33))[0, :2].round(1), proj('880', XY(2.093, -2.0, -61.33))[0, :2].round(1))
