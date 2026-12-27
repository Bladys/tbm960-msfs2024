import sys
try:
    import openvdb as v; print("openvdb",v.LIBRARY_VERSION)
except Exception as e: print("openvdb absent",e)
try:
    import pyopenvdb as v; print("pyopenvdb",v.LIBRARY_VERSION)
except Exception as e: print("pyopenvdb absent",e)
import numpy; print("numpy",numpy.__version__)
try:
    import scipy; print("scipy",scipy.__version__)
except Exception as e: print("scipy absent")
