import re,sys
src=open(sys.argv[1]).read()
src=src.replace("K=2; im=","K=10; im=").replace("im.save(sys.argv[4])","im.crop((590*K-0,200*K,690*K,345*K)).save(sys.argv[4]+'_near_up.png'); im.crop((515*K,410*K,600*K,565*K)).save(sys.argv[4]+'_near_lo.png'); im.crop((35*K,50*K,135*K,155*K)).save(sys.argv[4]+'_far_up.png'); im.crop((35*K,195*K,110*K,305*K)).save(sys.argv[4]+'_far_lo.png')")
sys.argv=[sys.argv[1]]+sys.argv[2:]
exec(compile(src,'ov','exec'))
