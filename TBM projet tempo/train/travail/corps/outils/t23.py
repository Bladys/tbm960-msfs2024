from tracef import *
im = Image.open(W + "/bas/tr_rear.jpg").convert("RGB"); print(im.size)
im.resize((1280, 960)).save(W + "/train/travail/corps/ref/t_23.jpg", quality=92)
