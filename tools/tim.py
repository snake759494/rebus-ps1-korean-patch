import struct,numpy as np
def parse(b,p):
    fl=struct.unpack_from('<I',b,p+4)[0];o=p+8;clut=None;cl_off=None
    if fl&8:
        cl=struct.unpack_from('<I',b,o)[0];cx,cy,cw,ch=struct.unpack_from('<HHHH',b,o+4)
        clut=np.frombuffer(b[o+12:o+cl],'<u2').reshape(ch,cw);cl_off=o+12;o+=cl
    bl,x,y,w,h=struct.unpack_from('<IHHHH',b,o)
    return dict(bpp=fl&7,clut=clut,cl_off=cl_off,x=x,y=y,w=w,h=h,pix_off=o+12,end=o+bl)
def pixels(b,t):
    raw=np.frombuffer(b[t['pix_off']:t['pix_off']+t['w']*2*t['h']],np.uint8).reshape(t['h'],t['w']*2)
    if t['bpp']==0:
        px=np.zeros((t['h'],t['w']*4),np.uint8);px[:,0::2]=raw&15;px[:,1::2]=raw>>4;return px
    if t['bpp']==1: return raw.copy()
def find_tims(b):
    import re;out=[]
    for m in re.finditer(rb'\x10\x00\x00\x00[\x00\x01\x02\x03\x08\x09]\x00\x00\x00',b):
        try:
            t=parse(b,m.start())
            if 0<t['w']<=1024 and 0<t['h']<=512 and t['end']<=len(b): t['p']=m.start();out.append(t)
        except Exception: pass
    return out
