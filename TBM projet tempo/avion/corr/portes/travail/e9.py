from rempl import rempl
rempl("pieces_fus_porte_cabine.py", [
 ('eL = np.where(ar, lv * (1 - fb) + .13 * fb, eL); eC = np.where(ar, eL + .10, eC); e7 = np.where(ar, np.where(eL > 0, .26, e6 - .02), e7)',
  'eL = np.where(ar, lv, eL); eC = np.where(ar, eL + .10, eC); e7 = np.where(ar, e6 - .02, e7)          # dans le coin bas la levre reste au ras de la face : elle entre d\'un trait net dans le bord roule de la moquette'),
])
