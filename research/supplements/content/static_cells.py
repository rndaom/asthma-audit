"""Read only literal constants in the small, reviewed public files. No evaluation."""
from collections import defaultdict
from io import BytesIO
from struct import unpack_from as read, pack
from zipfile import ZipFile
import re
from xml.etree import ElementTree as ET


def stream(blob):
    if blob[:8] != bytes.fromhex("d0cf11e0a1b11ae1") or read("<H", blob, 30)[0] != 9:
        raise ValueError("Need small CFB with 512-byte sectors")
    def sector(k):
        if k>=len(blob)//512-1:
            raise ValueError("Sector out of range")
        return blob[(k+1)*512:(k+2)*512]
    nfat, first = read("<II",blob,44)
    if not 1<=nfat<=109:
        raise ValueError("Unsupported allocation")
    fat = []
    for n in read(f"<{nfat}I",blob,76):
        fat.extend(read("<128I",sector(n)))
    def chain(k):
        blocks = {}
        while k!=0xfffffffe:
            if k in blocks or k>=len(fat):
                raise ValueError("Bad sector chain")
            blocks[k]=sector(k)
            k=fat[k]
        return b"".join(blocks.values())
    directory=chain(first)
    for i in range(0,len(directory),128):
        if directory[i:i+18]==("Workbook"+chr(0)).encode("utf-16le"):
            start,size=read("<IQ",directory,i+116)
            if size<4096 or size>len(blob):
                raise ValueError("Unsupported workbook size")
            return chain(start)[:size]
    raise ValueError("No workbook stream")


def records(data):
    i=0
    while i+4<=len(data):
        kind,size=read("<HH",data,i)
        if i+4+size>len(data):
            raise ValueError("Invalid record length")
        yield kind,data[i+4:i+4+size]
        i+=4+size


def strings(b):
    count=read("<I",b,4)[0]
    pos=8
    for _ in range(count):
        n,flags=read("<HB",b,pos)
        pos+=3
        extras=0
        if flags&8:
            extras+=4*read("<H",b,pos)[0]
            pos+=2
        if flags&4:
            extras+=read("<I",b,pos)[0]
            pos+=4
        end=pos+n*(1+(flags&1))
        if end+extras>len(b):
            raise ValueError("Unsupported continued strings")
        yield b[pos:end].decode("utf-16le" if flags&1 else "latin1")
        pos=end+extras


def rk(value):
    n=value>>2 if value&2 else read("<d",pack("<ii",0,value&~3))[0]
    return n/100 if value&1 else n


def legacy(blob):
    tables=defaultdict(dict)
    shared=[]
    sheet=0
    active=False
    for kind,b in records(stream(blob)):
        if kind==0x2f:
            raise ValueError("Encrypted")
        if kind==0xfc:
            shared=list(strings(b))
        if kind==0x809:
            active=read("<H",b,2)[0]==0x10
            if active:sheet+=1
        if active and kind in (0xfd,0x203,0x27e,0xbd):
            r,c=read("<HH",b)
            if kind==0xbd:
                values=[rk(read("<i",b,j)[0]) for j in range(6,len(b)-2,6)]
            elif kind==0xfd:
                values=[shared[read("<I",b,6)[0]]]
            elif kind==0x203:
                values=[read("<d",b,6)[0]]
            else:
                values=[rk(read("<i",b,6)[0])]
            for j,v in enumerate(values):
                tables[sheet][r+1,c+j+1]=v
    return tables


def modern(blob):
    tables=defaultdict(dict)
    with ZipFile(BytesIO(blob)) as z:
        if len(z.infolist())>200 or sum(x.file_size for x in z.infolist())>5000000:
            raise ValueError("Oversized spreadsheet")
        def root(name):
            block=z.read(name)
            if b'<!' in block or b'\x00' in block:
                raise ValueError("Unexpected XML")
            return ET.fromstring(block)
        s=[''.join(a.itertext()) for a in root('xl/sharedStrings.xml')] if 'xl/sharedStrings.xml' in z.namelist() else []
        for name in z.namelist():
            m=re.fullmatch(r'xl/worksheets/sheet(\d+)\.xml',name)
            if not m:continue
            sheet=int(m[1])
            for c in root(name).iterfind('.//{*}c'):
                if c.find('{*}f') is not None:continue
                col,row=re.fullmatch(r'([A-Z]+)(\d+)',c.get('r')).groups()
                k=0
                for char in col:k=k*26+ord(char)-64
                t=c.get('t','n')
                v=c.findtext('{*}v')
                if v and t in ('s','n'):
                    tables[sheet][int(row),k]=s[int(v)] if t=='s' else float(v)
                elif t=='inlineStr':
                    tables[sheet][int(row),k]=''.join(c.itertext())
    return tables
