"""Renders the neon Tar Dark backgrounds (PNG; convert to WebP with magick -quality 93).

uv run --with numpy --with pillow --with scipy python build-neon-backgrounds.py OUTDIR [sign|concrete|street|rooftop ...]
"""
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, zoom, distance_transform_edt, map_coordinates
W,H=3072,1920
A=W/H
hexc=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)],np.float32)**2.2
BG,RULE,INK,ACC=[hexc(c) for c in('#070809','#26272a','#f3f0e8','#f06a44')]
RED=np.array([1.,.115,.035],np.float32)          # the accent as light, more saturated than as paint
CREAM=np.array([1.,.83,.62],np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); X=(X+.5)/H; Y=(Y+.5)/H
rng=np.random.default_rng(7)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))

def blur(a,r):
    """gaussian blur, r in screen heights, done at reduced size when it is wide"""
    s=r*H; k=max(1,min(16,int(s/3)))
    k=max(q for q in(1,2,4,8,16) if q<=k)
    ax=(0,1)
    if k>1: a=a.reshape(H//k,k,W//k,k,-1).mean((1,3))
    else: a=a.reshape(H,W,-1)
    a=np.stack([gaussian_filter(a[...,c],s/k,mode='constant') for c in range(a.shape[-1])],-1)
    if k>1: a=np.stack([zoom(a[...,c],k,order=1,grid_mode=True,mode='nearest') for c in range(a.shape[-1])],-1)
    return a.astype(np.float32)
def noise(sx,sy=None,oct=5,seed=0,gain=.55):
    r=np.random.default_rng(seed); sy=sy or sx; out=np.zeros((H,W),np.float32); a=1
    for o in range(oct):
        gy,gx=int(sy*2**o)+3,int(sx*A*2**o)+3
        g=r.standard_normal((gy+2,gx+2)).astype(np.float32)
        yy=Y[:,0]*sy*2**o+1; xx=X[0]*sx*2**o+1
        out+=a*map_coordinates(g,np.meshgrid(yy,xx,indexing='ij'),order=3 if o<4 else 1,mode='wrap'); a*=gain
    return out/out.std()
def spline(p,n=24):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[p[-1:]])
def dist(lines):
    """distance to a set of polylines, in screen heights"""
    m=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(m)
    for l in lines:
        q=[(float(x*H*2),float(y*H*2)) for x,y in l]
        d.line(q,fill=255,width=1) if len(q)>1 else d.point(q,fill=255)
    e=distance_transform_edt(np.asarray(m)==0).astype(np.float32)
    return e.reshape(H,2,W,2).mean((1,3))/(2*H)
def aa(d,r): return np.clip((r-d)*H+.5,0,1)
def tube(d,r,col,power=1.):
    """what the camera sees of a lit tube: hot core, coloured glass"""
    m=aa(d,r)[...,None]; u=np.clip(d/r,0,1)[...,None]
    hot=(1-u*u)**1.5*(.10 if col[1]<.5 else .30)
    return m*power*(col*(.95+.75*(1-u*u))+hot*CREAM)
def spill(em):
    """light the tubes throw on the wall behind them"""
    return 1.5*(.30*blur(em,.012)+.55*blur(em,.035)+.9*blur(em,.09)+1.1*blur(em,.22))
def relief(hm,light,amt):
    """shade a height map as if lit sideways by its own nearby tubes"""
    l=light.sum(-1); lg=np.log(blur(l,.01)[...,0]+1e-4); gy,gx=np.gradient(lg); n=np.hypot(gx,gy)+1e-5
    hy,hx=np.gradient(hm)
    return np.clip(1-amt*(hx*gx+hy*gy)/n*1.0,.15,2.2)
def finish(c,name,out,vig=.35,grain=.010,expo=1.):
    c=np.maximum(c,0)*expo
    c=c+.05*blur(c,.006)+.035*blur(c,.03)+.02*blur(c,.1)
    v=1-vig*np.clip(((X/A-.5)**2+(Y-.5)**2)*2,0,1); c=c*v[...,None]+BG*.55
    k=.55; c=np.where(c<k,c,k+(1-k)*(1-np.exp(-(c-k)/(1-k))))
    g=c**(1/2.2)+rng.standard_normal((H,W,1))*grain*.55
    g=g*255+rng.random((H,W,1))-.5
    Image.fromarray(np.clip(g+.5,0,255).astype(np.uint8)).save(f'{out}/{name}.png')

def logo(cx,top,w):
    """the Tar mark as strokes: cream T, vermilion shadow lines"""
    f=lambda x,y:(cx+x/822*w,top+y/822*w); a=[];b=[]
    for y,r in((0,411),(34,400),(67,378),(100,357)): a.append([f(-r,y),f(r,y)])
    for i in range(15): a.append([f(-55,149+33.2*i),f(55,149+33.2*i)])
    for y,r in((647,44),(680,22),(714,3)): a.append([f(-r,y),f(r,y)])
    for x,y in zip((111,144,178,211,244,278,311),(538,473,419,365,300,246,192)):
        for s in(-1,1): b.append([f(s*x,149),f(s*x,y)])
    return a,b

def sign():
    r=.0068; k=.135; ox,oy=.36,.40; an=np.radians(-7); R=np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]])
    T=lambda p:(np.array(p,float)*k)@R.T+[ox,oy]
    t=T(spline([(-.35,.85),(-.05,.62),(.25,-.05),(.43,-.72),(.36,-.78),(.27,-.3),(.21,.45),(.27,.92),(.5,.99),(.74,.72)]))
    ar=T(spline([(1.50,.16),(1.25,.0),(.98,.16),(.85,.56),(.96,.95),(1.22,.92),(1.44,.55),(1.56,.10),(1.50,.55),(1.55,.93),(1.76,.95),(1.98,.58),(2.14,.08),(2.18,-.12),(2.27,.06),(2.45,.13),(2.60,.10),(2.52,.45),(2.50,.80),(2.66,1.0),(2.95,.86),(3.3,.45)]))
    bar=T(spline([(-.12,.06),(.3,-.03),(.85,-.12)]))
    under=T(spline([(.15,1.52),(1.2,1.36),(2.3,1.33),(3.25,1.42)]))
    dw=dist([t,ar,bar]); du=dist([under])
    em=tube(dw,r,CREAM,1.0)+tube(du,r*.8,RED,1.15)
    # corrugated wall: slats with a lit lower lip and a dark gap
    pitch=.0215; f=((Y+.012*X)/pitch)%1; hm=np.sin(np.pi*f)**.6*6
    slat=(.45+.55*f)*(1-.88*ss(.90,.95,f)*(1-ss(.985,1.,f)))
    n=noise(5,5,5,1); st=noise(1.2,60,4,2)
    alb=np.clip(.55+.07*n+.06*st,.2,1)*slat
    edge=.98; alb=np.where(X>edge,.10*(1+.12*n),alb)            # door jamb, then a flat dark wall
    alb*=1-.9*np.exp(-((X-edge)/.004)**2)
    L=spill(em)*np.array([1,1,1]); shade=relief(hm,L,.25)
    c=alb[...,None]*L*.62*shade[...,None]
    # acrylic plate with its reflection of the tubes
    px0,px1,py0,py1=.235,.905,.185,.70
    q=np.maximum(np.maximum(px0-X,X-px1),np.maximum(py0-Y,Y-py1)); c+=(np.exp(-(q*H/1.3)**2)*.05)[...,None]*L*2.2
    g=np.roll(em,(int(.016*H),int(.024*H)),(0,1)); c+=.075*blur(g,.0016)
    # cables and transformer
    box=(.52,.60,.755,.795)
    cab=[spline([T([(3.3,.45)])[0],(.835,.50),(.80,.62),(.70,.70),(.60,.775)]),spline([T([(-.35,.85)])[0],(.30,.60),(.36,.73),(.46,.80),(.52,.775)]),spline([T([(3.25,1.42)])[0],(.82,.66),(.74,.77),(.66,.75),(.60,.785)])]
    dc=dist(cab); sh=np.exp(-(np.roll(dc,(8,10),(0,1))/.004)**2)*.5; c*=(1-sh)[...,None]
    m=aa(dc,.0022)[...,None]; c=c*(1-m)+m*(BG*.4+L*.03*(1-np.clip(dc/.0022,0,1))[...,None])
    q=np.maximum(np.maximum(box[0]-X,X-box[1]),np.maximum(box[2]-Y,Y-box[3])); m=np.clip(-q*H+.5,0,1)[...,None]
    c*=1-.6*np.exp(-np.maximum(q,0)/.01)[...,None]*(1-m)
    c=c*(1-m)+m*L*(.035+.10*np.exp(-((Y-box[2])/.002)**2))[...,None]
    m=aa(np.minimum(dw,du),r)[...,None]
    m=np.maximum(aa(dw,r),aa(du,r*.8))[...,None]
    return c*(1-m)+em,dict(vig=.5)

def concrete():
    a,b=logo(A*.635,.17,.80); r=.0046
    da,db=dist(a),dist(b); em=tube(da,r,CREAM,.8)+tube(db,r,RED,1.15)
    n1=noise(3,3,8,11,.62); n2=noise(9,9,6,12,.6); n3=noise(60,60,3,13,.7); sc=noise(2,70,4,14)
    peel=ss(.15,.32,n1+.35*n2)                                   # plaster lost in patches
    hm=peel*5+n2*.5+n3*.55
    alb=(.30+.20*(1-peel)+.035*n2+.03*n3+.02*sc)*(1-.35*ss(.0,.14,peel)*(1-ss(.14,.5,peel)))
    # panel joints and tie holes, as in cast concrete
    for jx in(.565,1.42): alb*=1-.75*np.exp(-((X-jx-.0008*n2)*H/3)**2)
    alb*=1-.75*np.exp(-((Y-.885-.0008*n2)*H/3)**2)
    for hx in(.10,.47,.66,1.32,1.51):
        for hy in(.09,.80):
            q=np.hypot(X-hx,Y-hy); alb*=1-.85*(1-ss(.008,.0105,q)); hm-=6*(1-ss(.007,.012,q))
    L=spill(em); s=relief(hm,L,.30)
    amb=np.array([.010,.0105,.0115])*(1.3-Y)[...,None]*relief(hm,np.repeat((np.exp(-(X+Y)*3))[...,None],3,2),.35)[...,None]
    c=np.clip(alb,.03,1)[...,None]*(L*.42*s[...,None]+amb*2.2)
    # stand-off shadow side: dark thin glass supports
    m=np.maximum(aa(da,r),aa(db,r))[...,None]
    return c*(1-m)+em,dict(vig=.45)

def street():
    hor=.565; r=np.random.default_rng(3); c=np.zeros((H,W,3),np.float32); vx=.93
    def rect(x0,x1,y0,y1,col):
        i=[int(np.clip(v,0,l)) for v,l in((x0*H,W),(x1*H,W),(y0*H,H),(y1*H,H))]; c[i[2]:i[3],i[0]:i[1]]=col
    c+=(np.array([.030,.025,.024])*.75*np.exp(-((X-vx)/.20)**2-((Y-hor)/.42)**2)[...,None])
    # facades step towards the vanishing point
    for side in(-1,1):
        off=.13
        for i in range(7):
            w=.045*1.42**i; x0,x1=sorted((vx+side*off,vx+side*(off+w))); top=hor-.16-.11*i-.05*r.random()
            rect(x0,x1,top,hor,np.array([.0042,.0042,.005])*(1.5-.12*i))
            for _ in range(2+i):                                  # windows
                wx=x0+(x1-x0)*r.random()*.8; wy=top+(hor-top)*r.random()*.7
                rect(wx,wx+w*.12,wy,wy+w*.17,CREAM*.10*r.random())
            off+=w
    def glyphs(x0,x1,y0,y1,col):                                  # a stack or row of letter-like shapes in a dim box
        rect(x0-.006,x1+.006,y0-.006,y1+.006,col*.05); tall=y1-y0>x1-x0
        lo,hi,s=(y0,y1,x1-x0) if tall else (x0,x1,y1-y0); s=max(s,.018); n=max(1,int((hi-lo)/(s*1.35))); st=(hi-lo)/n
        for i in range(n):
            g=lo+i*st+st*.14; e=st*.72; q=s*.24
            bx=(x0,x0+s,g,g+e) if tall else (g,g+e,y0,y0+s)
            for a in r.permutation(5)[:3]:
                X0,X1,Y0,Y1=bx; b=[(X0,X1,Y0,Y0+q),(X0,X1,Y1-q,Y1),(X0,X0+q,Y0,Y1),(X1-q,X1,Y0,Y1),(X0,X1,(Y0+Y1-q)/2,(Y0+Y1+q)/2)][a]
                rect(*b,col)
    signs=[(.725,.752,.29,.47,RED,1.6),(.615,.655,.17,.40,RED,1.1),(.40,.47,.36,.385,CREAM,.8),(.395,.445,.06,.30,RED,.8),(.10,.30,.43,.445,CREAM,.45),
           (1.080,1.10,.33,.50,CREAM,1.1),(1.14,1.175,.22,.44,RED,1.9),(1.24,1.36,.40,.425,RED,1.5),(1.27,1.33,.46,.55,CREAM,.55),(1.45,1.505,.10,.42,RED,1.0),(1.40,1.56,.47,.49,CREAM,.35)]
    for x0,x1,y0,y1,col,p in signs: glyphs(x0,x1,y0,y1,col*p*1.6)
    rect(.90,.965,.515,hor,CREAM*.10)
    scene=c
    # lens blur by disc, with street-lamp bokeh
    def disc(a,rad):
        k=2; R=int(rad*H/k); yy,xx=np.mgrid[-R:R+1,-R:R+1]; D=(np.hypot(yy,xx)<=R).astype(np.float32); D/=D.sum()
        from scipy.signal import fftconvolve
        s=a.reshape(H//k,k,W//k,k,3).mean((1,3)); s=np.stack([fftconvolve(s[...,i],D,'same') for i in range(3)],-1)
        return np.stack([zoom(s[...,i],k,order=1,grid_mode=True,mode='nearest') for i in range(3)],-1).astype(np.float32)
    far=np.maximum(disc(scene,.0125),0)
    for _ in range(26):
        s=r.choice([-1,1]); u=r.random(); bx=vx+s*(.03+.62*u**1.4); by=hor-.02-.20*r.random()*(.3+u); rad=.006+.012*r.random()
        q=np.hypot(X-bx,Y-by); col=RED if r.random()<.55 else CREAM
        far+=(aa(q,rad)*(.6+.4*ss(rad*.6,rad,q)))[...,None]*col*(.10+.35*r.random())
    far+=.30*blur(far,.05)+.25*blur(far,.14)
    # wet setts in perspective
    dy=np.maximum(Y-hor,1e-4); z=.13/dy; wx=(X-vx)*z*2.3; wz=z*2.3
    row=np.floor(wz*5); bu=(wx*2.6+.5*(row%2))%1; bv=(wz*5)%1
    lod=np.clip(dy/.07,0,1)
    ex=np.minimum(bu,1-bu)/2.6; ez=np.minimum(bv,1-bv)/5
    gap=1-ss(.004,.022,np.minimum(ex,ez)); col_id=np.floor(wx*2.6+.5*(row%2))
    hsh=lambda a,b,s:(np.sin(a*127.1+b*311.7+s*74.7)*43758.5453)%1
    tx=(hsh(col_id,row,1)-.5)*.022; ty=(hsh(col_id,row,2)-.5)*.05
    def wn(f,seed):
        g=np.random.default_rng(seed).standard_normal((256,256)).astype(np.float32)
        return map_coordinates(g,[(wz*f)%256,((wx+400)*f)%256],order=1,mode='grid-wrap')
    fine=wn(26,1)*.5+wn(60,2)*.35; mid=wn(5,3); big=wn(.9,4)*.7+wn(2.1,5)*.4
    pud=ss(.25,.55,big)                                          # standing water: clean mirror
    rough=(1-pud)
    nx=(tx+.007*fine+.004*mid)*rough*lod+.0012*mid*pud; ny=(ty+.030*fine+.02*mid)*rough*lod+.004*mid*pud
    ny+=((bv-.5)*.05)*rough*lod
    img=[far,blur(far,.012)]
    def samp(a,x,y): return np.stack([map_coordinates(a[...,i],[np.clip(y*H,0,H-1),np.clip(x*H,0,W-1)],order=1) for i in range(3)],-1)
    ref=0; K=9
    for k in range(K):                                           # vertical smear of rough wet stone
        o=(k-(K-1)/2)/K*.16*(.25+rough)
        yy=np.minimum(hor-dy*1.02+ny+o*np.sqrt(dy),hor-.003); ref=ref+samp(img[0 if k%2 else 1],X+nx,yy)
    ref/=K; fres=.35+.65*np.exp(-dy*2.6)
    wet=(.42+.58*pud)*(1-gap*.82*(1-pud*.8)*lod)
    fl=ref*(fres*wet*1.15)[...,None]+np.array([.0035,.0035,.004])*(1+.5*fine*lod)[...,None]
    glint=np.clip(fine+mid*.5-1.15,0,1)*rough*lod; fl+=blur(ref,.02)*glint[...,None]*2.0
    m=ss(hor-.0015,hor+.0015,Y)[...,None]; c=far*(1-m)+fl*m
    # rain caught by the signs
    rain=[]; 
    for _ in range(230):
        x,y=r.random()*A,r.random(); l=.012+.03*r.random(); rain.append([(x,y),(x-l*.10,y+l)])
    q=np.exp(-(dist(rain)*H/1.1)**2); c+=(q*.16)[...,None]*(blur(c,.06)+.006)
    return c,dict(vig=.6,expo=1.05)

def rooftop():
    # camera on the street looking up at a corner building
    f=1.5; pit=np.radians(27); cam=np.array([0.,0.,0.]); cx,cy=A*.61,.70
    def ray(): 
        x=(X-cx)/f; y=-(Y-cy)/f; return x,y*np.cos(pit)+np.sin(pit),np.cos(pit)-y*np.sin(pit)
    def proj(P):
        P=np.asarray(P,float); y,z=P[...,1],P[...,2]; zz=y*np.sin(pit)+z*np.cos(pit); yy=y*np.cos(pit)-z*np.sin(pit)
        return np.stack([cx+f*P[...,0]/zz,cy-f*yy/zz],-1)
    dx,dy,dz=ray(); a1,a2=np.radians(24),np.radians(24-90)
    C=np.array([-.95,0,6.0]); U=np.array([np.cos(a1),0,np.sin(a1)]); V=np.array([-np.sin(a1),0,np.cos(a1)])   # corner, and the two walls from it
    top=3.05
    n=noise(6,6,6,21); sky=np.array([.0050,.0066,.0078])*(.5+.9*Y+.05*noise(1.5,3,4,22))[...,None]
    c=sky.astype(np.float32)
    def face(D,N,length,s,glow):
        nonlocal c
        t=(C@N)/(dx*N[0]+dz*N[2]); ok=(t>0)&(t<40); t=np.where(ok,t,0); h=np.clip(dy*t,-5,top+1); u=(dx*t-C[0])*D[0]+(dz*t-C[2])*D[2]
        m=ok*np.clip((u)*260+.5,0,1)*np.clip((length-u)*260+.5,0,1)*np.clip((top-h)*260+.5,0,1)
        bay=.46; fl=.62; bu=(u/bay)%1; k=(top-.42-h)/fl; bv=k%1; inb=k>0
        wi=ss(.24,.255,bu)*(1-ss(.745,.76,bu))*ss(.16,.175,bv)*(1-ss(.80,.815,bv))*inb
        mull=np.maximum(np.exp(-((bu-.5)/.012)**2),np.exp(-((bv-.47)/.010)**2))
        pil=np.exp(-((np.minimum(bu,1-bu))/.10)**4)               # pilasters
        cor=ss(top-.36,top-.35,h); dent=cor*(1-ss(top-.29,top-.28,h))*((u/.055)%1>.5)
        ledge=np.exp(-((h-(top-.35))/.014)**2)+np.exp(-((h-(top-.03))/.022)**2)
        up=0                                                      # uplights sit on the ledges
        for lv in(top-.42-fl,top-.42-2*fl,top-.42-3*fl,top-.35):
            hh=h-lv; du=(np.minimum(bu,1-bu))*bay; wd=.035+.22*np.maximum(hh,0)
            up=up+(hh>0)*np.exp(-(du/wd)**2)*np.exp(-np.maximum(hh,0)/.20)*np.clip(hh/.01,0,1)
        stone=(.20+.03*n)*(1+.35*pil)*(1-.45*dent)
        lit=up*.55*s+.018*s
        rgb=stone[...,None]*(lit[...,None]*np.array([1,.90,.76])*1.0)
        rgb=rgb+(ledge*.05*s)[...,None]*np.array([1,.88,.72])
        spillr=np.exp(-(top-h)/.30)*glow; rgb=rgb+(stone*spillr)[...,None]*RED*.8
        bi=np.floor(u/bay); ki=np.floor(k); hs=(np.sin(bi*91.7+ki*47.3+s*13)*9871.3)%1
        g=np.where(hs>.80,.32,.004)[...,None]*np.array([1,.66,.34])*(.6+.4*bv)[...,None]
        g=g*(1-.9*mull)[...,None]; rgb=rgb*(1-wi)[...,None]+g*wi[...,None]
        c=c*(1-m)[...,None]+rgb*m[...,None]
    face(U,np.array([-U[2],0,U[0]]),2.76,1.0,.55)
    face(V,np.array([V[2],0,-V[0]]),2.76,.42,.30)
    # the sign stands on the roof, parallel to the front wall
    O=C+U*1.40+V*.35; w=2.25; sh=1.98; base=top+.42
    P=lambda x,y,z=0:proj(O+U*x+V*z+np.array([0,y,0]))
    la,lb=logo(0,0,1.); to=lambda l:np.stack([P((l[0][0]+(l[1][0]-l[0][0])*t)*w,base+sh-(l[0][1]+(l[1][1]-l[0][1])*t)*w) for t in np.linspace(0,1,12)])
    la=[to(l) for l in la]; lb=[to(l) for l in lb]
    fr=[]; xs=np.linspace(-1.05,1.05,8); ys=np.linspace(top,base+sh+.06,8)
    for x in xs: fr+= [[P(x,top),P(x,ys[-1])],[P(x,ys[-1]),P(x*1.0,top,.75)]]
    for y in ys: fr.append([P(xs[0],y),P(xs[-1],y)])
    for i in range(7):
        for j in range(7):
            fr.append([P(xs[i],ys[j]),P(xs[i+1],ys[j+1])] if (i+j)%2 else [P(xs[i+1],ys[j]),P(xs[i],ys[j+1])])
    r=.0033; da,db=dist(la),dist(lb); em=tube(da,r,CREAM,.85)+tube(db,r,RED,1.2); L=spill(em)
    m=aa(dist(fr),.0010)[...,None]; roof=1
    c=c*(1-m*.9)+m*(L*.16+np.array([.004,.004,.0045]))
    c+=L*.020*(1+.12*n)[...,None]                                # haze round the sign
    m=np.maximum(aa(da,r),aa(db,r))[...,None]
    return c*(1-m)+em,dict(vig=.4,expo=1.1)

if __name__=='__main__':
    out=sys.argv[1]
    for n in sys.argv[2:] or['sign','concrete','street','rooftop']:
        c,kw=globals()[n](); finish(c,n,out,**kw); print(n,flush=True)
