"""aile officielle : trapeze de reference b=12.161, c0=1.8421, ct=1.120 a y=6.0805 ; quart de corde droit au bras 4.7695 ; diedre 6.5 ; calage 2 ; RA 16-43 -> RA 13.3-43 (NACA 430xx)"""
import numpy as np
from naca5 import naca430
YB=6.0805; C0=1.120/.608; S=(C0-1.120)/YB; Q=4.392+.25*1.510
c=lambda y:C0-S*np.asarray(y,float); LE=lambda y:Q-.25*c(y); TE=lambda y:Q+.75*c(y)
def tc(y,yr=.65,lin='epaisseur'):
    """epaisseur relative : interpolation lineaire de l'epaisseur ABSOLUE entre l'emplanture (yr) et le bout (surface reglee)"""
    er,eb=.16*c(yr),.133*c(YB); e=er+(eb-er)*(np.asarray(y,float)-yr)/(YB-yr); return e/c(y) if lin=='epaisseur' else .16+(.133-.16)*(np.asarray(y,float)-yr)/(YB-yr)
def section(y,diedre=6.5,calage=2.0,zq0=0.,n=241):
    """(bras, z) de l'extrados et de l'intrados a l'envergure y ; z du quart de corde = zq0 + y tan(diedre) ; calage : bord d'attaque leve, autour du quart de corde"""
    x=(1-np.cos(np.linspace(0,np.pi,n)))/2; xu,zu,xl,zl,_=naca430(tc(y),x); C=float(c(y)); g=np.radians(calage); z0=zq0+y*np.tan(np.radians(diedre))
    f=lambda X,Z:(Q+C*((X-.25)*np.cos(g)+Z*np.sin(g)),z0+C*(-(X-.25)*np.sin(g)+Z*np.cos(g))); return f(xu,zu),f(xl,zl)
