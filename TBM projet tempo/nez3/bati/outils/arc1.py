from vue import *
def surplan(n, u, s):
    o, d = ray(n, u); q = o + d * ((-3.85 - s) - o[2]) / d[2]; return q[:2]
C = {'872': [(592,455),(563.5,462),(538.5,475),(510,497),(478,546),(471,563)], '865': [(388,331),(364,337),(341,349),(318,365),(275,422),(270,436)]}
for s in (35.1, 35.5, 35.66):
    for n in C: print(s, n, [tuple(surplan(n, u, s).round(2)) for u in C[n]])
print('te 872 bord gauche', [tuple(surplan('872', u, 35.5).round(2)) for u in ((439,582),(436,600),(425,632),(422,650))], '865', [tuple(surplan('865', u, 35.5).round(2)) for u in ((237,453),(226,470),(216,502),(212,520))])
# tube sous le te dans 880
print('880', [tuple(surplan('880', u, 35.5).round(2)) for u in ((168,275),(163,302),(152,385),(222,385))])
print('906 lien/te', [tuple(surplan('906', u, 35.5).round(2)) for u in ((632,487),(664,500),(633,520),(640,505))])
