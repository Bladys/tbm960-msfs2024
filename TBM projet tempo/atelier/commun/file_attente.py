# -*- coding: utf-8 -*-
"""File d'attente des outils de l'atelier : quelques Blender a la fois au plus (atelier/places/nombre.txt), et seulement s'il reste assez de memoire.
La machine sert aussi a son proprietaire : on attend son tour au lieu de la saturer. Place rendue a la fin du programme ; place d'un programme mort reprise."""
import os, sys, time, atexit, ctypes
ATELIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DOS = os.path.join(ATELIER, "places")
LIBRE_MO, ENGAGE_MO = int(os.environ.get("LIBRE_MO", 2500)), int(os.environ.get("ENGAGE_MO", 5200))


class _Etat(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ("tp", "ap", "tpf", "apf", "tv", "av", "aev")]


def places():
    try: return max(1, int(open(os.path.join(DOS, "nombre.txt")).read().split()[0]))
    except (OSError, ValueError, IndexError): return 4


def memoire():
    """(memoire physique disponible, engagement encore possible), en Mo"""
    e = _Etat(); e.dwLength = ctypes.sizeof(e); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(e)); return e.ap / 1048576, e.apf / 1048576


def vivant(pid):
    k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
    if not h: return False
    c = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(c)); k.CloseHandle(h); return c.value == 259


def prend(prefixe, nombre, maxi=420, memoire_=True, pas=2.0):
    """attend une place ; rend le fichier de la place (None au bout de maxi secondes : on passe quand meme)."""
    t0 = time.time(); os.makedirs(DOS, exist_ok=True)
    while time.time() - t0 < maxi:
        ap, apf = memoire()
        if not memoire_ or (ap > LIBRE_MO and apf > ENGAGE_MO):
            for i in range(nombre() if callable(nombre) else nombre):
                f = os.path.join(DOS, "%s%d" % (prefixe, i))
                try:
                    if os.path.exists(f):
                        p = open(f).read().strip()
                        if (p.isdigit() and not vivant(p)) or (not p and time.time() - os.path.getmtime(f) > 30) or time.time() - os.path.getmtime(f) > 3000: os.remove(f)
                    d = os.open(f, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(d, str(os.getpid()).encode()); os.close(d); return f
                except OSError:
                    pass
        time.sleep(pas)
    return None


def rend(f):
    try:
        if f and open(f).read().strip() == str(os.getpid()): os.remove(f)
    except OSError:
        pass


def entre(maxi=420):
    t0 = time.time(); f = prend(".place", places, maxi)
    if f: atexit.register(rend, f)
    t = time.time() - t0
    if t > 5: print("file d'attente : %.0f s" % t, flush=True)
    return t


if not os.environ.get("SANS_FILE"): entre()
_a = os.path.join(DOS, "annonce.txt")                                             # mot du coordinateur a tous les ateliers
if os.path.exists(_a): print(open(_a, encoding="utf-8").read().strip(), flush=True)
