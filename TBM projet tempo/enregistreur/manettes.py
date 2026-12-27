"""manettes.py : lit les axes de toutes les manettes branchees (winmm), en pour cent autour du centre"""
import ctypes as C,time
from ctypes import wintypes as W
class CAPS(C.Structure): _fields_=[('mid',W.WORD),('pid',W.WORD),('n',W.WCHAR*32)]+[(k,W.UINT) for k in 'xa xb ya yb za zb nb pa pb ra rb ua ub va vb caps ma na mb'.split()]+[('rk',W.WCHAR*32),('ov',W.WCHAR*260)]
class INFO(C.Structure): _fields_=[(k,W.DWORD) for k in 'size flags X Y Z R U V but nb pov r1 r2'.split()]
w=C.windll.winmm
for i in range(16):
    c=CAPS(); f=INFO(); f.size=C.sizeof(INFO); f.flags=0xFF
    if w.joyGetPosEx(i,C.byref(f)): continue
    w.joyGetDevCapsW(i,C.byref(c),C.sizeof(c)); s=[]
    for _ in range(3): w.joyGetPosEx(i,C.byref(f)); s.append(' '.join(f"{a}={(getattr(f,a)-32767.5)/327.675:+.1f}" for a in 'XYZRUV')); time.sleep(.4)
    print(i,f"vid {c.mid:04x} pid {c.pid:04x} axes {c.na}",c.n); print('   ','\n    '.join(s))
