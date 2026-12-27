from cam import *
S = Scene(["FUSELAGE", "CAPOT"], OUVERT)
im, Q, Z = zone(S, p1, (840, 400, 960, 520), 8, W + "blanc_sans_aile.png"); noms(S, Q, .004)
a = Image.open(REF + "user_1.png").convert("RGB").crop((840, 400, 960, 520)).resize((960, 960), Image.LANCZOS); planche([a, im], W + "blanc_deux.png", 800)
# point du fuselage vu au pixel (885, 463)
q = (int((885 - 840) * 8), int((463 - 400) * 8)); print("pixel", q, S.pieces[Q[q[1], q[0]]]["mat"] if Q[q[1], q[0]] >= 0 else None, "point", (p1[:3] + rayon(p1, 885, 463) * Z[q[1], q[0]]).round(3))
