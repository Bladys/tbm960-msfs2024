# photo et rendu cales sur la meme camera, cote a cote : <vues> <sortie> 
import sys
from PIL import Image
V, S = sys.argv[1:3]; R = "H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/ailerons/"
a = Image.open(R + "TBM930_N2PD_spoiler_G_leve_ferrure_int.jpg").convert("RGB"); r = Image.open(V + "/a_n2pd_int.png").convert("RGB")
b = r.crop((560, 120, 980, 330)).resize((1700, 850), Image.LANCZOS); P = Image.new("RGB", (1700, 1710), (255, 0, 0)); P.paste(a.resize((1700, 850)), (0, 0)); P.paste(b, (0, 860)); P.save(S + "/cmp_n2pd_int.png")
a = Image.open(R + "TBM930_N2PD_spoiler_G_leve_charniere_ext.jpg").convert("RGB"); print(a.size, r.size)
d = Image.open(R + "TBM940_DGA1372_spoiler_G_encoche.jpg").convert("RGB"); q = Image.open(V + "/a_dga_encoche.png").convert("RGB"); print(d.size, q.size)      # photo : 9 px par point de l'original, x 900 a 1090, y 1330 a 1450 ; rendu : 990 -> 900 ... 90 x 60 points sur 1350 x 900 : 15 px par point
c = d.crop(((912 - 900) * 9, (1360 - 1330) * 9, (972 - 900) * 9, (1400 - 1330) * 9)).resize((1350, 900), Image.LANCZOS); e = q.crop(((912 - 900) * 15, (1360 - 1350) * 15, (972 - 900) * 15, (1400 - 1350) * 15)).resize((1350, 900), Image.LANCZOS); P = Image.new("RGB", (1350, 1810), (255, 0, 0)); P.paste(c, (0, 0)); P.paste(e, (0, 910)); P.save(S + "/cmp_dga.png")
g = e.resize((60 * 3, 40 * 3), Image.BOX).resize((60, 40), Image.BOX).resize((1350, 900), Image.BICUBIC); P = Image.new("RGB", (1350, 1810), (255, 0, 0)); P.paste(c, (0, 0)); P.paste(g, (0, 910)); P.save(S + "/cmp_dga_flou.png")
