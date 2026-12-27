from PIL import Image; import numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/photo/"
def m(n, x, y, r=8):
    a = np.asarray(Image.open(D + n + ".png").convert("RGB"), float)[y - r:y + r, x - r:x + r].reshape(-1, 3); return np.round(np.median(a, 0)).astype(int).tolist()
for n, L in dict(steer1_20=[(330, 200), (560, 150)], steer1_21=[(300, 330), (150, 420)], steer1_01=[(470, 120), (200, 330), (760, 330)], steer2_10=[(400, 350), (300, 350)], steer2_21=[(400, 300), (500, 350)], steer3_00=[(400, 300)], steer3_20=[(400, 330)], steer4_00=[(475, 345)], steer4_01=[(400, 280)], steer4_11=[(700, 300)], caps_00=[(230, 330), (490, 90)]).items():
    print(n, [m(n, *p) for p in L])
