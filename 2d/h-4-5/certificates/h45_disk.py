import math, cmath, time
from collections import deque, defaultdict
import numpy as np

p,q=4,5
def cot(x): return math.cos(x)/math.sin(x)
R=math.acosh(cot(math.pi/p)*cot(math.pi/q)); rho=math.tanh(R/2)
def mat_norm(M):
    M=np.array(M,dtype=complex); sc=np.max(np.abs(M))
    if sc: M=M/sc
    for z in M.flat:
        if abs(z)>1e-13:
            M=M*np.exp(-1j*cmath.phase(z)); break
    return M

def mmul(A,B): return mat_norm(np.array(A)@np.array(B))
def minv(A): return mat_norm(np.linalg.inv(np.array(A)))
def mob(M,z):
    a,b=M[0]; c,d=M[1]; return (a*z+b)/(c*z+d)
def phi_m(m): return mat_norm([[1,-m],[-np.conj(m),1]])
def hyp_midpoint(a,b):
    P=phi_m(a); w=mob(P,b); rr=math.tanh(0.5*math.atanh(abs(w))); u=rr*w/abs(w)
    return mob(minv(P),u)
def halfturn(m):
    P=phi_m(m); return mmul(mmul(minv(P),[[-1,0],[0,1]]),P)
verts=[rho*cmath.exp(1j*(math.pi/4+k*math.pi/2)) for k in range(4)]
rmat=mat_norm([[1j,0],[0,1]]); rinv=minv(rmat)
mid=hyp_midpoint(verts[0],verts[1]); emat=halfturn(mid)
g=[mmul(mmul(np.linalg.matrix_power(rmat,i),emat),np.linalg.matrix_power(rinv,i)) for i in range(4)]
I=mat_norm(np.eye(2))
def center_key(T,nd=10):
    z=mob(T,0); return (round(float(z.real),nd),round(float(z.imag),nd))

