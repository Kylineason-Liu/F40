"""Print response applied to the 16-bit AgX negative.
Generate an ordinary 65-cube LUT. No spatial subject masks or clipping to pure red.
"""
from pathlib import Path
import sys
import numpy as np
def smooth(x,a,b):
    q=np.clip((x-a)/(b-a),0,1)
    return q*q*(3.-2.*q)
def print_stock(rgb,strength=.72):
    rgb=np.asarray(rgb,dtype=np.float64)
    r,g,b=rgb.T
    y=rgb@np.array((.238,.684,.078))
    # Silver toe and a continuous shoulder. Retain the colour of the
    # ambient light in black rubber, tarmac and reflected skies.
    yp=np.interp(y,[.0,.04,.09,.17,.33,.53,.76,.91,1.],[.014,.051,.094,.167,.344,.556,.777,.908,.978])
    imp=smooth(y,.009,.13)*smooth(y,.433,.104)
    light=smooth(y,.184,.842)
    # Lower dye density in the last stop. Keep foliage tonal separation.
    sat=(.935-.082*smooth(y,.623,.989)-.074*smooth(y,.141,.028))[:,None]
    cast=light[:,None]*[.013,.003,-.008]+imp[:,None]*[-.002,.003,.005]
    value=yp[:,None]+(rgb-y[:,None])*sat+cast
    d=r-np.maximum(g,b)
    primary=smooth(d,.053,.286)*smooth(r,.146,.416)
    orange=(g-b)/np.maximum(.035,r-np.minimum(g,b))
    primary*=smooth(np.abs(orange),.77,.22)
    # The warm primary bleeds slightly into both neighbouring dyes. Restore
    # a red hue to cool magenta reflections without forcing them to red.
    hot=primary*smooth(g,.125,.487)*smooth(r,.288,.71)
    value[:,0]+=primary*(.008+.041*d)*(1-r)**.57
    value[:,1]-=hot*.054
    value[:,2]-=hot*.061+primary*.57*(b-g+.012)
    value[:,1]+=primary*.148*(b-g)
    value+=((.72-strength)*(.39+.078*primary))[:,None]*(rgb-y[:,None])
    # Bound highlights with a gentle rolloff and give shadows a small toe.
    value=np.where(value>.872,.872+.124*(1.-np.exp(-np.maximum(value-.872,0.)/.135)),value)
    value=np.where(value<.027,.009+.018*np.exp(np.minimum(value-.027,0.)/.018),value)
    return np.clip(value,0.,1.)
def cube(file,strength=.72,n=65):
    b,g,r=np.mgrid[0:n,0:n,0:n]
    input=np.stack([r,g,b],axis=-1).reshape(-1,3).astype('f')/(n-1.)
    result=print_stock(input,strength)
    assert np.isfinite(result).all()
    with Path(file).open('w')as f:
        f.write('TITLE "Eifel / daylight print"\n')
        f.write('LUT_3D_SIZE '+str(n)+'\n')
        np.savetxt(f,result,fmt='%.6f')
if __name__=='__main__':cube(*sys.argv[1:2],strength=float(sys.argv[2]) if len(sys.argv)>2 else .72)

