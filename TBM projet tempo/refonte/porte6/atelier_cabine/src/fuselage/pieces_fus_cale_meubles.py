# meubles de cabine cales sur S, sans les pieces que pieces6_cabine remplace (apercu : ce que donnera l'assemblage avec cale_meubles() et retire())
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import pieces6_cabine as C
ME = C._meubles(); DECORS, LIGNES, FEUX = ME.DECORS, ME.LIGNES, ME.FEUX
def pieces(): return C.retire("cabine_meubles", ME.pieces(), DECORS)
