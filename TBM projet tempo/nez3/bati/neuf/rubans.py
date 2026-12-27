#AVANT _sur_bras bati_moteur
def _sur_bras(T, s, phi, d):
    """Point a la distance d de l'axe du bras gauche T, station s ; phi : angle compte du dessus, positif vers le moteur."""
    q, t = _au(T, s); m = norme(np.cross((0, 1, 0), t)); m = m if m[0] < 0 else -m; u = np.cross(t, m); u = u if u[1] > 0 else -u; a = math.radians(phi); return q + (u * math.cos(a) + m * math.sin(a)) * d


#AVANT _tresse_bras bati_moteur
def _tresse_bras():
    """Axe de la grosse tresse verte : devant l'arceau, par-dessus le te, puis le bras superieur gauche jusqu'a la cloison."""
    H = _struts(1)["haut"]; d = R_BRAS + R_TRESSE + .015; b = lambda s, phi: _sur_bras(H, s, phi, d)

    def a(th, dev, deh):                                                                                                      # contre l'arceau : dev vers le nez, deh vers l'exterieur
        q, t, _ = _arc(th); e = norme(np.cross(t, (0, 0, 1))); e = e if e @ q > 0 else -e; return q + e * deh + np.array([0, 0, dev])
    e = R_TUBE + R_TRESSE + .015                                                                                              # [E] de la droite jusqu'au coin gauche, cachee derriere l'arceau sur toutes les images ; [V] ensuite (865, 872, 873, 880, 906)
    return [a(th, e, 0) for th in (172, 160, 146, 130, 114, 99, 84, 69, 57)] + [a(47, .72, .76), a(39.5, -.05, e), V(11.80, 8.62, 36.35), V(11.92, 8.22, 37.7), b(40.7, 42), b(43.0, 42), b(45.05, 55), b(46.6, 85), b(48.2, 98), b(50.9, 98), b(52.6, 84), b(53.9, 52), b(55.2, 36), b(57.5, 33), b(61.15, 32), b(63.0, 31),
            V(18.95, 10.98, 64.2), V(17.95, 11.18, 64.95), V(16.75, 11.55, 65.25), V(15.6, 12.2, 65.5), V(15.0, 12.95, 66.1), V(14.92, 13.45, 66.9), V(15.0, 13.95, 68.2), V(15.25, 14.45, 70.9)]
