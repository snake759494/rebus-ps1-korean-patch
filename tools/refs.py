import struct,sys
def refs(b,base,lo,hi):
    out=[]
    n=len(b)//4;W=struct.unpack('<%dI'%n,b[:n*4])
    for k in range(n):
        w=W[k]
        if w>>26==0xf:
            r=(w>>16)&31;h=(w&0xffff)<<16
            for j in range(k+1,min(n,k+8)):
                x=W[j];op=x>>26;rs=(x>>21)&31;im=x&0xffff;ims=im-0x10000 if im&0x8000 else im
                if rs==r and op in (9,0x20,0x21,0x23,0x24,0x25,0x28,0x29,0x2b):
                    v=(h+ims)&0xffffffff
                    if lo<=v<hi: out.append((base+k*4,v))
                    break
                if op==0xd and rs==r:
                    v=h|im
                    if lo<=v<hi: out.append((base+k*4,v))
                    break
    return out
if __name__=='__main__':
    f=sys.argv[1];base=int(sys.argv[2],16);lo=int(sys.argv[3],16);hi=int(sys.argv[4],16);skip=int(sys.argv[5],16) if len(sys.argv)>5 else 0
    b=open(f,'rb').read()[skip:]
    for a,v in refs(b,base,lo,hi): print(hex(a),hex(v))
