import sys,shutil,fitz
src,name=sys.argv[1],sys.argv[2]
shutil.copy(src,'pdf/%s.pdf'%name)
d=fitz.open('pdf/%s.pdf'%name)
with open('pdf/%s.txt'%name,'w',encoding='utf-8') as f:
    for i,p in enumerate(d,1):
        f.write('\n===== page %d =====\n'%i); f.write(p.get_text())
print(name,len(d),'pages')
