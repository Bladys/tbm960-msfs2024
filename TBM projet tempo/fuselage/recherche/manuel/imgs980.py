import fitz,sys,warnings
warnings.filterwarnings('ignore')
A=r'C:/Users/Rays/.claude/projects/H--TBM-980-TBM-960/ad593b84-57c0-4319-bc90-a8f67d28efc5/tool-results/webfetch-1797937428221-go7cm9.pdf'
B=r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf'
out=r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/manuel/'
import hashlib
for tag,f,pages in (('980',A,(12,13,640)),('960',B,(12,13,609,610))):
    d=fitz.open(f)
    for n in pages:
        for im in d[n-1].get_images(full=True):
            e=d.extract_image(im[0]); nm=f'emb{tag}_{n}_{im[0]}.{e["ext"]}'
            open(out+nm,'wb').write(e['image'])
            print(tag,n,im[0],e['width'],e['height'],e['ext'],len(e['image']),hashlib.md5(e['image']).hexdigest()[:10],[tuple(round(v,1) for v in r) for r in d[n-1].get_image_rects(im[0])])
