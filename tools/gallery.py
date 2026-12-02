import sys,os,struct,re,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rle import dec
import numpy as np
from PIL import Image
def scan(b):
    hits=[]
    for m in re.finditer(rb'[\x00-\x03][\x00\x01]\x00\x00',b):
        p=m.start()
        if p%4 or p+16>len(b): continue
        t,sz,x,y,w,h=struct.unpack_from('<IIHHHH',b,p)
        if t&0xff in (0,1,2,3) and 16<sz<0x40000 and x<1024 and y<512 and 0<w<=320 and 0<h<=256 and (t>>8)&0xff in (0,1) and p+sz<=len(b):
            if t&0x100 or sz==16+w*h*2: hits.append(dict(p=p,t=t,sz=sz,x=x,y=y,w=w,h=h))
    return hits
def raw(b,c):
    d=b[c['p']+16:c['p']+c['sz']]
    if c['t']&0x100: d,_=dec(d,c['w']*c['h']*2)
    return d
def render(b,cs):
    out=[]
    for k,c in enumerate(cs):
        if c['h']==1 or (c['h']<=2 and c['w'] in(16,128,256)): continue
        d=raw(b,c)
        cl=next((x for x in cs[k+1:] if x['h']<=2),None)
        if cl is None: continue
        clut=np.frombuffer(raw(b,cl)[:cl['w']*2],'<u2')
        a=np.frombuffer(d,np.uint8).reshape(c['h'],c['w']*2)
        if cl['w']<=16:
            px=np.zeros((c['h'],c['w']*4),np.uint8);px[:,0::2]=a&15;px[:,1::2]=a>>4
        else: px=a
        col=clut[np.minimum(px,len(clut)-1)]
        out.append((c,np.dstack([(col&31)<<3,((col>>5)&31)<<3,((col>>10)&31)<<3]).astype(np.uint8)))
    return out
if __name__=='__main__':
    for f in sys.argv[2:]:
        b=open(f,'rb').read();ims=render(b,scan(b))[:40]
        if not ims: continue
        W=sum(i.shape[1] for _,i in ims[:8]);
        rows=[ims[i:i+6] for i in range(0,len(ims),6)]
        H=sum(max(i.shape[0] for _,i in r) for r in rows);Wd=max(sum(i.shape[1]+2 for _,i in r) for r in rows)
        o=Image.new('RGB',(Wd,H),(255,0,255));y=0
        for r in rows:
            x=0
            for c,i in r: o.paste(Image.fromarray(i),(x,y));x+=i.shape[1]+2
            y+=max(i.shape[0] for _,i in r)
        o.save(os.path.join(sys.argv[1],os.path.basename(f)+'.png'));print(f,len(ims),o.size)
