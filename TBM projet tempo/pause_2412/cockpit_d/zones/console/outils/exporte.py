# -*- coding: utf-8 -*-
"""exporte.py : ecrit les pieces des deux niveaux pour Blender (qui n'a pas scipy) : brouillon/pieces_0.npz, pieces_1.npz et valeurs.json"""
import json, sys, numpy as np, os
import fixes as FX, mobiles as MO, cotes as CO
B = os.path.dirname(os.path.abspath(__file__)) + "/../brouillon/"
def ecrit(N):
    A, J = {}, []
    for k, (p, M, par) in [(k, (p, M, None)) for k, (p, M) in FX.toutes(N).items()] + list(MO.toutes(N).items()):
        fins = sorted(set(p.m)); A[k + "|v"] = np.asarray(p.v, np.float64); A[k + "|n"] = np.array([len(f) for f in p.f], np.int32); A[k + "|f"] = np.array([i for f in p.f for i in f], np.int32); A[k + "|u"] = np.array([c for u in p.uv for c in u], np.float64); A[k + "|m"] = np.array([fins.index(x) for x in p.m], np.int32); A[k + "|M"] = np.asarray(M, np.float64); J.append([k, par, fins])
    A["__j"] = np.frombuffer(json.dumps(J).encode(), np.uint8); np.savez(B + "neuf_%d.npz" % N, **A); os.replace(B + "neuf_%d.npz" % N, B + "pieces_%d.npz" % N); print("niveau", N, len(J), "pieces", sum(int((A[k[0] + "|n"] - 2).sum()) for k in J), "triangles")
if __name__ == "__main__":
    for N in map(int, sys.argv[1:] or ["0", "1"]): ecrit(N)
    json.dump(dict(TH_IDLE=CO.TH_IDLE, TH_MAX=CO.TH_MAX, TH_REV=CO.TH_REV, TH_SILLON=MO.TH_SILLON, ANG_V=MO.ANG_V, PIV=CO.PIV.tolist(), A_VOLETS=MO.m_volets()[:3, 3].tolist(), A_VOLANT=MO.m_volant()[:3, 3].tolist(), A_AIL=MO.m_ailerons()[:3, 3].tolist(), EV=CO.EV.tolist(), EN=CO.EN.tolist(), N_AVANT=(CO.M_AVANT[:3, 2] * CO.MM).tolist(), A_GARDE=MO.m_garde()[:3, 3].tolist(), M_PLUME=MO.m_plume().tolist(), N_FACE=(CO.M_FACE[:3, 2] * CO.MM).tolist(), O_FACE=CO.M_FACE[:3, 3].tolist(), P_DER=MO.sol(*MO.P_DER)[:3, 3].tolist(), P_POMPE=MO.sol(*MO.P_POMPE)[:3, 3].tolist(), P_SANGLE=MO.sol(MO.X_SG, MO.Y_SG[0])[:3, 3].tolist(), V_VOL=CO.V_VOL, CHEMIN_V=CO.CHEMIN_V, V_AXE_V=CO.V_AXE_V, N_AXE_V=CO.N_AXE_V, SOL_L=MO.SOL_L, SOL_H=MO.SOL_H, U_TIGE=CO.U_TIGE), open(B + "valeurs.json", "w"))
