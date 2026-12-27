# ecart entre l'ancien et le nouveau dessus arrondi, et torsion des normales sur le flanc de derive
def neuf(y, a):
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = E.Y_SOMMET(a); R = E.r_haut(a); k = np.clip((y - (t - R)) / R, 0, 1); return E.x_derive(y, a) * np.sqrt(np.maximum(1 - k * k, 0))
for a in (-365.5, -367, -368.35, -370, -372, -374, -378, -385, -395): 
    t = float(E.Y_SOMMET(a)); R = float(E.r_haut(a)); y = t - R * np.array([1.5, 1.2, 1, .8, .5, .2, .05]); print(a, "t %.2f R %.3f" % (t, R), "vieux", E.x_haut(y, a), "neuf", neuf(y, a))
