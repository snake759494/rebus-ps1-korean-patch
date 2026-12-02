import sys,os,json,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kr
from txt import blocks
from disc import Writer
W=kr.W
ORIG=os.path.join(W,'..','Rebus (Japan).bin');OUT=os.environ.get('OUT') or os.path.join(W,'..','Rebus (Korean).bin')
def load_tr():
    jp=json.load(open(os.path.join(W,'tr','jp_lines.json'),encoding='utf-8'))
    tr={}
    import glob
    for f in sorted(glob.glob(os.path.join(W,'tr','out*.json'))):
        for k,v in json.load(open(f,encoding='utf-8')).items(): tr[jp[int(k)]]=v
    for f in sorted(glob.glob(os.path.join(W,'tr','extra*.json'))):
        tr.update(json.load(open(f,encoding='utf-8')))
    return tr
def rebuild_blocks(data,tr,enc,stats):
    data=bytearray(data)
    for p,sz,offs,strs in blocks(bytes(data)):
        js=[s.decode('cp932') for s in strs]
        ks=[enc.enc(tr[j]) if j in tr else s for j,s in zip(js,strs)]
        n=len(offs);tab=bytearray();body=bytearray();cur=n*2
        for k in ks: tab+=struct.pack('<H',cur);body+=k+b'\0';cur+=len(k)+1
        new=tab+body
        if len(new)>sz-4:
            stats['over'].append((p,len(new)-(sz-4)));continue
        data[p+12:p+8+sz]=new+b'\0'*(sz-4-len(new))
        stats['ok']+=1
    return bytes(data)
def collect_chars(tr):
    s=set()
    for v in tr.values(): s|={c for c in kr.norm(v) if kr.is_hangul(c)}
    return s
def jload(n,default=None):
    p=os.path.join(W,'tr',n)
    return json.load(open(p,encoding='utf-8')) if os.path.exists(p) else default
def misc_chars():
    s=set()
    for m in (jload('misc_d_ko.json',{}) or {}).values():
        for _,v in m.values(): s|={c for c in v if kr.is_hangul(c)}
    for n in ('misc_a_ko.json','misc_b_ko.json','misc_c_ko.json','misc_e_ko.json'):
        for v in (jload(n,{}) or {}).values():
            if isinstance(v,list): v=v[1]
            if v: s|={c for c in kr.norm(v) if kr.is_hangul(c)}
    for pn in ('pool3_ko.json','pool4_ko.json'):
        pd=jload(pn)
        if pd: s|={c for c in pd['ko'] if kr.is_hangul(c)}
    for a,b in jload('pool_ko.json',[])+jload('pool2_ko.json',[]): s|={c for c in b if kr.is_hangul(c)}
    import intro
    for blk in intro.LINES:
        for _,_,t in blk: pass
    return s
def put_str(data,off,slot,kb,warn,tag):
    if len(kb)>slot:
        warn.append((tag,hex(off),len(kb),slot));return
    data[off:off+slot+1]=kb+bytes(1)*(slot+1-len(kb))
def patch_misc(files,enc,warn):
    src=jload('misc_src.json');ids=jload('misc_a_ids.json');ka=jload('misc_a_ko.json',{})
    amap={ids[int(k)]:v for k,v in ka.items() if v}
    for f,xs in src.items():
        if f in ('D0208','D0501'): continue
        d=files[f]
        for e in xs:
            if e['jp'] in amap: put_str(d,e['off'],e['slot'],enc.enc(amap[e['jp']]),warn,f)
    kb=jload('misc_b_ko.json',{});kc=jload('misc_c_ko.json',{})
    d=files['D0208']
    for i,e in enumerate(src['D0208']):
        v=kb.get(str(i))
        if v: put_str(d,e['off'],e['slot'],enc.enc(v),warn,'D0208')
    for off,(slot,v) in kc.items():
        put_str(d,int(off),slot,enc.enc(v),warn,'D0208c')
    for f,m in (jload('misc_d_ko.json',{}) or {}).items():
        for off,(slot,v) in m.items(): put_str(files[f],int(off,16),slot,enc.enc(v),warn,f+'d')
    es=jload('misc_e_src.json',{});ek=jload('misc_e_ko.json',{}) or {}
    for f,xs in es.items():
        for e in xs:
            v=ek.get(str(e['id']))
            if v: put_str(files[f],e['off'],e['slot'],enc.enc(v),warn,f+'e')
    p2=jload('pool2_ko.json')
    if p2:
        out=bytearray()
        for a,b in p2:
            t=kr.norm(b);t=t+'　'*(len(a)-len(t));out+=enc.enc(t)
        assert len(out)==459*2
        files['D0300'][0x4a998:0x4a998+len(out)]=out
    for pn,fn,off in (('pool3_ko.json','D0300',0x4a654),('pool4_ko.json','EXE',0x30db8)):
        pd=jload(pn)
        if pd:
            kb=enc.enc(pd['ko']);assert len(kb)==len(pd['jp'])*2,pn
            files[fn][off:off+len(kb)]=kb
    pool=jload('pool_ko.json')
    if pool:
        out=bytearray()
        for a,b in pool:
            t=kr.norm(b.replace(' ','　'));t=t+'　'*(len(a)-len(t))
            assert len(t)==len(a),(a,b)
            out+=enc.enc(t)
        assert len(out)==1431*2
        files['D0300'][0x4b120:0x4b120+len(out)]=out
        files['D0501'][0xba0:0xba0+len(out)]=out
def main():
    tr=load_tr()
    enc=kr.Enc(collect_chars(tr)|misc_chars())
    w=Writer(ORIG,OUT)
    exe=open(os.path.join(W,'orig','SLPS_013.43'),'rb').read()
    exe,nk,nh=kr.patch_font(exe,enc);print('font keep',nk,'hangul',nh)
    names=['D0200','D0250','D0103','D0300','D0302','D0303','D0304','D0310','D0400','D0410','D0415','D0417','D0450','D0208','D0501','D0210','D0213','D0453','D0460','D0461','D0237']
    files={n:bytearray(open(os.path.join(W,'orig','D',n+'.BIN'),'rb').read()) for n in names}
    files['EXE']=bytearray(exe);warn=[]
    patch_misc(files,enc,warn);print('misc warn',len(warn),warn[:10])
    w.put('/SLPS_013.43',bytes(files.pop('EXE')))
    import intro
    files['D0252']=bytearray(intro.patch(open(os.path.join(W,'orig','D','D0252.BIN'),'rb').read()))
    import imgpatch
    if not os.environ.get('NONOTICE'): files['D0102']=bytearray(imgpatch.patch_notice(open(os.path.join(W,'orig','D','D0102.BIN'),'rb').read()))
    if not os.environ.get('NOTITLE'): files['D0401']=bytearray(imgpatch.patch_title(open(os.path.join(W,'orig','D','D0401.BIN'),'rb').read()))
    import maplabel;files['D0209']=bytearray(maplabel.patch(open(os.path.join(W,'orig','D','D0209.BIN'),'rb').read()))
    for n,d in files.items(): w.put(f'/D/{n}.BIN',bytes(d))
    for f in ['D0204','D0205','D0211','D0212']:
        st={'ok':0,'over':[]}
        d=rebuild_blocks(open(os.path.join(W,'orig','D',f+'.BIN'),'rb').read(),tr,enc,st)
        w.put(f'/D/{f}.BIN',d);print(f,st['ok'],'over',len(st['over']),st['over'][:5])
    w.close()
    import movcache;print('movies cached',movcache.apply(OUT))
if __name__=='__main__': main()
