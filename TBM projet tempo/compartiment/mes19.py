import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from mes17 import coupe, montre
montre("poutre centrale", "865d", dict(haut_cornière=[(100, 18), (900, 8), (1600, 10)], axe_charniere=[(100, 60), (900, 58), (1600, 62)], ligne_basse=[(100, 90), (900, 82), (1650, 92)], bas_ame=[(150, 118), (700, 112), (1300, 118)], trous=[(240, 100), (560, 100), (960, 100), (1400, 100)]), 0, (3.4, 2.0, 5.0))
montre("poutre centrale", "877", dict(haut_corniere=[(700, 312), (1000, 238), (1430, 150)], bas_corniere=[(700, 348), (1000, 275), (1430, 180)], bas_ame=[(700, 385), (900, 340)], trou=[(740, 400), (820, 400), (780, 388), (780, 412)]), 0, (3.4, 2.0))
