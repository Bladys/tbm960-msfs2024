from cam import *
p = np.load(W + "cam1b.npy"); s = np.load(W + "soleil.npy"); S = Scene(["FUSELAGE"], OUVERT, q=4096)
im, Q, Z = zone(S, p, (1490, 140, 1650, 230), 8, W + "u1_derive_haut.png", soleil=s, ombres=True, ss=1); noms(S, Q, .001)
a = Image.open(REF + "user_1.png").convert("RGB").crop((1490, 140, 1650, 230)).resize(im.size, Image.LANCZOS); planche([a, im], W + "u1_derive_haut_deux.png", 600)
im, Q, Z = zone(S, p, (1400, 380, 1560, 470), 8, W + "u1_derive_bas.png", soleil=s, ombres=True); noms(S, Q, .001)
a = Image.open(REF + "user_1.png").convert("RGB").crop((1400, 380, 1560, 470)).resize(im.size, Image.LANCZOS); planche([a, im], W + "u1_derive_bas_deux.png", 600)
# de plus pres : fente du bec de gouverne, cote gauche avant
im, Q, Z = rend(S, regarde((1.6, 2.75, -8.6), (0, 2.45, -9.62), .22), 1200, 800, W + "bec_derive.png", soleil=s, ombres=True, ss=2); noms(S, Q, .002)
im, Q, Z = rend(S, regarde((1.3, .85, -8.6), (0, .73, -9.3), .22), 1200, 800, W + "bas_gouverne.png", soleil=s, ombres=True, ss=2); noms(S, Q, .002)
