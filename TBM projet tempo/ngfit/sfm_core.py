import numpy as np
def rot(v):
    th=np.linalg.norm(v)+1e-15; k=v/th; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return np.eye(3)+np.sin(th)*K+(1-np.cos(th))*K@K
B=np.array([[0,1,0],[0,0,-1],[-1,0,0.]])
