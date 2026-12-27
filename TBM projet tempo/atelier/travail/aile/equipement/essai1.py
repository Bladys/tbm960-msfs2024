from trc import *
np.set_printoptions(precision=2, suppress=True, linewidth=190)
c = cam("hegm")
for x in (178, 180, 182, 183.9, 186):
    a = np.array([-133, -135, -137, -139, -141, -143, -145, -148, -151, -154.8, -158.0]); print("x", x); print(np.c_[a, G.y_bas(np.full(len(a), x), a), proj(c, G.peau(np.full(len(a), x), a, "b"))].T)
