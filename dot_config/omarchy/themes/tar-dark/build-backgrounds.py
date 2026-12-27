"""Renders the layered Tar Dark backgrounds (PNG; convert to WebP with magick -quality 93).

uv run --with numpy --with pillow --with scipy python build-backgrounds.py OUTDIR [folds|twist|canyon|dots ...]
"""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom
W,H,SS=3072,1920,2
w,h=W*SS,H*SS
hexc=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)],np.float32)
lin=lambda c:c**2.2
BG,RULE,INK,ACC=[lin(hexc(c)) for c in('#070809','#26272a','#f3f0e8','#f06a44')]
WARM=lin(hexc('#2b2a28'))
Y,X=np.mgrid[0:h,0:w].astype(np.float32); X=(X+.5)/h; Y=(Y+.5)/h; A=w/h
px=1/h
def blur_mask(a,r,off):
    s=a[::8,::8]; s=gaussian_filter(s,r*h/8,mode='nearest')
    dy,dx=int(off[1]*h/8),int(off[0]*h/8)
    p=max(abs(dy),abs(dx))+1; s=np.pad(s,p,mode='edge')
    s=s[p-dy:p-dy+h//8,p-dx:p-dx+w//8]
    return zoom(s,8,order=1,grid_mode=True,mode='nearest')
class Scene:
    def __init__(s,base): s.c=np.broadcast_to(base,(h,w,3)).astype(np.float32).copy()
    def layer(s,d,col,shade=1.,off=(.006,.012),dark=.92,edge=.35):
        """d: signed distance in screen heights, positive inside the sheet"""
        a=np.clip(d/px/1.5+.5,0,1)
        sh=.55*blur_mask(a,.006,(off[0]*.4,off[1]*.4))+.45*blur_mask(a,.028,off)
        s.c*=(1-dark*sh)[...,None]
        lit=shade*(1+edge*np.exp(-np.maximum(d,0)/.0016)+.25*np.exp(-np.maximum(d,0)/.03))
        s.c+= a[...,None]*((lit[...,None] if np.ndim(lit) else lit)*col-s.c)
def save(c,name,out):
    c=c.reshape(H,SS,W,SS,3).mean((1,3))
    c=np.clip(c,0,1)**(1/2.2)*255
    r=np.random.default_rng(1); c=c+(r.random((H,W,1))-r.random((H,W,1)))*.8
    Image.fromarray(np.clip(c+.5,0,255).astype(np.uint8)).save(f'{out}/{name}.png')
def curve_d(g):  # sheet to the right of x=g(y)
    return (X-g)/np.sqrt(1+(np.gradient(g[:,0])/px)**2)[:,None]

def folds():
    s=Scene(BG*.9); y=Y[:,:1]
    light=.55+.6*np.clip(1-Y*.7,0,1)
    n=17                               # far cluster, sheets fall away to the right
    for i in range(n):
        t=i/(n-1)
        e=t**1.15
        a=1.72-.10*np.sin(3.1*y+.4)+.16*np.sin(5.2*y+2.2)*(.4+e)
        b=.80+.30*y+.09*np.sin(6.0*y+.6)
        g=a+(b-a)*e
        s.layer(-curve_d(g),RULE*(.18+.32*t),light,off=(.010,.006))
    n=14
    for i in range(n):                 # near cluster, fanning from the lower edge
        t=i/(n-1)
        a=.98+.34*(y-.5)+.13*np.sin(4.0*y+1.0)
        b=.30+.92*y**2.1+.03*np.sin(5*y)
        g=a+(b-a)*t**.9
        col=ACC*.34 if i==4 else WARM*(.30+.42*t)
        s.layer(-curve_d(g),col,light,off=(.012,.004))
    return s.c

def poly(cx,cy,r,rot,n,rad):
    x,y=X-cx,Y-cy; an=np.pi/n
    d=np.full_like(X,-9)
    for k in range(n):
        q=rot+2*np.pi*k/n; d=np.maximum(d,x*np.cos(q)+y*np.sin(q)-(r-rad))
    # rounded corners through a smooth maximum
    k_=rad*.6+1e-4; m=0
    for k in range(n):
        q=rot+2*np.pi*k/n; m=m+np.exp(np.clip((x*np.cos(q)+y*np.sin(q)-(r-rad)-d)/k_,-40,0))
    return d+k_*np.log(m)-rad

def twist():
    s=Scene(BG*.25); n=46; cx,cy=A*.60,.47
    for i in range(n):                 # deepest first, each sheet has a larger opening
        t=i/(n-1); r=.012*(1.115**i)
        rot=-1.9+i*.098
        d=poly(cx,cy,r,rot,3,r*.05)
        ang=np.arctan2(Y-cy,X-cx)
        light=.62+.38*np.cos(ang+2.2)
        col=ACC*.36 if i==24 else RULE*(.10+.80*t**1.3)
        s.layer(d,col,light,off=(.004+.008*t,.006+.012*t),dark=.85)
    return s.c

def canyon():
    x,y=X-.1,Y
    u=x+.16*np.sin(2.3*y+1.1*x+.5); v=y+.13*np.sin(2.1*x+.7)
    f=.55*np.sin(2.0*u-1.3*v+.6)+.40*np.sin(1.3*u+3.1*v+1.9)+.20*np.sin(3.7*u-2.2*v+4.)+.42*(x-.75)-1.6*np.exp(-((X-A)**2+Y**2)/.12)*-1
    gy,gx=np.gradient(f); g=np.sqrt(gx*gx+gy*gy)/px+.12
    lo,hi=np.percentile(f,4),np.percentile(f,93); n=20
    s=Scene(BG*.3)
    for i in range(n):
        t=i/(n-1); d=(f-(lo+(hi-lo)*t))/g
        col=ACC*.34 if i==3 else RULE*(1-t)*.12+WARM*(.08+.66*t**1.2)
        s.layer(d,col,.7+.35*(1-Y),off=(.007,.013))
    return s.c

def dots():
    P=16; gw,gh=W//P,H//P                       # one ray per dot
    j,i=np.mgrid[0:gh,0:gw]; ux=((i+.5)*P-W*.60)/H; uy=((j+.5)*P-H*.5)/H
    o=np.stack([ux,uy,np.full(ux.shape,-3.)],-1)*1.; dr=np.array([0,0,1.])
    a,b=.72,.5
    Rx=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])
    Rz=np.array([[np.cos(b),-np.sin(b),0],[np.sin(b),np.cos(b),0],[0,0,1]]); R=Rx@Rz
    def sdf(p):                                 # triangular bar bent into a ring with a twist
        q=p@R; th=np.arctan2(q[...,1],q[...,0]); cx=np.hypot(q[...,0],q[...,1])-.36; cz=q[...,2]
        rot=th*4/3+.5; m=-9
        for k in range(3):
            z=rot+2*np.pi*k/3; m=np.maximum(m,cx*np.cos(z)+cz*np.sin(z)-.043)
        return m*.6
    t=np.zeros(ux.shape)
    for _ in range(220): t+=np.clip(sdf(o+t[...,None]*dr),-.02,.05)
    p=o+t[...,None]*dr; hit=np.abs(sdf(p))<.002
    e=1e-3; N=np.stack([sdf(p+e*v)-sdf(p-e*v) for v in np.eye(3)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9
    L=np.array([-.35,-.62,-.70]); L/=np.linalg.norm(L)
    lum=np.where(hit,.05+.95*np.clip(N@L,0,1)**1.2,0)
    q=p@R; th=np.arctan2(q[...,1],q[...,0]); hot=hit&(np.abs(th+2.2)<.30)
    c=np.broadcast_to(BG*.5,(h,w,3)).astype(np.float32).copy(); PS=P*SS
    yy,xx=np.mgrid[0:PS,0:PS]+.5-PS/2; rr=np.hypot(xx,yy)
    for jj,ii in zip(*np.nonzero(hit)):
        l=lum[jj,ii]; r=PS*(.09+.33*np.sqrt(l)); m=np.clip(r-rr+.5,0,1)[...,None]
        col=ACC*(.45+.55*l) if hot[jj,ii] else INK*(.05+.75*l)
        c[jj*PS:(jj+1)*PS,ii*PS:(ii+1)*PS]+=m*(col-BG*.5)
    return c
if __name__=='__main__':
    out=sys.argv[1]
    for n in sys.argv[2:] or['folds','twist','canyon','dots']: save(globals()[n](),n,out); print(n,flush=True)
