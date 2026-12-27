from rendu import *
a = Image.open(REF + "930_1_profil_gauche.png").convert("RGB"); print(a.size)
a.crop((640, 600, 960, 830)).resize((1280, 920), Image.NEAREST).save(W + "z930_sol.png")
b = Image.open(REF + "user_1.png").convert("RGB"); b.crop((760, 560, 960, 700)).resize((1400, 980), Image.NEAREST).save(W + "z1_sol.png")
