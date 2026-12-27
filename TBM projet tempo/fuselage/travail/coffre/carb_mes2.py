from trace import *
K = {"vis 1": (336.7, 845.7), "vis 2?": (381.7, 844.3), "vis 3": (410.7, 842.7), "vis 4": (437.7, 841), "sablier haut": (412, 855), "sablier": (413.3, 859)}
P = sur_peau("kt_av", np.array(list(K.values())))
print("kt_av"); [print("  %-12s x %6.2f y %6.2f a %7.2f" % (k, *p)) for k, p in zip(K, P)]
b = lambda x, y: (150 + x / 3, 760 + y / 3)
K = {"coin av bas": b(530, 380), "coin av": b(600, 358), "haut": b(900, 352), "coin ar": b(1200, 365), "coin ar bas": b(1250, 405), "sablier h": b(1095, 402)}
P = sur_peau("ho_soute", np.array(list(K.values())))
print("ho_soute"); [print("  %-12s x %6.2f y %6.2f a %7.2f" % (k, *p)) for k, p in zip(K, P)]
