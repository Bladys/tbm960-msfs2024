# -*- coding: utf-8 -*-
"""File d'attente des outils communs : cinq Blender du fuselage a la fois au plus, et seulement s'il reste assez de memoire.
La machine sert aussi a son proprietaire : on attend son tour au lieu de la saturer. Place rendue a la fin du programme ; place d'un programme mort reprise."""
import os, sys, time, atexit, ctypes
ICI = os.path.dirname(os.path.abspath(__file__)); DOS = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/places"; PLACES = int((open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/nombre.txt").read().split() or ["4"])[0]) if os.path.exists("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/nombre.txt") else 4; LIBRE_MO = 1800; ENGAGE_MO = 3000


class _Etat(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]


def memoire():
    """(memoire physique disponible, engagement encore possible), en Mo"""
    e = _Etat(); e.dwLength = ctypes.sizeof(e); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e)); return e.ap / 1048576, e.apf / 1048576


def vivant(pid):
    k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
    if not h: return False
    c = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(c)); k.CloseHandle(h); return c.value == 259


def entre(maxi=420):
    """Attend une place ; rend le temps passe. Au bout de maxi secondes, passe quand meme."""
    t0 = time.time(); os.makedirs(DOS, exist_ok=True); prise = None
    while prise is None and time.time() - t0 < maxi:
        ap, apf = memoire()
        if ap > LIBRE_MO and apf > ENGAGE_MO:
            for i in range(PLACES):
                f = os.path.join(DOS, ".place%d" % i)
                try:
                    if os.path.exists(f):
                        p = open(f).read().strip()
                        if (p.isdigit() and not vivant(p)) or time.time() - os.path.getmtime(f) > 1500: os.remove(f)
                    d = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(d, str(os.getpid()).encode()); os.close(d); prise = f; break
                except OSError:
                    pass
        if prise is None: time.sleep(2.0)
    if prise:
        def rend():
            try:
                if open(prise).read().strip() == str(os.getpid()): os.remove(prise)
            except OSError:
                pass
        atexit.register(rend)
    t = time.time() - t0
    if t > 5: print("file d'attente : %.0f s" % t, flush=True)
    return t


entre()
_a = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/annonce.txt"      # mot du coordinateur a tous les ateliers
if os.path.exists(_a): print(open(_a, encoding="utf-8").read().strip(), flush=True)
