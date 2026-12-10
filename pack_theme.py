#!/usr/bin/env python3
"""Pack an author's manifest.json + PNG assets; stdlib only. Does not edit originals."""
import hashlib,json,pathlib,re,sys,tempfile,zipfile
from validate_package import validate

def pack(source,out):
    source=source.resolve();raw=source/'manifest.json'
    if raw.is_symlink() or raw.stat().st_size>64*1024:raise ValueError('manifest')
    manifest=json.loads(raw.read_bytes());files={}
    for asset in manifest['assets']:
        name=asset['path']
        if not re.fullmatch(r'assets/[a-zA-Z0-9_-]{1,64}\.png',name):raise ValueError('author tool accepts PNG assets only')
        path=source/name
        if path.is_symlink() or path.parent.is_symlink() or path.stat().st_size>4*1024*1024:raise ValueError('asset')
        data=path.read_bytes();asset['sha256']=hashlib.sha256(data).hexdigest();files[name]=data
    files['manifest.json']=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode()
    if len(files)>24 or sum(map(len,files.values()))>16*1024*1024:raise ValueError('expanded bounds')
    out=out.resolve();out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        path=pathlib.Path(tmp)/'package.ecrin'
        with zipfile.ZipFile(path,'w') as z:
            for name,data in sorted(files.items()):
                entry=zipfile.ZipInfo(name,date_time=(2026,12,10,0,0,0));entry.compress_type=8;entry.external_attr=0o100644<<16;z.writestr(entry,data)
        result=validate(path)
        if out.exists():raise FileExistsError('choose a new output filename')
        path.replace(out);return result
if __name__=='__main__':
    if len(sys.argv)!=3:raise SystemExit('usage: pack_theme.py source-directory new-file.ecrin')
    print(json.dumps(pack(pathlib.Path(sys.argv[1]),pathlib.Path(sys.argv[2])),sort_keys=True))
