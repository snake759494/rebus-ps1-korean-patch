"""generic null-terminated SJIS string extractor for in-place replacement"""
import re
def is_text(s):
    try: t=s.decode('cp932')
    except: return None
    if not re.search(r'[\u3000-\u30ff\u4e00-\u9fff\uff01-\uff5e]',t): return None
    if re.search(r'[\x00-\x1f\x7f]',t): return None
    # reject single odd kanji garbage: require mostly kana/known
    return t
def extract(b,lo=0,hi=None,minch=1):
    hi=hi or len(b);out=[];i=lo
    pat=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e])+\x00')
    for m in pat.finditer(b,lo,hi):
        s=m.group()[:-1];st=m.start()
        # require preceded by 0 or start/align
        if st>0 and b[st-1]!=0: continue
        t=is_text(s)
        if t is None or len(t.strip())<minch: continue
        # slot: extend over zero padding up to 4-byte alignment only
        e=m.end()
        while e<hi and b[e]==0 and e%4: e+=1
        out.append({'off':st,'jp':t,'len':len(s),'slot':e-st-1})
    return out
