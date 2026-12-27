from camera import *
A, B = charge("LVYd"), charge("LVY1")
P = dict(z1_avg=(857, 254), z1_avd=(890, 254), z1_ard=(877, 290), z1_arg=(849, 290), z2_a=(922, 254), z2_b=(972, 254), z2_c=(950, 290), z2_d=(912, 290), z2_e=(905, 300), perf_bas2=(935, 306), rivets=(870, 288), rivets2=(925, 288), ouv1=(915, 318), ouv1b=(945, 318), ouv1c=(905, 338), ouv0=(862, 322), bord_ar1=(978, 256), bord_ar2=(967, 290), bord_ar3=(948, 330), nerv1=(893, 254), nerv2=(918, 254), nerv3=(880, 300), nerv4=(905, 300))
for k, uv in P.items(): print("%-10s" % k, " ".join("y%g %s" % (y, np.round(A.sur_plan(np.array(uv, float), 1, y)[0], 1)[[0, 2]]) for y in (7.3, 6.5, 5.5)))
print("LVY1")
P = dict(ouvG=(700, 90), ouvG2=(765, 90), ouvG3=(700, 97), ouvD=(858, 86), ouvD2=(925, 86), ouvD3=(870, 92), fond_g=(700, 110), fond_d=(925, 113), nerv_a=(805, 68), nerv_b=(822, 113), nerv_c=(790, 68), patte1=(570, 45), patte2=(705, 45), patte3=(895, 45), bord_g=(565, 60), bord_d=(950, 52), bord_dbas=(938, 63))
for k, uv in P.items(): print("%-10s" % k, " ".join("y%g %s" % (y, np.round(B.sur_plan(np.array(uv, float), 1, y)[0], 1)[[0, 2]]) for y in (7.4, 7.0, 6.5, 6.0)), " x14.3 %s" % np.round(B.sur_plan(np.array(uv, float), 0, 14.3)[0], 1)[1:])
print("connecteurs LVYd")
for uv in ((885, 235), (913, 232), (935, 240), (950, 215), (950, 250), (985, 215), (850, 228), (880, 249), (905, 222), (945, 222), (870, 222)): print(uv, " ".join("x%g %s" % (x, np.round(A.sur_plan(np.array(uv, float), 0, x)[0], 1)[1:]) for x in (18, 14, 10, 6, 2, -2)))
