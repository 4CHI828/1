import cv2,numpy as np,random,glob,os,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
from multiprocessing import Pool
R=['A','2','3','4','5','6','7','8','9','10','J','Q','K']
NM=['10C','10D','10H','10S']+[f'{r}{s}' for r in '23456789' for s in 'CDHS']+[f'{r}{s}' for r in 'AJKQ' for s in 'CDHS']
W,H=400,580
svg={f:cv2.imread(f'svg/{f}.png') for f in NM}
J=cv2.imread('input/deck.jpg');X=[13,71,128,188,246,305,363,420,480,538,597,655,712];Y=[15,93,172,251]
jpg={R[c]+s:cv2.resize(J[Y[r]:Y[r]+75,X[c]:X[c]+55],(W,H),interpolation=cv2.INTER_CUBIC) for r,s in enumerate('CSHD') for c in range(13)}
def shape(n):  # 取 SVG 大花色
    y0,y1,x0,x1={'H':(30,138,50,155),'S':(215,322,555-400,645-400),'D':(20,120,858-800,930-800),'C':(35,140,1250-1200,1355-1200)}[n]
    s={'H':'10H','S':'AS','D':'KD','C':'6C'}[n]
    if n=='D':
        g=svg['4D'];y0,y1,x0,x1=20,150,50,155
    else:g=svg[s]
    m=(cv2.cvtColor(g[y0:y1,x0:x1],6)<200).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(m);i=1+st[1:,4].argmax();x,y,w,h=st[i,:4]
    return ((l[y:y+h,x:x+w]==i)*255).astype(np.uint8)
SU={s:[shape(s)] for s in 'CDHS'}
P=cv2.imread('input/suits.png')
for i,s in enumerate('HDCS'):  # 使用者給的花色圖
    q=P[36:89,i*64+8:i*64+64 if i<3 else P.shape[1]-2];m=(q.min(2)<150).astype(np.uint8);k,l,st,_=cv2.connectedComponentsWithStats(m);j=1+st[1:,4].argmax();x,y,w,h=st[j,:4];SU[s].append(cv2.resize(((l[y:y+h,x:x+w]==j)*255).astype(np.uint8),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
FT=[]
for l in subprocess.run(['fc-list',':lang=en','file'],capture_output=True,text=True).stdout.split('\n'):
    f=l.split(':')[0]
    if f.endswith(('.ttf','.otf')) and not any(k in f for k in('Italic','Oblique','Emoji','Symbol','Math','Icon','Script','Color')):FT.append(f)
OKF=[]
for f in sorted(set(FT)):
    try:
        a=ImageFont.truetype(f,60);k=lambda t:(bytes(a.getmask(t)),a.getmask(t).size)
        if a.getname()[0] and len({k(t) for t in '23456789AJQK'})==12 and max(k('8')[0])>0:OKF.append(f)
    except Exception:pass
def glyph(t,f,w,h,bold):
    a=ImageFont.truetype(f,160);b=a.getbbox(t);im=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20));ImageDraw.Draw(im).text((10-b[0],10-b[1]),t,255,font=a,stroke_width=bold);x=im.getbbox();return cv2.resize(np.array(im.crop(x)),(w,h),interpolation=cv2.INTER_AREA)
def put(c,m,x,y,col,al=1):
    h,w=m.shape;x=int(x);y=int(y)
    if x<0 or y<0 or x+w>W or y+h>H:return
    a=(m/255.)[...,None]*al;c[y:y+h,x:x+w]=c[y:y+h,x:x+w]*(1-a)+np.array(col)*a
def card(n):
    """回傳牌面與角落框"""
    r,s=n[:-1],n[-1];k=random.random()
    if k<.18:c=svg[n].copy().astype(float);return tint(c),(2,2,60,142) if r!='x' else 0
    if k<.24:return tint(cv2.GaussianBlur(jpg[n],(0,0),1).astype(float)),(4,4,70,165)
    red=s in 'HD';col=(random.randint(20,60),random.randint(10,50),random.randint(130,230)) if red else (random.randint(10,45),)*3
    c=np.full((H,W,3),255.);iw=random.randint(38,72);ih=int(iw*random.uniform(1.25,2));f=random.choice(OKF);mx,my=random.randint(8,26),random.randint(8,30)
    sm=random.choice(SU[s]);sw=int(iw*random.uniform(.75,1.1));sh=int(sw*random.uniform(.95,1.3));gap=random.randint(3,16)
    g=glyph(r,f,iw if r!='1' else iw//2,ih,random.choice([0,0,0,3,7]));t=cv2.resize(sm,(sw,sh),interpolation=cv2.INTER_AREA)
    if r in 'JQK':
        o=svg[n].astype(float);sc=random.uniform(.6,.8);q=cv2.resize(o[20:560,56:344],(int(288*sc*1.05),int(540*sc*1.1)));qh,qw=q.shape[:2];x=(W-qw)//2;y=(H-qh)//2;c[y:y+qh,x:x+qw]=q;cv2.rectangle(c,(x-3,y-3),(x+qw+3,y+qh+3),col if random.random()<.5 else (40,40,40),2)
        if random.random()<.8:
            b=random.randint(60,90);z=cv2.resize(sm,(b,b));put(c,z,x+4,y+4,col);put(c,z[::-1,::-1],W-x-4-b,H-y-4-b,col)
    else:
        v=1 if r=='A' else int(r);b=random.randint(66,115) if v>1 else random.randint(80,230);z=cv2.resize(sm,(b,int(b*random.uniform(1,1.2))));zh=z.shape[0];cx=W/2;L=random.randint(108,130);Rr=W-L;T=random.randint(60,100);B=H-T;M=H/2
        co=[(L,T),(Rr,T),(L,B),(Rr,B)]
        ps={1:[(cx,M)],2:[(cx,T),(cx,B)],3:[(cx,T),(cx,M),(cx,B)],4:co,5:co+[(cx,M)],6:co+[(L,M),(Rr,M)],7:co+[(L,M),(Rr,M),(cx,(T+M)/2)],8:co+[(L,M),(Rr,M),(cx,(T+M)/2),(cx,(B+M)/2)]}
        t1=T+(B-T)/3;t2=T+(B-T)*2/3;nn=co+[(L,t1),(Rr,t1),(L,t2),(Rr,t2)];ps[9]=nn+[(cx,M)];ps[10]=nn+[(cx,(T+t1)/2),(cx,(B+t2)/2)]
        for x,y in ps[v]:put(c,z if y<=M+1 else z[::-1,::-1],x-b/2,y-zh/2,col)
    lay=c.copy();cv2.rectangle(lay,(0,0),(mx+max(iw,sw)+2,my+ih+gap+sh+2),(255,255,255),-1)
    if r not in 'JQK' or mx+iw<60:c=lay
    put(c,g,mx+(max(iw,sw)-g.shape[1])/2,my,col);put(c,t,mx+(max(iw,sw)-sw)/2,my+ih+gap,col)
    a=int(mx+max(iw,sw)+4);b=int(my+ih+gap+sh+4);c[H-b:,W-a:]=c[:b,:a][::-1,::-1]
    return tint(c),(mx-4,my-4,a,b)
def tint(c):
    v=random.uniform(.8,1);p=np.array([v*random.uniform(.9,1),v*random.uniform(.95,1.02),v*random.uniform(.97,1.04)]);c=c*p
    if random.random()<.6:c+=cv2.resize(np.random.normal(0,6,(H//4,W//4)),(W,H))[...,None]
    return np.clip(c,0,255).astype(np.uint8)
def bg(S):
    k=random.random();a=np.array([random.uniform(20,230) for _ in range(3)]) if random.random()<.5 else random.uniform(30,240)+np.random.uniform(-25,25,3);b=a+np.random.uniform(-60,60,3)
    g=np.linspace(0,1,S)[None,:,None]*random.random()+np.linspace(0,1,S)[:,None,None]*random.random();o=a*(1-g/2)+b*(g/2);o=np.broadcast_to(o,(S,S,3)).copy()
    for q in(4,16,64,200):
        n=np.random.normal(0,random.uniform(0,22),(q,random.choice([q,max(2,q//8)]),1));o+=cv2.resize(n,(S,S))[...,None]
    o=np.clip(o,0,255).astype(np.uint8).copy()
    if k<.5:
        for _ in range(random.randint(1,14)):
            cc=tuple(int(x) for x in np.random.randint(0,255,3))
            if random.random()<.5:cv2.putText(o,''.join(random.choices('ABKQ2345678',k=random.randint(1,6))),(random.randint(-50,S),random.randint(0,S)),random.randint(0,7),random.uniform(.5,4),cc,random.randint(1,8))
            else:cv2.rectangle(o,tuple(np.random.randint(-100,S,2).tolist()),tuple(np.random.randint(0,S+100,2).tolist()),cc,random.choice([-1,2,6]))
    return o
def scene(S=640):
    im=bg(S);own=np.full((S,S),-1,np.int16);ch=random.choice([random.uniform(130,260),random.uniform(220,520),random.uniform(400,900)]);n=random.randint(1,14 if ch<500 else 7);ds=random.sample(NM,n);sc=ch/H;info=[]
    mode=random.random();base=random.uniform(0,360);fan=random.uniform(4,18)*random.choice([1]*8+[-1]);px,py=random.uniform(.25,.75)*S,random.uniform(.25,.75)*S+0;rad=ch*random.uniform(.3,1.1);row=random.uniform(.2,.5)*ch;lite=random.uniform(.55,1.15)
    persp=np.eye(3);persp[2,0]=random.uniform(-3e-4,3e-4);persp[2,1]=random.uniform(-3e-4,3e-4)
    for i,d in enumerate(ds):
        c,bx=card(d)
        if mode<.5:an=base+fan*(i-n/2)+random.uniform(-3,3);t=np.radians(an);b0=np.radians(base);x,y=px+rad*(np.sin(t)-np.sin(b0)),py-rad*(np.cos(t)-np.cos(b0))
        elif mode<.75:an=base+random.uniform(-6,6);t=np.radians(base);x,y=px+np.cos(t)*row*(i-n/2),py+np.sin(t)*row*(i-n/2)
        else:an=random.uniform(0,360);x,y=random.uniform(0,S),random.uniform(0,S)
        t=np.radians(an);co,si=np.cos(t)*sc,np.sin(t)*sc;M=np.array([[co,-si,x-co*W/2+si*H/2],[si,co,y-si*W/2-co*H/2],[0,0,1]]);M=persp@M
        o=np.zeros((H,W),np.uint8);rr=random.randint(12,28);cv2.rectangle(o,(rr,0),(W-rr,H),255,-1);cv2.rectangle(o,(0,rr),(W,H-rr),255,-1)
        for q in((rr,rr),(W-rr,rr),(rr,H-rr),(W-rr,H-rr)):cv2.circle(o,q,rr,255,-1)
        ip=cv2.INTER_AREA if sc<.6 else cv2.INTER_LINEAR
        if sc<.6:
            f=max(.25,min(1,sc*1.4));c2=cv2.resize(c,None,fx=f,fy=f,interpolation=cv2.INTER_AREA);w=cv2.warpPerspective(c2,M@np.diag([W/c2.shape[1],H/c2.shape[0],1]),(S,S))
        else:w=cv2.warpPerspective(c,M,(S,S))
        a=cv2.warpPerspective(o,M,(S,S));sh=cv2.GaussianBlur(np.roll(a,(random.randint(-4,4),random.randint(-4,4)),(0,1)),(0,0),3)
        im=(im*(1-sh[...,None]/255*.35)).astype(np.uint8);A=a[...,None]/255.;im=(im*(1-A)+w*A*random.uniform(.93,1)).astype(np.uint8);own[a>127]=i
        for z in(bx,(W-bx[2],H-bx[3],W-bx[0],H-bx[1])):
            q=cv2.perspectiveTransform(np.float32([[[z[0],z[1]],[z[2],z[1]],[z[2],z[3]],[z[0],z[3]]]]),M)[0];info.append((i,d,q))
    lab=[]
    for i,d,q in info:
        ar=cv2.contourArea(q);m=np.zeros((S,S),np.uint8);cv2.fillPoly(m,[q.astype(int)],1);v=(m&(own==i)).sum()
        if ar<60 or v/ar<.85:continue
        x0,y0=q.min(0);x1,y1=q.max(0);x0,y0,x1,y1=max(0,x0),max(0,y0),min(S,x1),min(S,y1)
        if min(x1-x0,y1-y0)<9:continue
        lab.append(f'{NM.index(d)} {(x0+x1)/2/S:.5f} {(y0+y1)/2/S:.5f} {(x1-x0)/S:.5f} {(y1-y0)/S:.5f}')
    f=im.astype(float)*lite
    if random.random()<.35:
        yy,xx=np.mgrid[:S,:S];cx,cy=np.random.uniform(0,S,2);f+=(np.exp(-((xx-cx)**2+(yy-cy)**2)/(2*random.uniform(20,110)**2))*random.uniform(40,170))[...,None]
    if random.random()<.4:f=cv2.GaussianBlur(f,(0,0),random.uniform(.4,1.8))
    f=f*np.random.uniform(.88,1.12,3)+np.random.normal(0,random.uniform(0,8),f.shape);f=np.clip(f,0,255).astype(np.uint8)
    return cv2.imdecode(cv2.imencode('.jpg',f,[1,random.randint(35,95)])[1],1),lab
def job(a):
    d,i=a;random.seed(i);np.random.seed(i);im,l=scene();
    if not l and i%12:im,l=scene()
    cv2.imwrite(f'{d}/images/{i}.jpg',im,[1,92]);open(f'{d}/labels/{i}.txt','w').write('\n'.join(l))
if __name__=='__main__':
    d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);os.makedirs(d+'/images',exist_ok=True);os.makedirs(d+'/labels',exist_ok=True);cv2.setNumThreads(1)
    print(len(OKF),'fonts')
    with Pool(2) as p:p.map(job,[(d,i) for i in range(a,b)],chunksize=20)
