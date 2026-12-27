import numpy as np
from PIL import Image
a=np.asarray(Image.open('v12.png').convert('RGB')).astype(float); L=a.min(axis=2)
b=np.asarray(Image.open('v13.png').convert('RGB')).astype(float); M=b.min(axis=2)
np.set_printoptions(linewidth=220,precision=0,suppress=True)
print('v12 tip rows 158-170, cols 18-32'); print(L[158:171,18:32])
print('v12 tail end cols 590-606 rows 112-130'); print(L[112:130,590:606])
print('v12 ground col 300 rows 232-252',L[232:252,300]); print('col 560',L[232:252,560])
print('v12 fin top rows 4-14 cols 548-594 step4'); print(L[4:14,548:596:4])
print('v13 tip rows 104-114 cols 311-323'); print(M[104:115,311:323])
print('v13 tail end rows 612-626 cols 309-321'); print(M[612:626,309:321])
