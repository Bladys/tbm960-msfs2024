from rendu import *
b = Image.open(REF + "user_1.png").convert("RGB")
g = b.crop((796, 596, 860, 636)).resize((64 * 14, 40 * 14), Image.NEAREST); d = b.crop((884, 592, 940, 632)).resize((56 * 14, 40 * 14), Image.NEAREST); planche([g, d], W + "z_points.png", 560)
g = b.crop((520, 580, 720, 690)).resize((1000, 550), Image.NEAREST); d = b.crop((1000, 580, 1200, 690)).resize((1000, 550), Image.NEAREST); planche([g, d], W + "z_autour.png", 480)
