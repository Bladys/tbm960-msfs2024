# -*- coding: utf-8 -*-
"""memoire.py : plafond de memoire du processus. Une allocation de trop echoue (ou ferme ce Blender) au lieu de bloquer le PC. Pose tout seul par atelier.py ; limite(go) pour changer, une seule fois par processus."""
import sys
_J = []


def limite(go=5.0):
    if _J or sys.platform != "win32": return bool(_J)
    import ctypes as C
    from ctypes import wintypes as W

    class BASE(C.Structure): _fields_ = [("a", C.c_int64), ("b", C.c_int64), ("LimitFlags", W.DWORD), ("c", C.c_size_t), ("d", C.c_size_t), ("e", W.DWORD), ("f", C.c_size_t), ("g", W.DWORD), ("h", W.DWORD)]

    class IO(C.Structure): _fields_ = [(n, C.c_uint64) for n in "abcdef"]

    class EXT(C.Structure): _fields_ = [("Base", BASE), ("Io", IO), ("ProcessMemoryLimit", C.c_size_t), ("i", C.c_size_t), ("j", C.c_size_t), ("k", C.c_size_t)]
    k = C.WinDLL("kernel32", use_last_error=True); k.CreateJobObjectW.restype = W.HANDLE; k.CreateJobObjectW.argtypes = [C.c_void_p, W.LPCWSTR]; k.GetCurrentProcess.restype = W.HANDLE; k.SetInformationJobObject.argtypes = [W.HANDLE, C.c_int, C.c_void_p, W.DWORD]; k.AssignProcessToJobObject.argtypes = [W.HANDLE, W.HANDLE]
    j = k.CreateJobObjectW(None, None); e = EXT(); e.Base.LimitFlags = 0x100; e.ProcessMemoryLimit = int(go * 2 ** 30)
    if not j or not k.SetInformationJobObject(j, 9, C.byref(e), C.sizeof(e)) or not k.AssignProcessToJobObject(j, k.GetCurrentProcess()): print("plafond de memoire non pose (erreur %d)" % C.get_last_error(), flush=True); return False
    _J.append(j); return True
