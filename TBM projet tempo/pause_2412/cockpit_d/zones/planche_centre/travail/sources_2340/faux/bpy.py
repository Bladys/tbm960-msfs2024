"""Leurre : permet d'essayer la geometrie hors de Blender (aucune fonction)."""
class _R:
    def __getattr__(self, n): return _R()
    def __call__(self, *a, **k): return _R()
    def __iter__(self): return iter(())
    def __contains__(self, x): return False
data = _R(); context = _R(); ops = _R(); types = _R()
