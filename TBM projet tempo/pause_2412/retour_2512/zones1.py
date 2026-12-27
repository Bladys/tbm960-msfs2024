from PIL import Image
S = "pause_2412/retour_2512/"; a = Image.open(S + "user_1.png")
def c(r, f, n): a.crop(r).resize(((r[2] - r[0]) * f, (r[3] - r[1]) * f), Image.LANCZOS).save(S + n)
c((60, 280, 520, 720), 3, "u1_nez.png"); c((1160, 130, 1800, 600), 2, "u1_queue.png"); c((690, 540, 1010, 760), 4, "u1_train.png")
