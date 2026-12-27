from cam import *
p = np.load(W + "cam1b.npy"); S = Scene(TOUT, OUVERT)
im, Q, Z = zone(S, p, (0, 100, 2000, 879), .8, W + "u1_nous.png", soleil=(-.45, .75, .5), ombres=True); a = Image.open(REF + "user_1.png").convert("RGB").crop((0, 100, 2000, 879)).resize(im.size, Image.LANCZOS); o = Image.new("RGB", (im.size[0], im.size[1] * 2 + 6), (255, 255, 255)); o.paste(a, (0, 0)); o.paste(im, (0, im.size[1] + 6)); o.save(W + "u1_deux.png")
im, Q, Z = zone(S, p, (840, 420, 940, 500), 10, W + "u1_blanc.png", soleil=(-.45, .75, .5)); noms(S, Q, .003)
a = Image.open(REF + "user_1.png").convert("RGB").crop((840, 420, 940, 500)).resize(im.size, Image.LANCZOS); planche([a, im], W + "u1_blanc_deux.png", 700)
