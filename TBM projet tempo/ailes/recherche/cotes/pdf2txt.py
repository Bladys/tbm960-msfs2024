import warnings; warnings.filterwarnings('ignore')
import fitz,sys
d=fitz.open(sys.argv[1])
o=open(sys.argv[2],'w',encoding='utf-8')
for i in range(len(d)):
    o.write('===== pdf page %d =====\n'%(i+1)); o.write(d[i].get_text()); o.write('\n')
print(len(d))
