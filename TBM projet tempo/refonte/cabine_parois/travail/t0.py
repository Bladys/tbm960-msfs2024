import sys; sys.path[:0] = [sys.argv[1], sys.argv[1] + "/.."]
try:
    import cotes_fuselage as F, surface_fuselage as S; print("F S ok")
    import tolerie as T; print("T ok")
except Exception as e: print("err", repr(e))
