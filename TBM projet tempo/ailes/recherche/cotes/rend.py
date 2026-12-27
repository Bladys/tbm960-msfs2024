import warnings; warnings.filterwarnings('ignore')
import fitz,sys
d=fitz.open(sys.argv[1]); z=float(sys.argv[3]); pre=sys.argv[4]
for p in [int(x) for x in sys.argv[2].split(',')]:
    pg=d[p-1]
    m=fitz.Matrix(z,z)
    pg.get_pixmap(matrix=m).save('%s_p%03d.png'%(pre,p))
    print(p,pg.rect)
