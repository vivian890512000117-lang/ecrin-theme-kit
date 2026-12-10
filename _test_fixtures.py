#!/usr/bin/env python3
"""Small deterministic review fixtures derived from complete Sample A.
Ordinary RGBA PNGs use level-0 IDAT streams: valid pixels, no padding/private
chunks. Changing only outer ZIP compression isolates the archive byte cap.
"""
import hashlib,io,json,pathlib,struct,zipfile,zlib
ROOT=pathlib.Path(__file__).resolve().parent

def rgba_png(w,h):
    raw=(b'\0'+bytes([128,128,128,255])*w)*h
    def chunk(kind,data):return struct.pack('!I',len(data))+kind+data+struct.pack('!I',zlib.crc32(kind+data)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,level=0))+chunk(b'IEND',b'')

class Stream(io.BytesIO):
    def seek(self,*args):raise io.UnsupportedOperation('nonseekable fixture')

def zipped(files,streaming=False,compression=zipfile.ZIP_DEFLATED,zip64=False):
    stream=Stream() if streaming else io.BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for name,data in sorted(files.items()):
            entry=zipfile.ZipInfo(name,date_time=(2026,12,10,0,0,0));entry.compress_type=compression;entry.external_attr=0o100644<<16
            if zip64:
                with z.open(entry,"w",force_zip64=True) as f:f.write(data)
            else:z.writestr(entry,data)
    return stream.getvalue()

def base_files():
    with zipfile.ZipFile(ROOT/'samples/Sample-A.ecrin') as z:return {name:z.read(name) for name in z.namelist()}

def resources(over_asset=False):
    files=base_files();manifest=json.loads(files['manifest.json'])
    if over_asset:
        files['assets/wallpaper.png']=rgba_png(1024,1024) # >4MiB, but <=2MP and every other cap.
    else:
        files['assets/wallpaper.png']=rgba_png(400,700)
        for i in range(7):
            path=f'assets/budget{i}.png';files[path]=files['assets/wallpaper.png']
            manifest['assets'].append(dict(id=f'budget{i}',path=path,kind='wallpaper'))
    for asset in manifest['assets']:asset['sha256']=hashlib.sha256(files[asset['path']]).hexdigest()
    files['manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
    return files

def build(fixtures):
    fixtures.mkdir(parents=True,exist_ok=True)
    variants={'Review-Descriptor-Control':zipped(base_files(),streaming=True),
              'Review-ZIP64':zipped(base_files(),zip64=True),
              'Review-Resource-Control':zipped(resources()),
              'Review-Asset-Oversize':zipped(resources(over_asset=True))}
    for name,data in variants.items():
        path=fixtures/(name+'.ecrin');path.write_bytes(data)
        print(name,len(data),hashlib.sha256(data).hexdigest())
