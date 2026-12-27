import inspect
from vus import *
print(inspect.getsourcefile(regarde)); print(inspect.getsource(regarde)[:900]); print(inspect.getsource(net)[:700]); k = regarde((1., 2., 3.), (0., 0., 0.), .5); print(np.round(k, 3))
