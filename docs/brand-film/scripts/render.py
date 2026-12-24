"""Frame compositor for A World Between Pages. Run from any directory, one process per reel."""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import argparse, math, subprocess as sp, time
from functools import lru_cache
from pathlib import Path
import numpy as np
import cv2 as cv
from PIL import Image, ImageDraw, ImageFont
from imageio_ffmpeg import get_ffmpeg_exe

ROOT = Path(__file__).resolve().parents[1]
W,H = 1920,1080
SIZE = (W,H)
TIMES = (0,6,13,20,28,36,44,52,60)
F = get_ffmpeg_exe()
cv.setNumThreads(2)
f32 = np.float32
pi = math.pi
sin,cos = math.sin,math.cos
def sat(t): return min(1.,max(0.,t))
def s(t,a=0,b=1):
    x=sat((t-a)/(b-a))
    return x*x*(3-2*x)

def lerp(a,b,u): return a+(b-a)*u
def mix(a,b,u): return cv.addWeighted(a,1-u,b,u,0)
def gain(a,u): return cv.convertScaleAbs(a,alpha=u)
def blur(im,sigma):
    if sigma<.24: return im
    if sigma<2: return cv.GaussianBlur(im,(0,0),sigma)
    w,h=im.shape[1],im.shape[0]
    step=min(10,max(2,int(sigma)))
    return cv.resize(cv.GaussianBlur(cv.resize(im,(w//step,h//step),interpolation=cv.INTER_AREA),(0,0),sigma/step),(w,h),interpolation=cv.INTER_CUBIC)

@lru_cache(maxsize=10)
def plate(n):
    a=cv.imread(str(ROOT/'keyframes'/('%02d.png'%n if type(n)==int else n+'.png')))
    return cv.resize(a,SIZE,interpolation=cv.INTER_LANCZOS4)

# Work in the half-size source plate's coordinate system when marking a matte by hand.
unit=f32([W/836,H/470])
def px(points): return f32(points)*unit
def mask(points,soft=1.5):
    matte=np.zeros((H,W),np.uint8)
    cv.fillPoly(matte,[np.rint(px(points)*16).astype('int32')],255,lineType=cv.LINE_AA,shift=4)
    return blur(matte,soft)

def composite(bg,fg,a):
    u=a.astype('float32')*(1/255)
    return cv.blendLinear(bg,fg,1-u,u)
def roto(fg,bg,matte,M,soft=0):
    trans=lambda im:cv.warpAffine(im,M,SIZE,flags=cv.INTER_LINEAR)
    return composite(bg,blur(trans(fg),soft),trans(matte))

def lens(img,mag=1,x=.5,y=.5,roll=0,pitch=0):
    # Pinhole camera. Optional tilt about the horizontal axis over the writing table.
    if pitch:
        z=1850
        p=f32([[0,0],[W,0],[W,H],[0,H]])
        q=(p-f32([x*W,y*H]))*mag
        k=z/(z-pitch*q[:,1:])
        q=q*k*f32([1,math.sqrt(1-pitch*pitch)])+f32([W*.5,H*.5])
        return cv.warpPerspective(img,cv.getPerspectiveTransform(p,q),SIZE,flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
    M=cv.getRotationMatrix2D((W*x,H*y),roll,mag)
    M[:,2]+=f32([W*(.5-x),H*(.5-y)])
    return cv.warpAffine(img,M,SIZE,flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)

# Virtual dolly. Reproject the set at three depths, with a nearer desk or paper lip.
@lru_cache(None)
def foreground(n):
    return mask({1:[(432,297),(490,302),(700,292),(822,277),(845,270),(845,480),(420,480)],
                 4:[(-5,216),(110,280),(169,290),(242,316),(335,307),(380,322),(397,341),(424,387),(473,405),(597,391),(644,375),(840,279),(850,480),(-5,490)]}[n],12)
def dolly(n,u):
    sc=1+(.155 if n==1 else .29)*u
    x=.5+(.089 if n==1 else .082)*u
    y=.5+(.029 if n==1 else -.056)*u
    a=lens(plate(n),sc,x,y)
    k=sc+(.054 if n==1 else .132)*u
    b=lens(plate(n),k,x,y)
    return composite(a,b,lens(foreground(n),k,x,y))

# Volumetric diffusion and dust, with a narrow plane of focus.
@lru_cache(maxsize=28)
def halo(cx,cy,rx,ry):
    y,x=np.mgrid[0:135,0:240]
    return f32(np.exp(-((x/240-cx)/rx)**2-((y/135-cy)/ry)**2))
def glow(im,cx,cy,rx,ry,k,color=(123,188,255)):
    if k<.001: return im
    patch=cv.convertScaleAbs(halo(cx,cy,rx,ry)[:,:,None]*f32(color),alpha=k)
    return cv.add(im,cv.resize(patch,SIZE))
rng=np.random.default_rng(312)
dust=rng.random((330,6)).tolist()
def air(im,t,amount=1,beam=.85):
    field=np.zeros((H//2,W//2),np.uint8)
    for x,y,z,r,k,phase in dust:
        y=(y-t*(.007+.009*r)+.012*sin(t*.53+21*phase))%1
        x=(x+.012*cos(t*.7+20*k)-t*(.002+.006*z))%1
        xx=x+.58*y-beam
        light=math.exp(-7*xx*xx)
        b=int(amount*(.18+.82*light)*(.45+.55*sin(phase*42+t*.7)**2)*(22+92*k))
        if b<3: continue
        rad=.38+z*z*1.28
        cv.circle(field,(int(x*W*8),int(y*H*8)),int(rad*16),b,-1,cv.LINE_AA,4)
    v=cv.GaussianBlur(field,(5,5),.8)
    pts=cv.merge([gain(v,.57),gain(v,.8),v])
    return cv.add(im,cv.resize(pts,SIZE))

def letter_layer(words,size,tracking,face,origin,color,center=False,star=False):
    font=ImageFont.truetype(str(Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'/face),size)
    a=Image.new("RGBA",SIZE)
    ctx=ImageDraw.Draw(a)
    x,y=origin
    widths=[font.getlength(c) for c in words]
    if center: x-=(sum(widths)+tracking*(len(words)-1))*.5
    for c,w in zip(words,widths):
        ctx.text((round(x),y),c,font=font,fill=color,anchor='ls')
        x+=w+tracking
    if star:
        x,y=960,397
        ctx.polygon([(x,y-27),(x+4,y-4),(x+23,y),(x+4,y+4),(x,y+27),(x-4,y+4),(x-23,y),(x-4,y-4)],fill=(222,181,111))
    a=np.array(a)
    return cv.cvtColor(a[:,:,:3],cv.COLOR_RGB2BGR),a[:,:,3].copy()
@lru_cache(None)
def titles(i):
    return letter_layer(*[
        ('A WORLD',58,7,'BASKVILL.TTF',(115,474),(250,236,207)),
        ('BETWEEN PAGES',58,5,'BASKVILL.TTF',(112,552),(250,236,207)),
        ('Somewhere between curiosity and',32,.3,'GARAIT.TTF',(115,622),(233,207,161)),
        ('imagination, a world begins.',32,.3,'GARAIT.TTF',(115,664),(233,207,161)),
        ('SLANTEDBOOKSHELF',96,12,'BASKVILL.TTF',(960,558),(249,238,212),True,True),
        ('KEEP EXPLORING, KEEP WRITING.',29,6,'segoeui.ttf',(960,655),(232,201,147),True)
    ][i])
def write(im,i,opacity):
    if opacity<.001: return im
    fg,m=titles(i)
    return composite(im,fg,gain(m,opacity))

def room(t,title=True):
    u=t/6
    a=dolly(1,.04+.96*u)
    a=air(glow(a,.90,.30,.32,.42,.04+.045*sin(t*.58)),t,1.25,1.06)
    if title:
        a=gain(a,.12+.88*s(t,0,1))
        for i in range(4):
            a=write(a,i,s(t,.78+i*.21,1.8+i*.21)*(1-s(t,4.9,5.86)))
    return a

@lru_cache(None)
def book_mask():
    return mask([(187,50),(196,41),(222,38),(363,45),(513,218),(548,218),(572,211),(622,219),(651,214),(665,218),(711,254),(737,270),(757,253),(791,252),(842,256),(844,465),(743,442),(726,432),(721,420),(683,424),(620,412),(567,405),(539,390),(529,365),(545,338),(337,417),(270,335),(209,261)],2.2)
def book(t):
    # Book and fingers share a rigid transform around the lower edge of the spine.
    p=s(t,.21,4.85)
    M=cv.getRotationMatrix2D((342*unit[0],414*unit[1]),4.5-7*p,.92+.20*p)
    M[:,2]+=f32([-16+176*p,6-46*p])
    m=book_mask()
    bg=blur(plate("02-clean"),.6+4.3*s(t,.12,1.6))
    shade=cv.warpAffine(m,M,SIZE)
    bg=composite(bg,gain(bg,.52),blur(shade,29))
    a=roto(plate(2),bg,m,M,(1-s(t,.05,1.6))*9)
    if t<4.65:
        a=lens(a,1.12+.025*t,.453+.021*t,.514-.004*t)
    else:
        q=(t-4.65)/2.35
        a=lens(a,1.84+.26*q,.554+.038*q,.33+.16*q,-1)
    return air(glow(a,.91,.42,.32,.41,.05+.022*cos(t)),6+t,.74,1.07)

# Render a curved page as a set of strips of constant arc length. The hinge runs away
# from the camera. A delayed tip, curl, torsion and backlighting sell the page turn.
@lru_cache(None)
def fibers():
    r=np.random.default_rng(771)
    texture=0
    for d,alpha in [(1,3.3),(2,2.5),(5,2.3),(18,1.6),(69,2.6)]:
        texture+=cv.resize(r.normal(0,alpha,(max(1,H//d),W//d)).astype('float32'),SIZE,interpolation=cv.INTER_CUBIC)
    return np.repeat(texture.astype('int16')[:,:,None],3,axis=2)

def leaf(base,u):
    n=240
    v=np.linspace(0,1,n+1)
    progress=s(u)
    bend=sin(progress*pi)
    angle=.12+(pi-.24)*progress+(.52+.48*bend)*np.cos(v*pi)*cos(pi*progress)-.48*bend*v
    x=np.cumsum(np.cos(angle))*486/n
    y=np.cumsum(np.sin(angle))*486/n
    if u>.5: y+=100*bend*v*v
    y+=25*v
    a=f32([400+x,348-y]).T*unit
    b=f32([400+x*.68+20*bend*v,265-y*.73-45*bend*v]).T*unit
    band=np.array([a[:-1],a[1:],b[1:],b[:-1]]).transpose(1,0,2)
    mat=np.zeros((H,W),np.uint8)
    shading=np.zeros_like(base)
    intensity=.65+.28*np.cos(angle-.95)+.15*bend+.09*np.sin(6*v)
    color=np.clip(intensity[:,None]*np.array([166,216,255])[None,:],0,255).astype('int32').tolist()
    for j,p in enumerate(np.ascontiguousarray(np.rint(16*band),dtype="int32")):
        cv.fillConvexPoly(mat,p,255,shift=4)
        cv.fillConvexPoly(shading,p,color[j],shift=4)
    cv.polylines(shading,[np.rint(16*a).astype('int32')],False,(198,235,255),2,cv.LINE_AA,4)
    shading=cv.add(blur(shading,1.8),fibers(),dtype=cv.CV_8U)
    k=s(u,0,.12)*(1-s(u,.85,1))
    return composite(base,shading,gain(blur(mat,1.7),.82*k))

def pages(t):
    u=t/7
    a=plate('03-clean')
    for start,end in ((.03,2.93),(2.63,5.18),(4.7,7.93)):
        if start<t<end: a=leaf(a,(t-start)/(end-start))
    a=lens(a,1.015+.31*u+.85*s(t,4.3,7.5),.5-.021*u,.5+.126*u)
    k=s(t,4.4,6.98)
    a=glow(a,.48,.68,.19+.5*k,.37+.5*k,.18+.12*sin(3.1*t)+k*1.62,(189,224,255))
    a=air(a,t+13,1.1,.91)
    if t>5.76:
        # The translucent, backlit page carries the first lines of the canyon.
        a=mix(a,glow(blur(plate(4),12*(1-k)),.51,.6,.67,.71,.46*(1-k)),s(t,5.76,7))
    return a

@lru_cache(None)
def desk_mattes():
    # Lower photograph is planted on the table, underneath the moving pair.
    low=mask([(198,328),(335,351),(318,446),(174,423)])
    top=mask([(0,368),(13,342),(26,338),(34,315),(68,238),(94,217),(115,205),(121,205),(123,213),(157,202),(162,202),(155,156),(155,149),(309,127),(325,219),(340,217),(345,294),(369,282),(389,279),(395,280),(422,302),(429,311),(444,319),(447,328),(432,402),(451,406),(472,449),(503,477),(353,479),(364,429),(345,388),(341,364),(330,344),(322,336),(327,323),(321,313),(176,331),(175,306),(146,335),(131,359),(102,385),(108,401),(94,431),(74,476),(-10,481)])
    hole=mask([(145,293),(170,264),(173,284),(159,291),(130,319),(124,322),(129,310)])
    return low,cv.subtract(top,hole)
def hands(t):
    low,top=desk_mattes()
    bg=plate('05-clean')
    def layer(bg,mat,m):
        shadow=cv.warpAffine(mat,m+f32([[0,0,-9],[0,0,9]]),SIZE)
        bg=composite(bg,gain(bg,.43),blur(shadow,11))
        return roto(plate(5),bg,mat,m)
    delta=s(t,2.21,3.82)
    shift=s(t,4.5,6.67)
    m=cv.getRotationMatrix2D((573,870),-1.9*delta,1.)
    m[:,2]+=f32([-36*delta,18*delta])
    bg=layer(bg,low,m)
    M=cv.getRotationMatrix2D((585,640),-3.9*delta+1.7*shift,1.)
    M[:,2]+=f32([68*delta-44*shift,-58*delta+27*shift])
    a=layer(bg,top,M)
    m=s(t,0,2.35)
    r=s(t,2,8)
    a=lens(a,1.36+.10*(1-m)+.18*r,.355+.048*m+.024*r,.579-.058*m+.032*r,pitch=.51*r)
    return glow(a,.69,.56,.27,.44,.016+.038*sin(.65*t)**2)

@lru_cache(None)
def picture_frame():
    # Locate the canyon print exactly in the first frame of the desk shot.
    q=(px([(180,245),(335,224),(340,305),(181,324)])-f32([W*.355,H*.579]))*1.46+f32([W/2,H/2])
    return q

def valley(t):
    u=t/8
    a=dolly(4,u)
    # Atmospheric perspective: illuminated haze drifting across the cut paper.
    a=glow(a,.61-.014*t,.58,.19,.24,.05+.026*sin(t*.85),(206,233,255))
    a=glow(a,.71,.12,.24,.42,.044+.054*cos(t*.89),(187,225,255))
    if t<6.41: return a
    q=picture_frame()
    box=f32([[0,0],[W,0],[W,H],[0,H]])
    k=s(t,6.41,8)
    target=lerp(box,q,k)
    # One continuous camera move, pulling back through the border of the print.
    M=cv.getPerspectiveTransform(q,target)
    desk=cv.warpPerspective(hands(0),M,SIZE,flags=cv.INTER_CUBIC)
    C=cv.getPerspectiveTransform(box,target)
    photo=cv.warpPerspective(a,C,SIZE,flags=cv.INTER_LINEAR)
    matte=cv.warpPerspective(np.full((H,W),255,np.uint8),C,SIZE)
    return composite(desk,photo,gain(blur(matte,2),1-s(t,6.78,7.36)))

def desk(t):
    a=hands(t)
    a=air(a,t+28,.34,.95)
    if t>7.25: a=mix(a,table(0),s(t,7.25,8))
    return a


def extract(a,q,w=480,h=300):
    dest=f32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])
    return cv.warpPerspective(a,cv.getPerspectiveTransform(f32(q),dest),(w,h),flags=cv.INTER_CUBIC)

def quad(frame,tex,q,soft=0,opacity=1):
    # Render only the visible rectangle of a projected textured quad.
    x,y,w,h=cv.boundingRect(f32(q))
    margin=5+math.ceil(soft*3)
    left,top=max(x-margin,0),max(y-margin,0)
    right,bottom=min(x+w+margin,W),min(y+h+margin,H)
    if left>=right or top>=bottom: return
    size=right-left,bottom-top
    h,w=tex.shape[:2]
    src=f32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]])
    target=f32(q)-f32([left,top])
    M=cv.getPerspectiveTransform(src,target)
    layer=cv.warpPerspective(tex,M,size,borderMode=cv.BORDER_REPLICATE)
    alpha=np.zeros((size[1],size[0]),np.uint8)
    cv.fillConvexPoly(alpha,np.rint(target*16).astype('int32'),round(255*opacity),cv.LINE_AA,4)
    region=frame[top:bottom,left:right]
    region[:]=composite(region,blur(layer,soft),blur(alpha,soft))

@lru_cache(None)
def stock(i):
    # Deckled landscape prints are sampled from the live desk and canyon plates.
    r=np.random.default_rng(200+i)
    im=cv.resize(plate(5)[135:230,289:510],(480,300))
    im=cv.convertScaleAbs(im,alpha=1.24,beta=19)
    motif=i%8
    if i in (1,2,4,5,8,12,14,18):
        atlas=cv.imread(str(ROOT/'reference'/'windows.png'))
        h,w=atlas.shape[0]//2,atlas.shape[1]//2
        y,x=divmod([1,2,4,5,8,12,14,18].index(i)%4,2)
        pic=cv.resize(atlas[h*y+3:h*(y+1)-3,w*x+3:w*(x+1)-3],(448,263))
        im[14:277,16:464]=mix(im[14:277,16:464],pic,.9)
    elif motif in (0,1,2,4,6):
        if motif==0: pic=cv.resize(plate(4),(448,263))
        elif motif==1: pic=extract(plate(5),px([(176,159),(304,136),(317,214),(185,217)]),448,263)
        elif motif==2: pic=extract(plate(5),px([(202,336),(328,359),(313,438),(182,416)]),448,263)
        elif motif==4: pic=cv.resize(plate(4)[0:770,:1200],(448,263))
        else: pic=cv.resize(plate(1),(448,263))
        im[14:277,16:464]=mix(im[14:277,16:464],pic,.91)
    else:
        # Vertex and fiber variations catch the lamp, avoiding identical white cutouts.
        im=cv.convertScaleAbs(im,alpha=.78+.2*r.random())
    return im

@lru_cache(None)
def destination(i):
    # Footprints follow the actual slope and perspective of each of the four shelves.
    row,col=divmod((i*7+14)%24,6)
    left=(55,146,228,311,394)
    right=(4,88,181,269,372)
    def corner(j,k):
        return [164+525*j/6,lerp(left[k],right[k],j/6)]
    q=px([corner(col,row),corner(col+1,row),corner(col+1,row+1),corner(col,row+1)])
    return q,extract(plate(7),q)

randoms=np.random.default_rng(405).random((24,8)).tolist()
def pose(i,t):
    x,y,z,w,j,b,d,e=randoms[i]
    # A pinhole tracking shot orbiting a moving field of cards. The first four start
    # on the table. The others enter from below and from the edges of the lens.
    delay=[.08,.55,1.18,1.61][i] if i<4 else 2.3+(i-4)*.247
    rise=s(t,delay,delay+3.5+1.6*j)
    land=s(t,8.03+2.28*b,12.17+2.11*e)
    theta=.37*sin(.47*t+x*6.28)+.064*t
    radius=(z-.52)*1350
    X=(x-.5)*2180
    Z=radius*cos(theta)+X*sin(theta)
    X=X*cos(theta)-radius*sin(theta)
    Y=(y-.6)*1020+82*sin(t*.83+w*8.1)
    if i<4:
        X=[75+174*sin(.7*t),-557+175*cos(.61*t),538+135*sin(.5*t),-146+145*cos(.72*t)][i]
        Y=[-42+90*cos(.61*t),-151+61*sin(.77*t),-253+92*cos(.6*t),-369+75*sin(t*.67)][i]
        Z=[-300-148*cos(.92*t),-46,38,170][i]
    X=lerp([52,-212,261,-12][i] if i<4 else (x-.5)*2000,X,rise)
    Y=lerp([389,314,340,312][i] if i<4 else 1310,Y,rise)
    Z=lerp(0,Z,rise)
    w0=[424,280,273,301][i] if i<4 else 153+206*d
    yaw=rise*(.68*sin(t*.85+b*5)+.27*cos(theta*4))
    tilt=lerp(1.26,.58*sin(.8*t+6*z),rise)
    roll=.43*sin(t*.59+8*j)+.19*cos(.61*t+d*5)
    if i<4: roll=lerp([.07,-.06,-.09,.14][i],roll,rise)
    T=f32([[1,0,0],[0,cos(tilt),-sin(tilt)],[0,sin(tilt),cos(tilt)]])
    R=f32([[cos(roll),-sin(roll),0],[sin(roll),cos(roll),0],[0,0,1]])
    A=f32([[cos(yaw),0,sin(yaw)],[0,1,0],[-sin(yaw),0,cos(yaw)]])
    plane=f32([[-.5,-.3125,0],[.5,-.3125,0],[.5,.3125,0],[-.5,.3125,0]])*w0
    vert=plane@(R@A@T).T+f32([X,Y,Z+1790])
    q=vert[:,:2]*1790/vert[:,2:]+f32([960,540])
    q2,tex2=destination(i)
    q=lerp(q,q2,land)
    q[:,1]-=sin(land*pi)*(110+j*139)
    q[:,0]+=sin(land*pi)*((w-.5)*343)
    bright=.82+.17*cos(tilt-.46)+.14*sin(yaw)
    dof=(max(0,abs(Z+170)-216)*.008+.35)*(1-land)
    return ([-800,-425,70,38][i] if i<4 else radius),q,land,dof,bright,rise

def table(t):
    move=s(t,7.18,11.53)
    arrive=s(t,12.45,14.89)
    if move<1:
        a=lens(plate('06-clean'),1.065+.054*s(t,0,9),.477+.057*s(t,0,9),.5-.035*s(t,0,7))
    if move:
        b=mix(gain(blur(plate(7),24),.65),plate(7),arrive)
        a=mix(a,b,move) if move<1 else b
    if arrive<1:
        stack=[(*pose(i,t),i) for i in range(24)]
        if t<4:
            shadows=np.zeros((H//4,W//4),np.uint8)
            for _,q,_,_,_,rise,i in stack[:4]:
                x,y=q.mean(axis=0)
                cv.ellipse(shadows,(int(x/4-22*rise),[238,217,224,213][i]),(int(52-i*3),6),0,0,360,int(179*(1-rise)), -1,cv.LINE_AA)
            a=composite(a,gain(a,.19),cv.resize(blur(shadows,4),SIZE))
        for z,q,land,dof,bri,rise,i in sorted(stack,key=lambda v:-v[0]):
            if q[:,1].min()>H+12: continue
            tex=mix(gain(stock(i),bri),destination(i)[1],s(land,.36,.95))
            quad(a,tex,q,dof,1-arrive)
    u=s(t,7.85,16)
    a=lens(a,1+.173*(move-u),.5,.5,1.45*(move-u))
    return air(glow(a,.78,.41,.33,.39,.07+.055*sin(t*.81)),t+36,.97,1.)

@lru_cache(None)
def binding():
    q=px([(518,311),(661,297),(801,362),(616,377)])
    return q,extract(plate(8),q,480,600)
def close(t,title):
    a=plate(8).copy()
    if t<.82:
        # Rotate the cloth board about the spine. The last few degrees fall under gravity.
        q,cover=binding()
        angle=1.39*(1-s(t,-.35,.77)**1.65)
        page=stock(3)
        quad(a,gain(page,.83),q,1,1-s(t,.65,.81))
        lid=q.copy()
        lid[1]=lerp(q[0],q[1],cos(angle))-px([0,148*sin(angle)])
        lid[2]=lerp(q[3],q[2],cos(angle))-px([0,184*sin(angle)])
        quad(a,gain(cover,.85+.15*cos(angle)),lid,.52)
    k=s(t,-1,6)
    a=lens(a,1.24-.22*k,.589-.081*k,.585-.078*k)
    a=air(a,52+t,1.02,1.02)
    if not title: return a
    a=gain(a,1-.79*s(t,.72,3.98)-.21*s(t,6,7.86))
    a=write(a,4,s(t,1.34,2.92))
    a=write(a,5,s(t,2.72,3.92))
    return gain(a,1-s(t,7.15,8))

def frame(n,t,show_titles=True):
    if n==1: a=room(t,show_titles)
    elif n==2: a=book(t)
    elif n==3: a=pages(t)
    elif n==4: a=valley(t)
    elif n==5: a=desk(t)
    elif n in (6,7): a=table(t+8*(n-6))
    else: a=close(t,show_titles)
    return a

def render(n):
    first=TIMES[n-1]
    duration=TIMES[n]-first
    target=ROOT/'raw'/f'{n:02}.mp4'
    start=time.time()
    cmd=[F,'-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-',
         '-vf','scale=out_color_matrix=bt709,format=yuv420p,noise=alls=2:allf=t+u',
         '-c:v','libx264','-crf','14','-preset','veryfast','-threads','3','-g','48',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(target)]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for j in range(duration*24):
            # Integrate a 180 degree shutter where the paper passes the lens.
            t=j/24
            a=frame(n,t)
            if (n==3 and .1<t<6.5) or (n==4 and t>6.4) or (n in (6,7) and t+(n-6)*8<13.9) or (n==8 and t<.8):
                a=mix(a,frame(n,t+1/72),.5)
            p.stdin.write(a.tobytes())
    if p.returncode: raise RuntimeError(f'encoder failed {n}')
    print(n,round(time.time()-start,1),'s',target.stat().st_size,flush=True)

def preview(indices):
    folder=ROOT/'.preview'
    folder.mkdir(exist_ok=True)
    rows=[]
    for n in indices:
        ts={1:[.7,2.9,5.7],2:[.4,3.85,5.85],3:[.8,1.6,2.2,4.3,5.58,6.18],4:[.6,6.22,7.34],
            5:[0,3.75,7.1],6:[.1,2.4,4.5,6.1,7.7,8],7:[.5,1.7,2.9,4.35,5.45,7.8],8:[0,.45,1.2,2.4,4.9,7.2]}[n]
        for j,t in enumerate(ts):
            a=frame(n,t)
            cv.imwrite(str(folder/f'{n}-{j}.jpg'),a,[cv.IMWRITE_JPEG_QUALITY,92])
            if j%3==0: rows.append([])
            rows[-1].append(cv.resize(a,(512,288),interpolation=cv.INTER_AREA))
    cv.imwrite(str(folder/f'grid{indices[0]}.jpg'),np.vstack([np.hstack(r) for r in rows]))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('shots',nargs='*',type=int)
    parser.add_argument('--preview',action='store_true')
    parser.add_argument('--workers',type=int,default=3)
    args=parser.parse_args()
    indices=args.shots or list(range(1,9))
    if args.preview: preview(indices)
    elif args.workers==1:
        for i in indices: render(i)
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            list(pool.map(render,indices))
