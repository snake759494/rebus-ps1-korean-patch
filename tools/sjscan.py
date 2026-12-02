import sys,glob,os
def runs(b,minlen=8):
    i=0;n=len(b);res=[]
    while i<n:
        j=i;cnt=0
        while j+1<n and (0x81<=b[j]<=0x9f or 0xe0<=b[j]<=0xea) and 0x40<=b[j+1]<=0xfc and b[j+1]!=0x7f:
            j+=2;cnt+=1
        if cnt>=minlen: res.append((i,cnt));i=j
        else:i+=1
    return res
for f in sorted(glob.glob(sys.argv[1]+'/**/*',recursive=True)):
    if os.path.isdir(f):continue
    b=open(f,'rb').read();r=runs(b,4)
    if r: print(f,len(r),sum(c for _,c in r), b[r[0][0]:r[0][0]+40].decode('cp932','replace'))
