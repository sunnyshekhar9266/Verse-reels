#!/usr/bin/env python3
"""Text reel maker. Usage: reel.py config.json out.mp4 | reel.py config.json --sheet sheet.jpg
See README.md for the config format. Output is silent 1080x1920, 30 fps, H.264."""
import cv2,numpy as np,cairocffi as C,random,subprocess,sys,os,json
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1);W,H,FPS,XF=1080,1920,30,.34
if len(sys.argv)<3 or (sys.argv[2]=='--sheet' and len(sys.argv)<4):sys.exit('Usage: reel.py config.json out.mp4 | reel.py config.json --sheet sheet.jpg')
try:CF=json.load(open(sys.argv[1],encoding='utf-8'))
except (OSError,ValueError) as e:sys.exit(f'Cannot read the config: {e}')
BASE=os.path.dirname(os.path.abspath(sys.argv[1]))
if __name__=='__main__':
    from check_config import problems,font_missing
    bad=problems(CF,BASE)
    if bad:sys.exit('Please fix the config:\n'+'\n'.join('  - '+m for m in bad))
    if font_missing(CF.get('font','Great Vibes')):print(f"Warning: font \"{CF.get('font','Great Vibes')}\" is not installed, so another font will be used.",file=sys.stderr)
QW,QH,Y0={'square':(1080,1080,400),'full':(1080,1920,0),'tall':(1080,1350,270),'wide':(1080,860,500)}[CF.get('layout','square')]
T=float(CF['length']);S=CF['shots'];path=lambda p:p if os.path.isabs(p) else os.path.join(BASE,p)
ss=lambda a,b,t:(lambda z:z*z*(3-2*z))(min(1,max(0,(t-a)/(b-a))))
xs=np.arange(256)/255.
gm=lambda c:np.dstack([np.interp(xs,[0,.25,.5,.8,1],[q[k] for q in c])[None] for k in(2,1,0)]).astype(np.uint8)
LK={'gold':gm([(16,10,8),(74,44,24),(172,102,48),(242,168,84),(255,220,156)]),'dusk':gm([(14,11,26),(56,38,68),(146,80,104),(238,146,130),(255,204,176)]),'rose':gm([(24,10,16),(88,36,46),(190,88,80),(246,160,126),(255,216,186)]),
 'mist':gm([(20,20,16),(72,68,50),(150,136,104),(228,204,162),(252,238,208)]),'cold':gm([(6,11,20),(30,46,68),(84,108,130),(168,186,196),(226,230,226)]),'night':gm([(5,8,20),(18,30,58),(48,74,122),(124,154,194),(196,212,228)]),'ember':gm([(9,4,4),(56,16,12),(146,52,26),(232,142,66),(255,212,150)])}
def look(im,n,amt):
    if not n or n=='none':return im
    y=cv2.cvtColor(im,6)
    if n=='mono':   # almost black and white, reds kept
        h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);r=(((h[...,0]<7)|(h[...,0]>172))&(h[...,1]>120)).astype(np.float32);r=cv2.GaussianBlur(r,(0,0),2)[...,None]
        g=cv2.merge([y]*3).astype(np.float32)*np.array((1.02,.98,.95))*.92;return np.clip(g*(1-r)+im*r,0,255).astype(np.uint8)
    return cv2.addWeighted(cv2.LUT(cv2.merge([y]*3),LK[n]),amt,im,1-amt,0)
SRC={}
def load(s):
    k=(s['src'],s.get('t',0),s.get('look'),s.get('amount'))
    if k not in SRC:
        p=path(s['src']);v=p.lower().endswith(('.mp4','.mov','.mkv','.webm'));am=s.get('amount',.8 if v else .72)
        if v:
            c=cv2.VideoCapture(p);f=c.get(5) or 30;c.set(1,int(s.get('t',0)*f));n=int((s['dur']+.6)*f*s.get('speed',.6))+3;fr=[]
            while len(fr)<n:
                ok,i=c.read()
                if not ok:break
                fr.append(look(i,s.get('look'),am))
            assert len(fr)>1,('clip too short',p)
            SRC[k]=(fr,f*s.get('speed',.6))
        else:
            i=cv2.imread(p);assert i is not None,('cannot read',p);SRC[k]=([look(i,s.get('look'),am)],0)
    return SRC[k]
for i,s in enumerate(S):
    s['end']=S[i+1]['at'] if i+1<len(S) else T;s['dur']=s['end']-s['at']+XF;s.setdefault('from',[.5,.5,1.02]);s.setdefault('to',[s['from'][0],s['from'][1],s['from'][2]*1.12])
GOLD=((1,.86,.50),(.86,.58,.20));CR=((1,.98,.93),(.95,.90,.80));FT=CF.get('font','Great Vibes');SL=1 if CF.get('italic') else 0;Z=CF.get('size',132);TY=CF.get('text_y',.76)*QH
def words(L):
    o=[]
    for li,row in enumerate(L['rows']):
        g=False;ws=[]
        for w in row.split():
            a='*' in w;ws.append((w.replace('*',''),a))
        c=C.Context(C.ImageSurface(C.FORMAT_A8,8,8));c.select_font_face(FT,SL,0);z=Z*(1 if li==0 else .86);c.set_font_size(z);tw=sum(c.text_extents(w)[4] for w,_ in ws)+z*.28*(len(ws)-1);z*=min(1,940/tw);c.set_font_size(z);sp=z*.28
        wd=[c.text_extents(w)[4] for w,_ in ws];x=QW/2-(sum(wd)+sp*(len(ws)-1))/2;y=L.get('y',TY/QH)*QH+li*Z*.95
        for (w,gd),d in zip(ws,wd):
            s=C.ImageSurface(C.FORMAT_ARGB32,QW,QH);c=C.Context(s);c.select_font_face(FT,SL,0);c.set_font_size(z);c.move_to(x,y);c.text_path(w);col=GOLD if gd else CR;gr=C.LinearGradient(0,y-z*.7,0,y+z*.15);gr.add_color_stop_rgb(0,*col[0]);gr.add_color_stop_rgb(1,*col[1]);c.set_source(gr);c.fill_preserve();c.set_line_width(1.4);c.stroke()
            a=np.frombuffer(s.get_data(),np.uint8).reshape(QH,QW,4).astype(np.float32);y0,y1=max(0,int(y-z*1.15)),min(QH,int(y+z*.65));a=a[y0:y1].copy();m=a[...,3];sh=np.clip(cv2.GaussianBlur(m,(0,0),5)*.95+cv2.GaussianBlur(m,(0,0),24)*1.1,0,215)/255
            o.append([x-30,d+70,a,sh[...,None],y0,y1,gd]);x+=d+sp
    n=len(o);st=min(CF.get('word_step',.42),(L['until']-L['at']-1.1)/max(1,n))
    for k,q in enumerate(o):q.insert(0,L['at']+k*st)
    return o
TL=[(L['at'],L['until'],words(L)) for L in CF['lines']]
xx,yy=np.meshgrid(np.arange(QW,dtype=np.float32),np.arange(QH,dtype=np.float32));R=random.Random(CF.get('seed',4));ty=min(.62,TY/QH-.14)
VG=((1-.42*np.clip(((xx/QW-.5)**2+(yy/QH-.5)**2)*1.9,0,1))*(1-.42*np.clip((yy/QH-ty)/.3,0,1)*(1-.5*np.clip((yy/QH-ty-.45)/.2,0,1))))[...,None]
_g=np.random.default_rng(2);GR=[cv2.GaussianBlur(_g.normal(0,6,(QH,QW)).astype(np.float32),(0,0),.9)[...,None] for _ in range(5)]
STARS={}
def stars(k,im):
    if k not in STARS:
        g=cv2.cvtColor(im,6);lo=cv2.GaussianBlur(g,(0,0),6).astype(int);n=im.shape[0];pk=(g==cv2.dilate(g,np.ones((11,11))))&(g.astype(int)-lo>50)&(cv2.GaussianBlur(g,(0,0),22)<52)&(im[...,0].astype(int)>=im[...,2].astype(int)*.92);pk[int(n*.5):]=0
        STARS[k]=sorted([(int(x),int(y),int(g[y,x]),R.uniform(0,6.3),R.uniform(1.2,3)) for y,x in zip(*np.where(pk))],key=lambda q:-q[2])[:95]
    return STARS[k]
def petal(r,c0,c1):
    s=C.ImageSurface(C.FORMAT_ARGB32,r*4,r*4);c=C.Context(s);c.translate(2*r,2*r);c.move_to(0,r);c.curve_to(-r*1.1,r*.3,-r*.8,-r*.9,0,-r*.85);c.curve_to(r*.9,-r*.8,r,r*.3,0,r);g=C.LinearGradient(0,-r,0,r);g.add_color_stop_rgb(0,*c0);g.add_color_stop_rgb(1,*c1);c.set_source(g);c.fill();return np.frombuffer(s.get_data(),np.uint8).reshape(4*r,4*r,4).astype(np.float32).copy()
SP={'petals':[petal(r,(1,.95,.84),(.80,.62,.42)) for r in(9,13,18,28)],'redpetals':[petal(r,(.80,.12,.14),(.38,.03,.06)) for r in(9,13,18,26)],'leaves':[petal(r,(.86,.56,.20),(.46,.24,.07)) for r in(6,9,12)],'wheat':[petal(r,(1,.84,.46),(.74,.48,.16)) for r in(4,6)]}
CNT={'petals':30,'redpetals':30,'leaves':12,'wheat':44}
PT=[(R.uniform(0,1),R.uniform(0,1),R.random(),R.uniform(0,6.3),R.uniform(.7,1.5)) for _ in range(260)]
def blit(im,sp,X,Y):
    h,w=sp.shape[:2];x0,y0=int(X-w/2),int(Y-h/2);a0,b0,a1,b1=max(0,x0),max(0,y0),min(QW,x0+w),min(QH,y0+h)
    if a1>a0 and b1>b0:c=sp[b0-y0:b1-y0,a0-x0:a1-x0];im[b0:b1,a0:a1]=im[b0:b1,a0:a1]*(1-c[...,3:]/255)+c[...,:3]
dot=lambda l,X,Y,r,a:cv2.circle(l,(int(X*8),int(Y*8)),max(4,int(r*8)),float(a),-1,cv2.LINE_AA,3)
BR,BLm=lambda l,s:cv2.GaussianBlur(l,(0,0),s),(270,int(270*QH/QW))
def shot(i,t):
    s=S[i];fr,rate=load(s);u=max(0,t-s['at']+XF);im=fr[0]
    if rate:
        q=min(u*rate,len(fr)-1.001);j=int(q);a=q-j;im=cv2.addWeighted(fr[j],1-a,fr[j+1],a,0)
    w=min(1,u/s['dur']);w=w*.75+.25*w*w*(3-2*w);h_,w_=im.shape[:2];cx,cy,z=[a+(b-a)*w for a,b in zip(s['from'],s['to'])];k=max(QW/w_,QH/h_)*max(1,z);hw,hh=QW/2/k,QH/2/k;cx=min(max(cx*w_,hw),w_-hw);cy=min(max(cy*h_,hh),h_-hh)
    M=np.float32([[k,0,QW/2-cx*k],[0,k,QH/2-cy*k]]);o=cv2.warpAffine(im,M,(QW,QH),flags=cv2.INTER_CUBIC,borderMode=1)
    if s.get('flip'):o=o[:,::-1]
    if rate:o=cv2.addWeighted(o,1.35,BR(o,3),-.35,0)
    o=o.astype(np.float32);fx=s.get('fx',[]);fx=[fx] if isinstance(fx,str) else fx;N=QH/1080
    for f_ in fx:
        ly=np.zeros((QH,QW),np.float32)
        if f_=='rain':
            for x,y,r,p,f in PT[:int(170*N)]:
                v=1500+900*r;Y=(y*QH+v*t)%(QH+160)-80;X=(x*(QW+120)-.1*Y)%(QW+80)-20;l=26+34*r;cv2.line(ly,(int(X),int(Y)),(int(X+l*.1),int(Y-l)),float(60+80*r),1+(r>.8),cv2.LINE_AA)
            o+=(BR(ly,.8)*.75)[...,None]*np.array((1,.95,.88),np.float32)
        elif f_=='glow':
            fl=.5+.22*np.sin(t*11)+.16*np.sin(t*17.3+1)+.12*np.sin(t*5.1);b=np.clip(o.min(2)*.5+o[...,2]*.5-165,0,90)/90;bl=cv2.resize(BR(cv2.resize(b,BLm,interpolation=3),9),(QW,QH));o+=(bl*fl)[...,None]*np.array((34,96,190),np.float32)*1.5
        elif f_=='stars':
            for x,y,b,p,f in stars(s['src'],im):
                X,Y=x*k+M[0,2],y*k+M[1,2];X=QW-X if s.get('flip') else X
                if not(3<X<QW-3 and 3<Y<QH-3):continue
                a=max(0,np.sin(t*f*2+p))**3*(b/255);dot(ly,X,Y,1.5+(b>190)*1.2,255*a);q=int((9+12*(b>215))*a)
                if b>165 and (x*7+y)%5==0 and q>2:
                    for d in((q,0),(0,q)):cv2.line(ly,(int(X)-d[0],int(Y)-d[1]),(int(X)+d[0],int(Y)+d[1]),float(170*a),1,cv2.LINE_AA)
            v=(t-s['at']-.8)/.75
            if 0<v<1:
                x1,y1=QW*(.5+.33*v),QH*(.07+.12*v)
                for j in range(16):cv2.line(ly,(int(x1-j*13),int(y1-j*5.4)),(int(x1-(j+1)*13),int(y1-(j+1)*5.4)),float(220*(1-j/16)*np.sin(np.pi*v)),2,cv2.LINE_AA)
            o+=(ly+BR(ly,4)*2)[...,None]*np.array((1,.95,.86),np.float32)
        elif f_ in('dust','embers'):
            e_=f_=='embers'
            for x,y,r,p,f in PT[:int((90 if e_ else 70)*N)]:
                X=(x*QW+26*np.sin(t*.5*f+p)+(22 if e_ else 9)*t)%QW;Y=(y*QH-((50+70*r) if e_ else (14+20*r))*t)%QH;dot(ly,X,Y,1+2.1*r,(70+120*abs(np.sin(t*f*(3 if e_ else 1)+p))))
            o+=(BR(ly,1)+BR(ly,6)*(1.7 if e_ else 1))[...,None]*(np.array((.2,.55,1),np.float32) if e_ else np.array((.38,.74,1),np.float32)*.8)
        elif f_=='snow':
            for j,(x,y,r,p,f) in enumerate(PT[:int(120*N)]):
                dot(ly,(x*QW+30*np.sin(t*.9*f+p)+(20+40*r)*t)%QW,(y*QH+(70+190*r)*t)%QH,1.2+3.6*r**2+(j%23==0)*7,215 if j%23 else 110)
            o+=(BR(ly,1.6)*.85)[...,None]*np.array((.94,.95,1),np.float32)
        elif f_ in SP:
            for j,(x,y,r,p,f) in enumerate(PT[:int(CNT[f_]*N)]):
                sp=SP[f_][j%len(SP[f_])];wh=f_=='wheat';X=(x*QW+46*np.sin(t*f+p)+((170+90*r) if wh else 26)*t+80)%(QW+120)-60;Y=(y*QH+(36*r if wh else 90+80*r)*t+60)%(QH+120)-60;h=sp.shape[0];q=cv2.warpAffine(sp,cv2.getRotationMatrix2D((h/2,h/2),np.degrees(t*f*1.6+p),1),(h,h));q=cv2.resize(q,(h,max(3,int(h*(.4+.6*abs(np.cos(t*f*1.9+p)))))))
                blit(o,BR(q,4) if h>90 else q,X,Y)
    return o
def frame(t,n=0):
    i=max(j for j in range(len(S)) if t>=S[j]['at']-(XF if j else 0));o=shot(i,t)
    if i and t<S[i]['at']:a=ss(S[i]['at']-XF,S[i]['at'],t);o=(shot(i-1,t)*(1-a)+o*a)*(1+.16*np.sin(np.pi*a))
    o+=cv2.resize(BR(np.clip(cv2.resize(o,BLm,interpolation=3)-150,0,255),8),(QW,QH))*.34;o*=VG
    for a,e,L in TL:
        if not a-.1<=t<e:continue
        out=1-ss(e-.42,e-.05,t)
        for t0,x,w,c,sh,y0,y1,gd in L:
            u=ss(t0,t0+.62,t)
            if u<=0:continue
            rv=np.clip((x+w*u*1.12-xx[0])/46,0,1)[None,:,None]*out;r=o[y0:y1]*(1-sh*rv*.8);A=c[...,3:]/255*rv;r=r*(1-A)+c[...,:3]*rv
            if gd:r+=A*np.exp(-((xx[y0:y1]+.35*(yy[y0:y1]-y1)-(x+((t-t0-.7)%3.2)/1.1*w*1.2))/26)**2)[...,None]*np.array((150,190,200),np.float32)
            o[y0:y1]=r
    o=np.clip(o+GR[(n//2)%5],0,255)*(.15+.85*ss(0,.7,t))*(1-ss(T-.9,T-.08,t));f=np.zeros((H,W,3),np.uint8);f[Y0:Y0+QH]=o;return f
def part(a):
    x,y,o=a;p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
    for n in range(x,y):p.stdin.write(frame(n/FPS,n).tobytes())
    p.stdin.close();assert p.wait()==0;return o
if __name__=='__main__':
    if sys.argv[2]=='--sheet':
        ts=[(a+(e-a)*.84) for a,e,_ in TL]+[(S[-1]['at']+T)/2];f=[cv2.resize(frame(t)[Y0:Y0+QH],(270,int(270*QH/QW)),interpolation=3) for t in ts];cv2.imwrite(sys.argv[3],np.hstack(f))
    else:
        out=sys.argv[2];N=round(T*FPS);w=max(1,os.cpu_count() or 1);e=[N*i//w for i in range(w+1)];j=[(e[i],e[i+1],f'{out}.{i}.part.mp4') for i in range(w)]
        with ProcessPoolExecutor(w) as ex:ps=list(ex.map(part,j))
        open(out+'.txt','w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in ps));subprocess.check_call(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',out+'.txt','-c','copy','-movflags','+faststart',out])
        for p in ps+[out+'.txt']:os.remove(p)
        print('done',out,T,'s')
