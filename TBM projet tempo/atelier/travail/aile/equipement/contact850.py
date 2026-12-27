from trc import *
import json
c = cam("n850"); print({k: v for k, v in json.load(open(ICI + "/cams.json"))["n850"].items() if k in ("w", "h", "local", "f")})
# n850_q = agrandissement 2,6 fois environ d'une zone de n850_pod ; retrouver l'echelle
from PIL import Image
a = Image.open("ref/n850_pod.jpg"); b = Image.open("ref/n850_q.jpg"); print(a.size, b.size)
