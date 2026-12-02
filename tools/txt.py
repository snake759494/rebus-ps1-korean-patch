import struct,re
def blocks(b):
    res=[]
    for m in re.finditer(rb'\x0c\x00\x00\x00(....)\xff\xff\xff\xff',b,re.S):
        p=m.start();sz=struct.unpack('<I',m.group(1))[0]
        if sz>0x100000 or sz<4: continue
        t0=struct.unpack_from('<H',b,p+12)[0]
        if t0%2 or t0==0 or t0>sz: continue
        n=t0//2;offs=struct.unpack_from('<%dH'%n,b,p+12)
        if any(o>=sz or o<t0 for o in offs): continue
        strs=[]
        for o in offs:
            s=p+12+o;e=b.index(b'\0',s);strs.append(b[s:e])
        res.append((p,sz,offs,strs))
    return res
