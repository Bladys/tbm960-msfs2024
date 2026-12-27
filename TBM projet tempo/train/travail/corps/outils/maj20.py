# -*- coding: utf-8 -*-
"""Evasement de la jupe : pli net a Y 17,58 devant et 17,86 sur les flancs, puis galbe bombe (photo officielle, photo de face du 960, fonderie demontee), a la place d'une courbe en S."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''    """Fut : tube rond ; jupe un peu plus large en bas, ventrue devant ; tete un peu plus large en haut. Profil sans facettes."""
    y = P[:, 1]; u, du = _s((18.20 - y) / 1.25); v, dv = _s((y - 27.0) / 1.15); a, b = R_BASE - K.R_CORPS, .25
    R = K.R_CORPS + a * u + b * v; dR = -a * du / 1.25 + b * dv / 1.15; z = P[:, 2]; z = np.where(z > 0, z / (1 + .135 * u), z / (1 + .035 * u)); d = (np.hypot(P[:, 0], z) - R) / np.sqrt(1 + dR * dR)
''', '''    """Fut : tube rond ; jupe plus large en bas, ventrue devant ; tete un peu plus large en haut.
    La jupe part d'un pli net, plus bas devant que sur les flancs, puis s'arrondit jusqu'a sa largeur [P] [C]."""
    x, y, z = P.T; c = np.clip(z / np.maximum(np.hypot(x, z), 1e-6), 0, 1); L = .85 + .75 * c * c; t = (17.58 + .28 * (1 - c) - y) / L; q = np.sqrt(t * t + .0064); t, dt = (t + q) / 2, (1 + t / q) / 2; dt = np.where(t < 1, dt, 0); t = np.minimum(t, 1)
    u, du = t * (2 - t), 2 * (1 - t) * dt / L; v, dv = _s((y - 27.0) / 1.15); a, b = R_BASE - K.R_CORPS, .25; R = K.R_CORPS + a * u + b * v; k = np.where(z > 0, .135, .035)
    dR = b * dv / 1.15 - du * (a + k * R * (z * z) / np.maximum(x * x + z * z, 1e-6)); d = (np.hypot(x, z / (1 + k * u)) - R) / np.sqrt(1 + dR * dR)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
