class _X:
    def __getattr__(self,k): return _X()
    def __call__(self,*a,**k): return _X()
data=_X(); ops=_X(); context=_X(); types=_X(); app=_X()
