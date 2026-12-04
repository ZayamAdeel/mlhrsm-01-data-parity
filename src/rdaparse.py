import bz2, gzip, struct, numpy as np
class R:
    def __init__(s,b): s.b=b; s.p=0; s.refs=[]
    def i(s):
        v=struct.unpack('>i',s.b[s.p:s.p+4])[0]; s.p+=4; return v
    def d(s,n):
        v=np.frombuffer(s.b,dtype='>f8',count=n,offset=s.p); s.p+=8*n; return v.astype(float)
    def ia(s,n):
        v=np.frombuffer(s.b,dtype='>i4',count=n,offset=s.p); s.p+=4*n; return v.astype(np.int32)
    def item(s):
        f=s.i(); t=f&255; hasattr_=bool(f&512); hastag=bool(f&1024)
        if t==254: return None
        if t==242 or t==251: return None
        if t==255:
            idx=f>>8
            if idx==0: idx=s.i()
            return s.refs[idx-1]
        if t==1:
            ch=s.item(); sym=('SYM',ch); s.refs.append(sym); return sym
        if t==9: # CHARSXP
            n=s.i()
            if n==-1: return None
            v=s.b[s.p:s.p+n].decode('utf8','replace'); s.p+=n; return v
        if t in (2,6): # LISTSXP
            attr=s.item() if hasattr_ else None
            tag=s.item() if hastag else None
            car=s.item(); cdr=s.item()
            return ('PAIR',tag,car,cdr,attr)
        if t==13: n=s.i(); v=s.ia(n); a=s.item() if hasattr_ else None; return ('INT',v,a)
        if t==10: n=s.i(); v=s.ia(n); a=s.item() if hasattr_ else None; return ('LGL',v,a)
        if t==14: n=s.i(); v=s.d(n); a=s.item() if hasattr_ else None; return ('REAL',v,a)
        if t==16:
            n=s.i(); v=[s.item() for _ in range(n)]; a=s.item() if hasattr_ else None; return ('STR',v,a)
        if t==19:
            n=s.i(); v=[s.item() for _ in range(n)]; a=s.item() if hasattr_ else None; return ('VEC',v,a)
        raise ValueError(f'type {t} at {s.p}')
def load(path):
    raw=open(path,'rb').read()
    b=bz2.decompress(raw) if raw[:3]==b'BZh' else (gzip.decompress(raw) if raw[:2]==b'\x1f\x8b' else raw)
    assert b[:5]==b'RDX2\n' or b[:5]==b'RDX3\n', b[:10]
    assert b[5:7]==b'X\n'
    r=R(b); r.p=7
    ver=r.i(); r.i(); r.i()
    if ver==3:
        n=r.i(); r.p+=n
    return r.item()

def walk(p):
    out=[]
    while p and p[0]=='PAIR':
        out.append((p[1][1] if p[1] else None,p[2])); p=p[3]
    return out
def to_df(path):
    import pandas as pd
    x=load(path); df=walk(x)[0][1]
    attrs=dict(walk(df[2]))
    names=attrs['names'][1]
    cols={}
    for nm,col in zip(names,df[1]):
        kind=col[0]
        if kind=='REAL': cols[nm]=col[1]
        elif kind=='INT':
            v=col[1].astype(float); v[col[1]==-2147483648]=np.nan
            a=dict(walk(col[2])) if col[2] else {}
            if 'levels' in a:
                lv=a['levels'][1]; cat=[lv[int(i)-1] if i!=-2147483648 else None for i in col[1]]
                cols[nm]=np.array(cat,dtype=object)
            else: cols[nm]=v
        elif kind=='STR': cols[nm]=np.array(col[1],dtype=object)
        elif kind=='LGL': cols[nm]=col[1]
        else: raise ValueError(kind)
    return pd.DataFrame(cols)
