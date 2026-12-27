import sys
from PIL import Image
out, n, larg = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = [Image.open(f).convert("RGB") for f in sys.argv[4:]]; L = [i.resize((larg, int(i.height * larg / i.width)), Image.LANCZOS) for i in L]; h = max(i.height for i in L); r = -(-len(L) // n); P = Image.new("RGB", (n * larg, r * h))
for k, i in enumerate(L): P.paste(i, ((k % n) * larg, (k // n) * h))
P.save(out, quality=88)
