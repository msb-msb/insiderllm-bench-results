import struct,sys,json
b=open(sys.argv[1],'rb').read(); o=24
ver,nt,nkv=struct.unpack('<IQQ',b[4:24])
SZ={0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}
FMT={0:'<B',1:'<b',2:'<H',3:'<h',4:'<I',5:'<i',6:'<f',7:'<?',10:'<Q',11:'<q',12:'<d'}
def rs():
    global o; n=struct.unpack('<Q',b[o:o+8])[0]; o+=8; s=b[o:o+n].decode('utf8','replace'); o+=n; return s
def rv(t):
    global o
    if t==8: return rs()
    if t==9:
        et,n=struct.unpack('<IQ',b[o:o+12]); o+=12
        if et==8: return [rs() for _ in range(n)][:5]
        v=[struct.unpack(FMT[et],b[o+i*SZ[et]:o+(i+1)*SZ[et]])[0] for i in range(min(n,5))]; o+=SZ[et]*n; return f'array<{et}>[{n}] {v}'
    v=struct.unpack(FMT[t],b[o:o+SZ[t]])[0]; o+=SZ[t]; return v
kv={}
for _ in range(nkv):
    k=rs(); t=struct.unpack('<I',b[o:o+4])[0]; o+=4; kv[k]=(t,rv(t))
T=[]
GT={0:'F32',1:'F16',2:'Q4_0',3:'Q4_1',6:'Q5_0',7:'Q5_1',8:'Q8_0',10:'Q2_K',11:'Q3_K',12:'Q4_K',13:'Q5_K',14:'Q6_K',30:'BF16'}
for _ in range(nt):
    n=rs(); nd=struct.unpack('<I',b[o:o+4])[0]; o+=4
    dims=list(struct.unpack('<'+'Q'*nd,b[o:o+8*nd])); o+=8*nd
    ty,off=struct.unpack('<IQ',b[o:o+12]); o+=12
    T.append(dict(name=n,dims=dims,type=GT.get(ty,ty),offset=off))
align=kv.get('general.alignment',(4,32))[1]
data_start=(o+align-1)//align*align
json.dump(dict(version=ver,kv={k:[t,str(v)] for k,(t,v) in kv.items()},tensors=T,header_end=o,data_start=data_start),open(sys.argv[2],'w'),indent=1)
print('header bytes',o,'data_start',data_start,'tensors',nt,'kv',nkv)
