import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tim import parse,pixels
import numpy as np
from PIL import Image,ImageDraw,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.join(HERE,'..')
LINES=[ # (x,y) top-left from original, text
 [(8,5,'마음먹은 대로 만물을 만들어 내는'),(8,22,'카르티아…')],
 [(8,42,'신대의 문자를 새기며 아득한 옛날부터'),(8,58,'카르티아와 함께 살아온 사람들…')],
 [(7,82,'카르티아의 불로 어둠을 밝히고'),(7,98,'카르티아의 바람으로 바다를 건너')],
 [(8,126,'카르티아의 흙에 씨앗을 뿌리고'),(8,142,'카르티아의 물로 길러 왔다…')],
 [(8,164,'그 땅의 이름은 레부스'),(8,180,'카르티아 문명이 번영하는 세계…')],
 [(9,203,'천 년 역사에 큰 다툼이 없는'),(9,219,'온화하고 평화로운 인간의 세계')],
 [(268,6,'그러나 불행히도 안녕은'),(268,22,'안일과 타락으로 바뀌어 갔고')],
 [(269,42,'그들이 카르티아의 은혜를 잊었을 때'),(269,58,'레부스에 파멸의 징조가 나타났다…')],
 [(270,82,'이 이야기는 동란의 레부스를 살아간'),(270,98,'어느 영웅에 관한 기록이다…')],
 [(273,121,'자유기사 토키사'),(270,137,'악을 거부하고 뜻대로 사는 소년')],
 [(270,162,'신관전사 라크리마'),(270,178,'아버지를 공경하며 법을 좇는 소녀')],
 [(272,202,'두 사람의 궤적을 좇는 자는 알리라'),(272,218,'크나큰 기쁨과 슬픔의 모든 것을…')],
]
def _bands(m,xs):
    r=m[:,xs].any(1);out=[];y=0
    while y<len(r):
        if r[y]:
            s=y
            while y<len(r) and r[y]:y+=1
            c=np.nonzero(m[s:y,xs].any(0))[0];out.append((s,y-s,int(c.min())+xs.start))
        y+=1
    return out
def _mask(s,size,font,thr):
    f=ImageFont.truetype(os.path.join(ROOT,font),size);i=Image.new('L',(600,60),0);ImageDraw.Draw(i).text((4,4),s,font=f,fill=255)
    a=np.array(i)>thr;ys=np.nonzero(a.any(1))[0];xs=np.nonzero(a.any(0))[0];return a[ys[0]:ys[-1]+1,xs[0]:xs[-1]+1]
def render(size=16,font='NanumSquareNeo-bRg.ttf',thr=110,orig=None):
    """place each line at the measured top-left of the original line, matched to its glyph height"""
    if orig is None:
        b=open(os.path.join(ROOT,'work','orig','D','D0252.BIN'),'rb').read();orig=pixels(b,parse(b,0x70e80))>3
    ob=_bands(orig,slice(0,256))+_bands(orig,slice(256,512))
    lines=[l for blk in LINES for l in blk];assert len(lines)==len(ob)
    a=np.zeros((240,512),np.uint8);over=[]
    for (x,y,s),(oy,oh,ox) in zip(lines,ob):
        lim=254 if ox<256 else 510
        for sz in range(size,11,-1):
            m=_mask(s,sz,font,thr)
            if m.shape[0]<=oh and ox+m.shape[1]<=lim: break
        else: over.append(s)
        h,w=m.shape;yy=oy+(oh-h)//2
        a[yy:yy+h,ox:ox+w][m]=15
    return a,over
def patch(b):
    b=bytearray(b);t=parse(bytes(b),0x70e80);a,over=render()
    assert not over,over
    lo=a[:,0::2]|(a[:,1::2]<<4)
    b[t['pix_off']:t['pix_off']+lo.size]=lo.astype(np.uint8).tobytes();return bytes(b)
if __name__=='__main__':
    a,over=render();print(over)
    Image.fromarray(a*17).resize((1024,480),0).save(os.path.join(ROOT,'work','shots','intro_ko.png'))
