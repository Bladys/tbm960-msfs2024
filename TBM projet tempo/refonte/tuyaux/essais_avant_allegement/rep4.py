import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from axe1c import *
s = least_squares(lambda x: g(x, False, (), 1.0), np.r_[X0, ZC], loss="soft_l1", f_scale=.04); r, K, M, c = g(s.x, True); print({k: np.round(v, 2).tolist() for k, v in c.items()}); np.save(MOI + "essais/m1.npy", M); print(M)
