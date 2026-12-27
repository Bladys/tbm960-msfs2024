exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/jambe2/edite1.py", encoding="utf-8").read().split('ed("pieces_train_bas.py"')[0])
ed("pieces_train_corps.py", [
 ('''        for s in (1, -1): p = p + bavure(repere((s * X_BRAS, y, z), (s, 0, 0), UY), .22, .37, .10,''', '''        for s in (1, -1): p = p + bavure(repere((s * X_BRAS, y, z), (s, 0, 0), UY), .22, .37 if s < 0 else .335, .10,'''),
 ('''# a gauche les tetes sont noyees sous un dome de mastic [P] N330KT, N960DH [V]
        q = revolution([(.02, .335), (.14, .350), (.225, .325), (.272, .235), (.292, .10), (.295, 0)], 14, "mastic_noir", seuil=80); t = np.arctan2(q.v[:, 1], q.v[:, 0]); q.v[:, :2] *= (1 + .035 * np.sin(2 * t + 2.3 * k) + .02 * np.sin(3 * t + k))[:, None]; p = p + q.T(repere((X_BRAS, y, z), UX, UY))
    p = p + balaye([(.645, 16.70, -2.190), (.645, 16.46, -2.205), (.645, 16.22, -2.300), (.645, 16.04, -2.395)], [.02, .055, .060, .035], 6, "mastic_noir")
    p = p + balaye([(.555, 18.12, -2.150), (.555, 17.93, -2.108), (.555, 17.2, -2.112), (.555, 16.44, -2.122), (.555, 16.24, -2.226), (.555, 16.06, -2.320)], .036, 8, "mastic_noir", aplat=(2.75, 1.0, (1, 0, 0)))
''', '''# a gauche les tetes sont noyees sous un dome de mastic, de .65 de diametre [P] N330KT, N960DH [V]
        q = revolution([(.02, .320), (.14, .328), (.222, .310), (.272, .225), (.292, .10), (.295, 0)], 16, "mastic_noir", seuil=80); t = np.arctan2(q.v[:, 1], q.v[:, 0]); q.v[:, :2] *= (1 + .018 * np.sin(2 * t + 2.3 * k) + .012 * np.sin(3 * t + k))[:, None]; p = p + q.T(repere((X_BRAS, y, z), UX, UY))
    c = adouci([(16.74, -2.150), (16.44, -2.150), (16.08, -2.330), (16.06, -2.430), (16.18, -2.500), (16.50, -2.400), (16.66, -2.300)], [.01, .05, .05, .04, .02, .02, .02], 45)                  # le mastic remplit le coin entre le filet et le boulon du bas [V]
    p = p + bloc(c, X_BRAS - .05, X_BRAS + .060, .035, "mastic_noir").T(PYZ)
    p = p + balaye([(.555, 18.13, -2.165), (.555, 17.93, -2.108), (.555, 17.2, -2.112), (.555, 16.62, -2.112), (.555, 16.45, -2.128), (.555, 16.32, -2.186), (.555, 16.18, -2.258), (.555, 16.05, -2.325)], [.028] + [.036] * 5 + [.033, .015], 8, "mastic_noir", aplat=(2.75, 1.0, (1, 0, 0)))
'''),
])
