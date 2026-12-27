from trc import *
np.set_printoptions(precision=2, suppress=True, linewidth=190)
c = cam("n850")
def aff(t, L): L = np.array(L, float); print(t); print(np.c_[L, coupe(c, L, dans_aile, 60, 260)])
aff("mastic", [(955,425),(985,500),(1050,560),(1100,600),(1150,640),(1200,680),(1270,740),(1320,795),(1370,850),(1410,905),(1440,955)])
aff("queue", [(1440,955),(1415,990),(1350,1002),(1300,998),(1070,965)])
aff("fente (sur la peau : seulement les bouts)", [(1270,740),(1145,942)])
aff("bout boudin ext", [(1010,487),(950,395),(960,370),(1010,345)])
aff("bout boudin int", [(520,755),(385,690)])
