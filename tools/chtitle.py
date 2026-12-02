"""Overlay Korean chapter titles on VA/VB chapter movies (MDEC v3 re-encode of touched macroblocks)."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import scipy.ndimage as ndi
import mdec3 as M3, mdecimg as MI
from movsub import frame_sectors,build_bs
from cdecc import fix_sector_mode2form1
from iso import Disc
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
SEC=2352;DATA=24;VHDR=32;PAY=2016;W,H=320,240;NMB=300
TA=['드루이드 소녀','정의의 거래','걸어야 할 길을 찾아서','자경단','동경','약속','지울 수 없는 과거','휴식의 나날','장난스러운 풍경','그 다정함','기사의 선택, 그녀의 선택','음모','오리지널','최후의 승자','에덴','빛이 있는 동안 빛 속으로','인연','영원']
TB=['만남','거짓과 진실','법의 수호자','공방전','그녀의 방식','배덕의 향기','에덴의 단편','반성하고 있어요','그녀가 울던 날','소리 없는 흐름은 깊다','침묵의 나선','이단심문관','방황하는 마음','이단의 신부','다정한 거짓말','보이지 않는 사슬','꿈의 끝','안녕']
def label(i): return '최 종 장' if i==17 else f'제 {i+1} 장'   # orig label is letter-spaced (第１章)
import mdec as M
def decode(buf):
    ver=struct.unpack_from('<H',buf,6)[0]
    if ver==3: hd,bl,_=M3.decode_frame(buf,NMB)
    else: r=M.decode_frame(buf,NMB*6);hd,bl=r[0],r[1]
    hd['ver']=ver
    return hd,bl,MI.decode_image(bl,W,H,hd['qscale'])
def build(bl,hd):
    return build_bs(bl,hd['qscale']) if hd['ver']==3 else M.encode_blocks(bl,hd['qscale'],hd['ver'])
def fit_font(d,t,path,hgt,maxw):
    """largest size whose ink height <= measured original line height and width <= maxw"""
    for sz in range(40,8,-1):
        f=ImageFont.truetype(path,sz);bb=d.textbbox((0,0),t,font=f)
        if bb[3]-bb[1]<=hgt and bb[2]-bb[0]<=maxw: return f
    return f
def layer(lab,title,rows,inv):
    """rows: (label_y0,label_y1,title_y0,title_y1) measured from original; Korean drawn to the same ink height and centre"""
    img=Image.new('L',(W,H),0);d=ImageDraw.Draw(img)
    ly0,ly1,ty0,ty1=rows
    fb=fit_font(d,lab,os.path.join(ROOT,'SeoulHangangEB.ttf'),ly1-ly0+1,W-40)
    ft=fit_font(d,title,os.path.join(ROOT,'SeoulHangangB.ttf'),ty1-ty0+1,W-24)
    for t,f,y0,y1 in ((lab,fb,ly0,ly1),(title,ft,ty0,ty1)):
        bb=d.textbbox((0,0),t,font=f);w=bb[2]-bb[0];h=bb[3]-bb[1]
        d.text((W//2-w//2-bb[0],(y0+y1+1)//2-h//2-bb[1]),t,font=f,fill=255)
    return np.array(img)/255.0
def analyse(ref,inv):
    L=ref.mean(2);m=(L<120) if inv else (L>110)
    m[:50]=False;m[200:]=False
    ys=np.nonzero(m.any(1))[0];xs=np.nonzero(m.any(0))[0]
    # split rows into label / title by largest gap
    gaps=np.diff(ys);k=int(np.argmax(gaps))
    rows=(ys[0],ys[k],ys[k+1],ys[-1])
    box=(max(0,xs.min()-6),min(W,xs.max()+7),max(0,ys[0]-6),min(H,ys[-1]+7))
    return m,rows,box
def process(src,dst,name1,nameA,lab,title,log=print):
    d=Disc(src);fl={n:(l,s) for n,l,s,_,_ in d.walk()}
    l1,s1=fl[name1];fr1=list(frame_sectors(src,l1,(s1+2047)//2048))
    ref=None
    for k in (36,34,38,30,40,28,44):
        try: _,_,ref=decode(fr1[k][2]);break
        except Exception: pass
    inv=ref.mean()>128
    m,rows,box=analyse(ref,inv);bg=255.0 if inv else 0.0
    refc=abs(ref.mean(2)[m]-bg).mean()
    txt=layer(lab,title,rows,inv)
    # dilate text for outline-free soft edge is fine; touched MBs
    x0,x1,y0,y1=box
    bx=np.zeros((H,W));bx[y0:y1,x0:x1]=1
    jm=ndi.uniform_filter(ndi.binary_dilation(m,iterations=3).astype(float),3)
    tm=np.maximum(bx,txt>0)
    mbs=set()
    for my in range(15):
        for mx in range(20):
            if tm[my*16:my*16+16,mx*16:mx*16+16].any(): mbs.add((mx,my))
    fh=open(dst,'r+b');fs=open(src,'rb');stat=[]
    for name,lba,frs in ((nameA,fl[nameA][0],None),(name1,l1,fr1)):
        if frs is None: frs=list(frame_sectors(src,lba,(fl[name][1]+2047)//2048))
        nA=len(frs)
        for fi,(secs,info,buf) in enumerate(frs):
            try: hd,bl,img=decode(buf)
            except Exception: log('decode fail',name,fi);continue
            imgf=img.astype(np.float64)
            c=abs(imgf.mean(2)[m]-bg).mean()/refc
            if name==nameA: a=float(np.clip((fi-(nA-32))/14.0,0,1))   # fade-in near end of A movie
            else: a=float(np.clip(c*1.1,0,1)) if fi>10 else 1.0
            if a<0.02 and not (name==nameA and fi>=nA-34): continue
            ero=(ndi.grey_dilation if inv else ndi.grey_erosion)(imgf,size=(7,7,1))
            ero=ndi.uniform_filter(ero,size=(3,3,1))
            comp=imgf*(1-jm[...,None])+ero*jm[...,None]
            if inv: comp=comp*(1-bx[...,None])+255.0*bx[...,None]
            fg=0.0 if inv else 255.0
            comp=comp*(1-txt[...,None]*a)+fg*txt[...,None]*a
            comp=np.clip(comp,0,255).astype(np.uint8)
            base=list(bl);tset=set()
            for mx,my in mbs:
                i=(mx*15+my)*6;tset.update(range(i,i+6))
                base[i:i+6]=MI.encode_macroblock(comp[my*16:my*16+16,mx*16:mx*16+16],hd['qscale'],0,64)
            budget=len(secs)*PAY;nb=None
            for kmax in (999,40,30,24,20,16,13,10,8,6,4,2,0):
                nbl=[b if (j in tset or len(b['ac'])<=kmax) else dict(dc=b['dc'],ac=b['ac'][:kmax]) for j,b in enumerate(base)]
                bs=build(nbl,hd)
                if len(bs)<=budget: nb=bs;break
            if nb is None: log('over',name,fi);continue
            for k,si in enumerate(secs):
                fs.seek((lba+si)*SEC);s=bytearray(fs.read(SEC))
                chunk=nb[k*PAY:(k+1)*PAY];chunk=chunk+bytes(PAY-len(chunk))
                s[DATA+VHDR:DATA+VHDR+PAY]=chunk
                struct.pack_into('<I',s,DATA+12,len(nb));s[DATA+0x14:DATA+0x1C]=nb[:8]
                fix_sector_mode2form1(s);fh.seek((lba+si)*SEC);fh.write(s)
            stat.append(kmax)
    fh.close();return stat
def all_movies(src,dst,only=None,log=print):
    for r,T in (('A',TA),('B',TB)):
        for i in range(18):
            if only is not None and (r,i) not in only: continue
            n1=f'/V/V{r}{i+1:02d}1.BIN';nA=f'/V/V{r}{i+1:02d}0A.BIN'
            if r=='B' and i==11: n1='/V/VB121A.BIN'
            st=process(src,dst,n1,nA,label(i),(TA if r=='A' else TB)[i],log)
            log(r,i+1,len(st),min(st) if st else None)
if __name__=='__main__':
    only=None
    if len(sys.argv)>2: only={(sys.argv[1],int(sys.argv[2])-1)}
    elif len(sys.argv)>1: only={(r,i) for r in 'AB' for i in range(18) if (r,i)>=('A' if sys.argv[1][0]=='A' else 'B',int(sys.argv[1][1:])-1)}
    all_movies(os.path.join(ROOT,'Rebus (Japan).bin'),os.path.join(ROOT,'Rebus (Korean).bin'),only)
