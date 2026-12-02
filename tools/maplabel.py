"""D0209: 36 battle-map records x 0x1e000. Label = 8bpp 240x31 at rec+0x1c280 (left text, right shadow), gray CLUT at rec+0x1c080."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,scipy.ndimage as nd
from imgpatch import bdf_mask
R=0x1e000;CL=0x1c080;LB=0x1c280;H=31;W=120
KO=['백작령 · 산책로', '백작령 · 유적지', '백작 저택 · 안뜰', '카이나스 마을·상점가', '세잎 연못', '산악지대·도적단 요새', '도적단의 동굴', '요괴의 숲', '고도 · 투기장', '초승달 호수', '기사단의 요새', '이드라스 · 대평원', '이드라스 왕립 문법원', '반란군 아퀼드 요새', '에덴', '에덴 · 에디피스', '제국 문법원\n(라스트 룸)', '제국 문법원 앞', '카이나스 마을 · 술집', '카이나스 마을·문법원', '카이나스 마을 · 신전', '자경단 · 뒤뜰', '세잎 연못', '백작령 · 산악지대', '백작령 · 유적지', '크로슬랜드 · 대하', '텍스트 발굴장', '고도 · 투기장', '국경선 · 평원', '국경선 · 산악지대', '국경선 · 산악지대', '이드라스·성채 뒷문', '에덴', '이드라스·지방 도시', '제국 문법원\n(엔트런스)', '펜타그램 · 대성당']
def text_mask(t):
    if chr(10) in t:
        ms=[text_mask(x) for x in t.split(chr(10))];w=max(m.shape[1] for m in ms)
        out=[]
        for m in ms:
            p=np.zeros((m.shape[0],w),bool);o=(w-m.shape[1])//2;p[:,o:o+m.shape[1]]=m;out+= [p,np.zeros((1,w),bool)]
        return np.vstack(out[:-1])
    m=bdf_mask(t,'Galmuri11.bdf',14)
    ys=np.nonzero(m.any(1))[0];xs=np.nonzero(m.any(0))[0]
    m=m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
    if m.shape[1]>W-4:   # squeeze horizontally if too wide
        idx=np.linspace(0,m.shape[1]-1,W-4).round().astype(int);m=m[:,idx]
    return m
def spread(m,tw):
    """widen mask to tw by distributing extra blank columns over the gaps between glyphs (orig labels are letter-spaced)"""
    col=m.any(0);gaps=[x for x in range(1,m.shape[1]) if not col[x] and col[x-1]]
    extra=tw-m.shape[1]
    if extra<=0 or not gaps: return m
    add=[min(4,extra*(i+1)//len(gaps)-extra*i//len(gaps)) for i in range(len(gaps))]
    parts=[];last=0
    for g,n in zip(gaps,add): parts+=[m[:,last:g],np.zeros((m.shape[0],n),bool)];last=g
    parts.append(m[:,last:]);return np.hstack(parts)
def tracked(s,tw):
    """letter-space whole characters (never inside a syllable) so the line approaches the original width tw"""
    m0=text_mask(s);n=len(s)-1
    if m0.shape[1]>=tw or n<1: return m0
    extra=min(tw-m0.shape[1],2*n)
    cs=[bdf_mask(c,'Galmuri11.bdf',14) for c in s];hh=max(c.shape[0] for c in cs);parts=[]
    for i,c in enumerate(cs):
        p=np.zeros((hh,c.shape[1]),bool);p[:c.shape[0]]=c;parts.append(p)
        if i<n: parts.append(np.zeros((hh,extra*(i+1)//n-extra*i//n),bool))
    m=np.hstack(parts);ys=np.nonzero(m.any(1))[0];xs=np.nonzero(m.any(0))[0]
    m=m[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1];return m if m.shape[1]<=tw else m0
def bands(m):
    r=m.any(1);out=[];y=0
    while y<len(r):
        if r[y]:
            s=y
            while y<len(r) and r[y]:y+=1
            c=np.nonzero(m[s:y].any(0))[0];out.append((s,y-s,int(c[0]),int(c[-1])-int(c[0])+1))
        y+=1
    return out
def label(t,lum,orig=None):
    """orig: list of (top,h,left,w) of the original text lines, measured from the original bitmap"""
    full=np.zeros((H,W),bool)
    lines=t.split(chr(10))
    if orig is None or len(orig)!=len(lines):
        m=text_mask(t);h,w=m.shape;y0=max(2,12-h//2);x0=(W-w)//2;full[y0:y0+h,x0:x0+w]=m
    else:
        for s_,(oy,oh,ox,ow) in zip(lines,orig):
            m=tracked(s_,ow);h,w=m.shape
            y0=oy+max(0,oh-h)//2;x0=min(W-w,max(0,ox+(ow-w)//2));full[y0:y0+h,x0:x0+w]=m
    d=nd.distance_transform_cdt(~full,metric='chessboard')
    L=np.where(full,31,0)
    S=np.select([d==0,d==1,d==2],[26,12,3],0)
    inv={}
    for i in range(1,256):
        inv.setdefault(int(lum[i]),i)
    def idx(a):
        o=np.zeros(a.shape,np.uint8)
        for v in np.unique(a):
            if v==0: continue
            k=min(inv,key=lambda q:abs(q-v));o[a==v]=inv[k]
        return o
    return np.hstack([idx(L),idx(S)])
def patch(data):
    b=bytearray(data)
    for k,t in enumerate(KO):
        base=k*R;clut=np.frombuffer(bytes(b[base+CL:base+CL+0x200]),'<u2');lum=clut&31
        a=np.frombuffer(bytes(b[base+LB:base+LB+H*240]),np.uint8).reshape(H,240)[:,:W]
        ob=[x for x in bands(lum[a]>=20) if x[1]>=5]
        img=label(t,lum,ob);b[base+LB:base+LB+H*240]=img.tobytes()
    return bytes(b)
if __name__=='__main__':
    from PIL import Image
    src=open(sys.argv[1],'rb').read();out=patch(src);rows=[]
    for k in range(len(KO)):
        clut=np.frombuffer(out[k*R+CL:k*R+CL+0x200],'<u2');a=np.frombuffer(out[k*R+LB:k*R+LB+H*240],np.uint8).reshape(H,240)
        g=((clut[a]&31)<<3).astype(np.uint8);rows.append(g);rows.append(np.full((2,240),90,np.uint8))
    Image.fromarray(np.vstack(rows)).resize((720,sum(r.shape[0] for r in rows)*3),Image.NEAREST).save(sys.argv[2])
