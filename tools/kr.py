"""Hangul code assignment + 12x12 font builder for Rebus (EXE font at 0x800424d0)."""
import struct,os,json
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','work')
EXE_O=lambda a:a-0x80010000+0x800
FONT=0x800424ac; CNT=0x8004b4ac; TAB=0x8004b4b0; NMAX=1992
# full-width conversions for ASCII punctuation in translations
FW={',':'，','.':'．','!':'！','?':'？','(':'（',')':'）',':':'：','~':'～','-':'－','%':'％','/':'／','+':'＋','&':'＆','\'':'’','"':'”'}
def norm(s):
    out=[];i=0
    import re
    parts=re.split(r'(%C[A-Z])',s)
    if len(parts)>1: return ''.join(p if re.fullmatch(r'%C[A-Z]',p) else norm(p) for p in parts)
    for c in s:
        if c in FW: c=FW[c]
        elif '0'<=c<='9' or 'A'<=c<='Z' or 'a'<=c<='z': c=chr(ord(c)+0xFEE0)
        out.append(c)
    return ''.join(out)
def sj_codes():
    """valid SJIS kanji-range codes ascending from 0x889F"""
    for lead in list(range(0x88,0xa0))+list(range(0xe0,0xeb)):
        for t in list(range(0x40,0x7f))+list(range(0x80,0xfd)):
            c=lead<<8|t
            if c>=0x889f: yield c
class Enc:
    def __init__(s,hangul_chars):
        s.hmap={}
        g=sj_codes()
        for ch in sorted(hangul_chars): s.hmap[ch]=next(g)
    def enc(s,text):
        text=norm(text);out=bytearray()
        for c in text:
            if c in s.hmap: out+=struct.pack('>H',s.hmap[c])
            elif c==' ': out+=b' '
            else:
                b=c.encode('cp932');out+=b
        return bytes(out)
def is_hangul(c): return '\uac00'<=c<='\ud7a3'
# ---- Galmuri11 bdf ----
def load_bdf(path):
    g={};cur=None
    for line in open(path,encoding='utf-8'):
        p=line.split()
        if not p: continue
        if p[0]=='ENCODING': cur={'cp':int(p[1])}
        elif p[0]=='DWIDTH': cur['dw']=int(p[1])
        elif p[0]=='BBX': cur['bbx']=list(map(int,p[1:5]))
        elif p[0]=='BITMAP': cur['rows']=[]
        elif p[0]=='ENDCHAR': g[cur['cp']]=cur;cur=None
        elif cur is not None and 'rows' in cur: cur['rows'].append(int(p[0],16))
    return g
_B=None
def glyph12(ch):
    """12x12 list of 12-bit ints for Galmuri11 char"""
    global _B
    if _B is None: _B=load_bdf(os.path.join(W,'fonts','Galmuri11.bdf'))
    gl=_B[ord(ch)];w,h,xo,yo=gl['bbx'];nb=((w+7)//8)*8
    rows=[0]*12
    ascent=10   # baseline row index (rows 0..10 above, Galmuri hangul ~11 tall incl descent)
    top=ascent-(yo+h)+1
    for i,r in enumerate(gl['rows']):
        y=top+i
        if 0<=y<12:
            bits=r>>(nb-w) if nb>w else r
            v=0
            for x in range(w):
                if bits>>(w-1-x)&1:
                    X=xo+x
                    if 0<=X<12: v|=1<<(11-X)
            rows[y]=v
    return rows
def pack12(rows):
    bits=0
    for r in rows: bits=(bits<<12)|r
    return bits.to_bytes(18,'big')
def patch_font(exe,enc):
    """rebuild code table+glyphs: keep non-kanji original codes, append hangul"""
    exe=bytearray(exe)
    n=struct.unpack_from('<H',exe,EXE_O(CNT))[0]
    codes=list(struct.unpack_from('<%dH'%n,exe,EXE_O(TAB)))
    glyphs={c:bytes(exe[EXE_O(FONT)+i*18:EXE_O(FONT)+i*18+18]) for i,c in enumerate(codes)}
    keep=[c for c in codes if c<0x889f]

    hang=sorted((code,ch) for ch,code in enc.hmap.items())
    new=keep+[c for c,_ in hang]
    assert len(new)<=NMAX,(len(keep),len(hang))
    assert new==sorted(new)
    gl=[glyphs[c] for c in keep]+[pack12(glyph12(ch)) for _,ch in hang]
    # pad remainder
    for i in range(n): 
        exe[EXE_O(FONT)+i*18:EXE_O(FONT)+i*18+18]=gl[i] if i<len(gl) else b'\0'*18
    struct.pack_into('<H',exe,EXE_O(CNT),len(new))
    for i in range(n): struct.pack_into('<H',exe,EXE_O(TAB)+i*2,new[i] if i<len(new) else 0xffff)
    return bytes(exe),len(keep),len(hang)
