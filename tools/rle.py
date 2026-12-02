import struct
def dec(src,n):
    out=bytearray();i=0
    while len(out)<n:
        c=src[i];i+=1
        if c&0x80: out+=bytes([src[i]])*((c&0x7f)+3);i+=1
        else: out+=src[i:i+c+1];i+=c+1
    return bytes(out[:n]),i
def enc(d):
    out=bytearray();i=0;lit=bytearray()
    def flush():
        nonlocal lit
        while lit:
            ch=lit[:128];out.append(len(ch)-1);out.extend(ch);lit=lit[128:]
    while i<len(d):
        j=i
        while j<len(d) and d[j]==d[i] and j-i<130: j+=1
        if j-i>=3:
            flush();out.append(0x80|(j-i-3));out.append(d[i]);i=j
        else: lit.append(d[i]);i+=1
    flush();return bytes(out)
def chunks(b):
    p=0;res=[]
    while p+16<=len(b):
        t,sz,x,y,w,h=struct.unpack_from('<IIHHHH',b,p)
        if sz==0 or p+sz>len(b) or w==0: break
        res.append(dict(p=p,t=t,sz=sz,x=x,y=y,w=w,h=h));p+=sz
    return res
def tokens(src,n):
    """list of (in_off,in_len,out_off,out_len)"""
    out=0;i=0;t=[]
    while out<n:
        c=src[i]
        if c&0x80: l=(c&0x7f)+3;t.append((i,2,out,l));i+=2
        else: l=c+1;t.append((i,c+2,out,l));i+=c+2
        out+=l
    return t
def enc_tokens(d):
    t=[];i=0;lit=bytearray()
    def fl():
        nonlocal lit
        while lit: t.append(('L',bytes(lit[:128])));lit=lit[128:]
    while i<len(d):
        j=i
        while j<len(d) and d[j]==d[i] and j-i<130: j+=1
        if j-i>=3: fl();t.append(('R',d[i],j-i));i=j
        else: lit.append(d[i]);i+=1
    fl();return t
def tlen(t): return sum(2 if x[0]=='R' else 1+len(x[1]) for x in t)
def emit(t):
    o=bytearray()
    for x in t:
        if x[0]=='R': o.append(0x80|(x[2]-3));o.append(x[1])
        else: o.append(len(x[1])-1);o.extend(x[1])
    return bytes(o)
def enc_exact(d,target):
    t=enc_tokens(d);L=tlen(t)
    if L>target: return None
    # demote runs to literals while far below target
    k=0
    while L<target and k<len(t):
        x=t[k]
        if x[0]=='R':
            add=(1+x[2])-2+((x[2]-1)//128)
            if L+add<=target:
                lit=bytes([x[1]])*x[2];new=[('L',lit[q:q+128]) for q in range(0,len(lit),128)]
                t[k:k+1]=new;L+=add;k+=len(new);continue
        k+=1
    # split literals (+1 each)
    k=0
    while L<target and k<len(t):
        x=t[k]
        if x[0]=='L' and len(x[1])>=2:
            t[k:k+1]=[('L',x[1][:1]),('L',x[1][1:])];L+=1
        k+=1
    return emit(t) if L==target else None
def splice(src,orig_dec,new_dec):
    """return new stream same length as src's used part, re-encoding only changed span"""
    n=len(orig_dec);t=tokens(src,n);used=t[-1][0]+t[-1][1]
    diff=[k for k in range(n) if orig_dec[k]!=new_dec[k]]
    if not diff: return src[:used]
    a,b=diff[0],diff[-1]+1
    s=max(k for k,x in enumerate(t) if x[2]<=a)
    e=min([k for k,x in enumerate(t) if x[2]>=b]+[len(t)])
    o0=t[s][2];o1=t[e][2] if e<len(t) else n
    i0=t[s][0];i1=t[e][0] if e<len(t) else used
    # try exact; widen span if needed
    while True:
        mid=enc_exact(new_dec[o0:o1],i1-i0)
        if mid is not None: return src[:i0]+mid+src[i1:used]
        if e>=len(t) and s==0: raise ValueError('cannot fit')
        if e<len(t): e+=1
        if s>0: s-=1
        o0=t[s][2];o1=t[e][2] if e<len(t) else n
        i0=t[s][0];i1=t[e][0] if e<len(t) else used
