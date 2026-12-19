import struct,sys
b=open(sys.argv[1],'rb').read(); o=24
ver,nt,nkv=struct.unpack('<IQQ',b[4:24]); SZ={0:1,1:1,2:2,3:2,4:4,5:4,6:4,7:1,10:8,11:8,12:8}
def rs():
    global o; n=struct.unpack('<Q',b[o:o+8])[0]; o+=8; s=b[o:o+n].decode('utf8','replace'); o+=n; return s
ks=[]
for _ in range(nkv):
    k=rs(); t=struct.unpack('<I',b[o:o+4])[0]; o+=4
    if t==8: v=rs()
    elif t==9:
        et,n=struct.unpack('<IQ',b[o:o+12]); o+=12
        if et==8: [rs() for _ in range(n)]
        else: o+=SZ[et]*n
        v='[arr]'
    else: v=b[o:o+SZ[t]]; o+=SZ[t]; v=struct.unpack({4:'<I',5:'<i',6:'<f'}.get(t,'<'+'B'*SZ[t]),v)[0] if t in (4,5,6) else v.hex()
    if not k.startswith('general.'): ks.append(f'{k}={v}')
names=[]
for _ in range(nt):
    n=rs(); nd=struct.unpack('<I',b[o:o+4])[0]; o+=4+8*nd+12; names.append(n)
print(nt,'tensors |',' '.join(ks) or '-','| last.*:',[n for n in names if n.startswith('last.')])
