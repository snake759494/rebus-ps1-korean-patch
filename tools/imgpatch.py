"""Patch RLE image chunks (D0102 notice, D0401 title)"""
import sys,os,struct;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from rle import dec,enc
from gallery import scan,raw
import kr
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
_F={}
def bdf(name):
    if name not in _F: _F[name]=kr.load_bdf(os.path.join(ROOT,'work','fonts',name))
    return _F[name]
def bdf_mask(text,name,asc):
    g=bdf(name);w=sum(g[ord(c)]['dw'] for c in text);H=asc+4
    m=np.zeros((H,w+2),bool);x=0
    for c in text:
        gl=g[ord(c)];bw,bh,xo,yo=gl['bbx'];nb=((bw+7)//8)*8
        top=asc-(yo+bh)
        for i,r in enumerate(gl['rows']):
            for k in range(bw):
                if r>>(nb-1-k)&1:
                    yy=top+i;xx=x+xo+k
                    if 0<=yy<H and 0<=xx<m.shape[1]: m[yy,xx]=True
        x+=gl['dw']
    return m
def ttf_mask(text,font,size,thr=110):
    f=ImageFont.truetype(os.path.join(ROOT,font),size);bb=f.getbbox(text)
    im=Image.new('L',(bb[2]+4,bb[3]+4),0);ImageDraw.Draw(im).text((2,2),text,font=f,fill=255)
    a=np.array(im);ys,xs=np.where(a>thr);return a[ys.min():ys.max()+1,xs.min():xs.max()+1]>thr
class ImgFile:
    def __init__(s,data):
        s.b=bytearray(data);s.cs=scan(bytes(data));s.mod={}
    def image(s,k):
        c=s.cs[k];a=np.frombuffer(raw(bytes(s.b),c),np.uint8).reshape(c['h'],c['w']*2).copy()
        cl=next(x for x in s.cs[k+1:] if x['h']<=2)
        clut=np.frombuffer(raw(bytes(s.b),cl)[:cl['w']*2],'<u2')
        rgb=np.stack([(clut&31)<<3,((clut>>5)&31)<<3,((clut>>10)&31)<<3],1).astype(int)
        return a,rgb
    def set(s,k,a): s.mod[k]=a
    def build(s):
        out=bytearray()
        for k,c in enumerate(s.cs):
            p=c['p'];body=bytes(s.b[p+16:p+c['sz']])
            hdr=bytearray(s.b[p:p+16])
            if k in s.mod:
                from rle import splice
                n=c['w']*c['h']*2;od,_=dec(body,n)
                nb=splice(body,od,s.mod[k].tobytes())
                body=nb+body[len(nb):]
            chunk=hdr+body
            while len(chunk)%4: chunk+=b'\0'
            out+=chunk
        assert len(out)<=len(s.b),(len(out),len(s.b))
        return bytes(out+s.b[len(out):])
def nearest(rgb,col): return int(np.argmin(((rgb-np.array(col))**2).sum(1)))
def stamp(a,mask,x,y,idx,outline=None):
    h,w=mask.shape
    if outline is not None:
        from scipy.ndimage import binary_dilation
        om=binary_dilation(np.pad(mask,1),iterations=1)
        a[y-1:y-1+h+2,x-1:x-1+w+2][om]=outline
    a[y:y+h,x:x+w][mask]=idx
NOTICE=[(64,'게임 플레이 전에',None),(90,'이 게임을 플레이하실 때',None),(103,'[스테레오 헤드폰]을',None),(115,'사용하시면 더욱 효과적인',None),(127,'[입체 음향]으로',None),(139,'전투를 즐기실 수 있습니다.',None),(151,'꼭 한번 시험해 보세요.',None)]
def patch_notice(data):
    f=ImgFile(data);k=[i for i,c in enumerate(f.cs) if c['p']==0x2808][0]
    a,rgb=f.image(k);bg=a[0,0]
    a[60:165,40:290]=bg
    W=nearest(rgb,(232,232,232));C=nearest(rgb,(64,224,232));Y=nearest(rgb,(240,216,64));o_=f.image(k)[0][64:78,90:228];u=np.unique(o_[o_!=bg]);T=int(u[np.argmax(rgb[u].sum(1))]);o_=f.image(k)[0][89:99,80:239];u=np.unique(o_[o_!=bg]);W=int(u[np.argmax(rgb[u].sum(1))])
    for y,t,_ in NOTICE:
        if y==64:
            m=ttf_mask(t,'NanumSquareNeo-bRg.ttf',15);stamp(a,m,159-m.shape[1]//2,y,T);continue  # orig title: top 64, 14px tall, centred x=158.5, own grey;continue
        # segments with [colored] parts
        segs=[];cur='';col=W
        for ch in t:
            if ch=='[': segs.append((cur,W));cur=''
            elif ch==']': segs.append((cur,C if '헤드폰' in cur else Y));cur=''
            else: cur+=ch
        segs.append((cur,W));x=80
        for s_,cc in segs:
            if not s_: continue
            m=bdf_mask(s_,'Galmuri9.bdf',9);stamp(a,m,x,y-1,cc);x+=m.shape[1]-2
    f.set(k,a);return f.build()
def patch_title(data):
    f=ImgFile(data);k=[i for i,c in enumerate(f.cs) if c['p']==0x43fc][0]
    a,rgb=f.image(k)
    m=ttf_mask('레부스','SeoulHangangEB.ttf',13,100)
    L=nearest(rgb,(240,224,200));D=nearest(rgb,(24,8,8))
    stamp(a,m,160-m.shape[1]//2,129,L,D)
    f.set(k,a);return f.build()
def preview():
    from gallery import render
    for name,fn,off in (('D0102',patch_notice,0x2808),('D0401',patch_title,0x43fc)):
        d=fn(open(os.path.join(ROOT,'work','orig','D',name+'.BIN'),'rb').read())
        for c,i in render(d,scan(d)):
            if c['p']>=off-4 and c['w']>=150: Image.fromarray(i).resize((640,480),0).save(os.path.join(ROOT,'work','shots',name+'_ko.png'));break
if __name__=='__main__': preview()
