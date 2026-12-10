#!/usr/bin/env python3
"""Offline authoring/fixture validator. Does NOT execute the iOS installer or renderer."""
import hashlib,json,pathlib,re,stat,struct,sys,zipfile
MiB=1024*1024
SCHEMA=pathlib.Path(__file__).with_name('manifest.schema.json')
def check(value,schema,root=None):
    root=root or schema
    if '$ref' in schema:return check(value,root['$defs'][schema['$ref'].split('/')[-1]],root)
    kind=schema['type']; valid={'object':isinstance(value,dict),'array':isinstance(value,list),'string':isinstance(value,str),'number':type(value) in (int,float),'integer':type(value) is int}
    if not valid[kind]:raise ValueError('type')
    if 'enum' in schema and value not in schema['enum']:raise ValueError('enum')
    if kind=='object':
        if set(schema.get('required',[]))-set(value):raise ValueError('required')
        props=schema.get('properties',{})
        for key,v in value.items():
            sub=props.get(key,schema.get('additionalProperties',False))
            if sub is False:raise ValueError('unknown field '+key)
            check(v,sub,root)
    if kind=='array':
        if not schema.get('minItems',0)<=len(value)<=schema.get('maxItems',1000):raise ValueError('array bound')
        for v in value:check(v,schema['items'],root)
        if schema.get('uniqueItems') and len(set(value))!=len(value):raise ValueError('duplicate')
    if kind=='string':
        if not schema.get('minLength',0)<=len(value)<=schema.get('maxLength',100000):raise ValueError('string bound')
        if 'pattern' in schema and re.fullmatch(schema['pattern'],value) is None:raise ValueError('pattern')
        if any(ord(c)<32 or ord(c)==127 for c in value):raise ValueError('control character')
    if kind in ('integer','number'):
        if not schema.get('minimum',-1e100)<=value<=schema.get('maximum',1e100):raise ValueError('number bound')

def validate(path):
    if not 0<path.stat().st_size<=8*MiB:raise ValueError('archive limit')
    files={};total=0;seen=set()
    with zipfile.ZipFile(path) as z:
        # Reuse stdlib's parsed EOCD, then require the whole ordinary directory.
        # Native enforcement separately uses ZIPFoundation's parsed structures.
        end=zipfile._EndRecData(z.fp)
        z.fp.seek(0,2);length=z.fp.tell()
        if not end or end[1]!=0 or end[2]!=0 or end[3]!=end[4] or end[4]!=len(z.infolist()):raise ValueError('directory count/disks')
        if not 0<end[4]<=24 or end[6]+end[5]!=end[9] or end[9]+22+end[7]!=length or z.start_dir!=end[6]:raise ValueError('directory boundary')
        size=0
        for info in z.infolist():
            if info.extract_version>20 or info.volume!=0 or info.flag_bits & ~0x080E:raise ValueError('ordinary ZIP only')
            size+=46+len(info.orig_filename.encode('utf-8' if info.flag_bits&0x0800 else 'cp437'))+len(info.extra)+len(info.comment)
        if size!=end[5]:raise ValueError('directory size')
        for entry in z.infolist():
            name=entry.filename;mode=entry.external_attr>>16
            if entry.is_dir() or stat.S_ISLNK(mode) or stat.S_IFMT(mode) not in (0,stat.S_IFREG):raise ValueError('entry type')
            if name.lower() in seen:raise ValueError('duplicate path')
            if name!='manifest.json' and not re.fullmatch(r'assets/[a-zA-Z0-9_-]{1,64}\.(png|jpg|jpeg)',name):raise ValueError('path')
            if entry.compress_type not in (0,8) or entry.flag_bits&1:raise ValueError('compression/encryption')
            limit=64*1024 if name=='manifest.json' else 4*MiB
            total+=entry.file_size
            if entry.file_size>limit or total>16*MiB:raise ValueError('expanded limit')
            with z.open(entry) as f:data=f.read(limit+1)
            if len(data)!=entry.file_size:raise ValueError('length')
            files[name]=data;seen.add(name.lower())
    m=json.loads(files['manifest.json']);check(m,json.loads(SCHEMA.read_text()))
    if len({a['id'] for a in m['assets']})!=len(m['assets']) or len({a['path'].lower() for a in m['assets']})!=len(m['assets']):raise ValueError('asset identity/path')
    if set(files)!={'manifest.json',*(a['path'] for a in m['assets'])}:raise ValueError('unlisted or missing file')
    images={};pixels=0
    for a in m['assets']:
        d=files[a['path']]
        if hashlib.sha256(d).hexdigest()!=a['sha256']:raise ValueError('hash')
        if d.startswith(b'\x89PNG\r\n\x1a\n'):
            w,h=struct.unpack('!II',d[16:24]);depth=d[24]
            if depth>8 or b'acTL' in d:raise ValueError('depth/animation')
        else:
            # iOS ImageIO validates JPEG. Authoring helper intentionally only verifies PNG samples.
            raise ValueError('offline helper supports PNG; JPEG requires ImageIO validation')
        edge={'wallpaper':4096,'bubble':512,'background':512,'icon':128}.get(a['kind'],256)
        if min(w,h)<1 or max(w,h)>edge or w*h>2_000_000:raise ValueError('pixel bound')
        pixels+=w*h
        if pixels>4_000_000:raise ValueError('cumulative pixels')
        images[a['id']]=(a['kind'],w,h)
    def ref(v,kinds):
        if v is not None and (v not in images or images[v][0] not in kinds):raise ValueError('reference kind')
    for r in ('pax','vivian'):
        role=m.get(r,{})
        b=role.get('bubble',{})
        for key in ('firstDecoration','nextDecoration'):ref(b.get(key),['decoration'])
        a=role.get('avatar',{});ref(a.get('frame'),['frame'])
        if 'slice' in b:
            s=b['slice'];ref(s['asset'],['bubble']);_,w,h=images[s['asset']];t,l,B,r=s['caps']
            if t+B>=h or l+r>=w or t+B>24 or l+r>32:raise ValueError('caps')
    for r in ('header','composer'):
        v=m.get(r,{});ref(v.get('image'),['background']);ref(v.get('decoration'),['decoration'])
    ref(m.get('wallpaper'),['wallpaper']);ref(m.get('waitingImage'),['waiting'])
    for v in m.get('icons',{}).values():ref(v,['icon'])
    return dict(id=m['id'],files=len(files),expanded_bytes=total,pixels=pixels,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
    for arg in sys.argv[1:]:print(json.dumps(validate(pathlib.Path(arg)),ensure_ascii=False,sort_keys=True))
