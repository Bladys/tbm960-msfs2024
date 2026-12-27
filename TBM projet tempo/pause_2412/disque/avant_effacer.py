# avant d'effacer : raccourcis, liens multiples, et fichiers qui n'existent nulle part ailleurs
import os,sys
def va(d):
    J=[];M=0;N=0;S=0;pile=[d]
    while pile:
        for e in os.scandir(pile.pop()):
            s=e.stat(follow_symlinks=False)
            if e.is_symlink() or s.st_file_attributes&0x400: J.append(e.path); continue
            if e.is_dir(follow_symlinks=False): pile.append(e.path); continue
            N+=1; S+=s.st_size
            if os.stat(e.path).st_nlink>1: M+=1
    print(f"{S/1e9:6.2f} Go {N:6d} f. raccourcis {len(J)} {J[:2]} liens multiples {M}  {d}")
for d in sys.argv[1:]: va(d)
