class _O:
    def __getattr__(self, n): return lambda *a, **k: None
ops = _O()
def new(): raise RuntimeError("bmesh absent hors de Blender")
