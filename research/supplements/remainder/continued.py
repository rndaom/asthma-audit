"""Read literal BIFF8 cells where shared strings cross CONTINUE records."""
from collections import defaultdict
from struct import unpack_from
from static_cells import stream,records,rk

def unpack_strings(blocks):
    n=unpack_from('<I',blocks[0],4)[0]
    if n>50000:raise ValueError('Oversized string table')
    index=0
    pos=8
    def get(size):
        nonlocal index,pos
        data=bytearray()
        while size:
            if pos==len(blocks[index]):
                index+=1
                pos=0
            take=min(size,len(blocks[index])-pos)
            data.extend(blocks[index][pos:pos+take])
            size-=take
            pos+=take
        return bytes(data)
    for _ in range(n):
        count,opts=unpack_from('<HB',get(3))
        skip=4*int.from_bytes(get(2),'little') if opts&8 else 0
        if opts&4:skip+=int.from_bytes(get(4),'little')
        parts=[]
        while count:
            if pos==len(blocks[index]):
                opts=get(1)[0]
                if opts>1:raise ValueError('Bad continuation')
            width=1+(opts&1)
            chars=min(count,(len(blocks[index])-pos)//width)
            if not chars:raise ValueError('Truncated character')
            parts.append(get(width*chars).decode('utf-16le' if width==2 else 'latin1'))
            count-=chars
        get(skip)
        yield ''.join(parts)

def parse(blob):
    cells=defaultdict(dict)
    lines=list(records(stream(blob)))
    s=0
    active=False
    shared=[]
    for i,(kind,b) in enumerate(lines):
        if kind==0x2f:raise ValueError('Encrypted')
        if kind==0xfc:
            chunks=[b]
            while i+1<len(lines) and lines[i+1][0]==0x3c:
                chunks.append(lines[i+1][1])
                i+=1
            shared=list(unpack_strings(chunks))
        elif kind==0x809:
            active=unpack_from('<H',b,2)[0]==0x10
            s+=int(active)
        elif kind==0x0a:
            active=False
        elif active and kind in (0xfd,0xbd,0x203,0x27e):
            r,c=unpack_from('<HH',b)
            if kind==0xfd:
                values=[shared[unpack_from('<I',b,6)[0]]]
            elif kind==0xbd:
                values=[rk(unpack_from('<i',b,j)[0]) for j in range(6,len(b)-2,6)]
            elif kind==0x203:
                values=[unpack_from('<d',b,6)[0]]
            else:
                values=[rk(unpack_from('<i',b,6)[0])]
            for j,v in enumerate(values):
                cells[s][r+1,c+j+1]=v
    return cells
