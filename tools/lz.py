def dec(src,n,variant):
    out=bytearray();i=0
    lit1,msb,offbits,lenadd,rel=variant
    while len(out)<n and i<len(src):
        f=src[i];i+=1
        for k in range(8):
            if len(out)>=n or i>=len(src): break
            bit=(f>>(7-k))&1 if msb else (f>>k)&1
            if bit==lit1:
                out.append(src[i]);i+=1
            else:
                if i+1>=len(src): return out,i
                a,b=src[i],src[i+1];i+=2
                if offbits==12: off=a|((b&0xf0)<<4);ln=(b&15)+lenadd
                elif offbits==-12: off=(a<<4)|(b>>4);ln=(b&15)+lenadd
                elif offbits==13: off=a|((b&0xf8)<<5);ln=(b&7)+lenadd
                else: off=((a&0xf)<<8)|b;ln=(a>>4)+lenadd
                if rel: s=len(out)-off-1 if rel==1 else len(out)-off
                else: s=off
                for j in range(ln):
                    out.append(out[s+j] if 0<=s+j<len(out) else 0)
    return out,i
