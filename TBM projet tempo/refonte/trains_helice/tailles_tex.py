import os; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"
for d in ("texture", "texture.RAYSTUDIO_N530VX"):
    for f in sorted(os.listdir(P + d)):
        if f.endswith(".png") and any(k in f for k in ("TRAIN", "SOUTE", "ROUE", "HELICE", "CONE", "CALES", "TABLETTE", "VOILURE", "AILE_ETIQ")):
            i = Image.open(P + d + "/" + f); print(d[-8:], f, i.size, i.mode, round(os.path.getsize(P + d + "/" + f) / 1e6, 1), "Mo")
