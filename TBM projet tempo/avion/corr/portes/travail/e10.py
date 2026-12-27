from rempl import rempl
rempl("pieces_fus_porte_pilote.py", [
 ('for i, v in enumerate(w)], 1) for w in (np.full(5, -99.0), np.full(5, 99.0))]\n'
  '        for _ in range(4 if k else 0):                                                   # ecarts des pans lus la ou commence chaque conge, et non au bout du pan : pas de marche entre le pan et le conge\n'
  '            ce = [np.stack([EC[1][:, j - 1] - R[:, j], EC[0][:, j] - R[:, j]], 1) @ MI5[j].T + S5[j] for j in range(5)]; EC = [np.stack([e(i, (ce[(i + b) % 5] - S5[i]) @ T5[i])[0] for i in range(5)], 1) for b in (0, 1)]\n'
  '        p, W_ = tranche5(q, E, EC, R);',
  'for i, v in enumerate(w)], 1) for w in (np.full(5, -99.0), np.full(5, 99.0))]; p, W_ = tranche5(q, E, EC, R);'),
])
