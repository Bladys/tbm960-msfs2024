# -*- coding: utf-8 -*-
"""Lance Blender en priorite la plus basse et surveille la memoire : arrete CE rendu (lui seul, par son numero) si la memoire libre passe sous le seuil. rendre_cpu.py <seuil Go> <duree maxi s> <commande ...>"""
import ctypes as C, ctypes.wintypes as W, os, subprocess, sys, time


class MS(C.Structure): _fields_ = [("n", W.DWORD), ("charge", W.DWORD)] + [(k, C.c_ulonglong) for k in ("total", "libre", "tp", "lp", "tv", "lv", "le")]
class PM(C.Structure): _fields_ = [("cb", W.DWORD), ("f", W.DWORD)] + [(k, C.c_size_t) for k in ("pic", "ws", "a", "b", "c", "d", "commit", "piccommit")]


def libre(): m = MS(); m.n = C.sizeof(m); C.windll.kernel32.GlobalMemoryStatusEx(C.byref(m)); return m.libre / 2 ** 30


seuil, duree = float(sys.argv[1]), float(sys.argv[2]); print("memoire libre au depart %.1f Go" % libre(), flush=True)
if libre() < seuil + 1.6: sys.exit("pas assez de memoire pour commencer")
p = subprocess.Popen(sys.argv[3:], stdin=subprocess.DEVNULL, creationflags=0x40, env=dict(os.environ, RS_CPU="1")); t = time.time(); mini, pic = 99., 0.; f = C.windll.psapi.GetProcessMemoryInfo; f.argtypes = (W.HANDLE, C.c_void_p, W.DWORD); print("PID", p.pid, flush=True)
while p.poll() is None:
    time.sleep(1); m = libre(); mini = min(mini, m); q = PM(); q.cb = C.sizeof(q)
    if f(int(p._handle), C.byref(q), q.cb): pic = max(pic, q.pic / 2 ** 30)
    if m < seuil or time.time() - t > duree: print("ARRET de mon rendu : memoire libre %.2f Go, %.0f s" % (m, time.time() - t), flush=True); p.kill(); p.wait(); sys.exit(3)
print("code %d, %.0f s, pic du rendu %.2f Go, memoire libre mini %.2f Go" % (p.returncode, time.time() - t, pic, mini)); sys.exit(p.returncode)
