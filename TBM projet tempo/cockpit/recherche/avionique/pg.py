import re,sys
t=open('C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim_txt.txt',encoding='utf8').read()
pages=re.split(r'===== pdf page (\d+) =====',t)
d={}
for i in range(1,len(pages),2):
    d[int(pages[i])]=pages[i+1]
if __name__=='__main__':
    a=int(sys.argv[1]);b=int(sys.argv[2]) if len(sys.argv)>2 else a
    for p in range(a,b+1):
        tx=d.get(p,'')
        tx='\n'.join(l for l in tx.split('\n') if l.strip() and 'DO NOT USE FOR FLIGHT' not in l and l.strip() not in ("Pilot's Information Manual",))
        print(f'--- pdf {p} ---'); print(tx)
