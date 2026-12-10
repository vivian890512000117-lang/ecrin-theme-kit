#!/usr/bin/env python3
"""Original neutral engineering art. Python stdlib only; no remote resources.
Editable scene JSON is the artwork source. Rasterizer, PNG and ZIP are deterministic.
"""
import argparse, hashlib, json, math, pathlib, struct, zlib, zipfile
ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'samples'

def png(scene):
    w,h = scene['size']; raw = bytearray()
    def rgba(s): return tuple(bytes.fromhex(s.lstrip('#')))
    bg = rgba(scene['background'])
    for y in range(h):
        raw.append(0)
        for x in range(w):
            c=bg
            for s in scene['shapes']:
                hit=False; a=s['args']; X=x+.5;Y=y+.5
                if s['type']=='rect':
                    l,t,r,b=a;hit=l<=X<r and t<=Y<b
                elif s['type']=='ring':
                    cx,cy,r,t=a;d=math.hypot(X-cx,Y-cy);hit=r-t<=d<=r
                elif s['type']=='line':
                    x1,y1,x2,y2,t=a;vx=x2-x1;vy=y2-y1;f=max(0,min(1,((X-x1)*vx+(Y-y1)*vy)/max(1,vx*vx+vy*vy)));hit=math.hypot(X-x1-f*vx,Y-y1-f*vy)<=t/2
                if hit:c=rgba(s['color'])
            raw.extend(c)
    def chunk(t,d):return struct.pack('!I',len(d))+t+d+struct.pack('!I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')

def scene(size,bg,shapes):return dict(size=size,background=bg,shapes=[dict(type=t,args=a,color=c) for t,a,c in shapes])
def seed():
    a=OUT/'Sample-A';b=OUT/'Sample-B'
    for p in [a,b]: (p/'sources').mkdir(parents=True,exist_ok=True)
    def art(p,name,value): (p/'sources'/f'{name}.json').write_text(json.dumps(value,indent=2)+'\n')
    art(a,'bubble',scene([64,64],'#F0F0EDFF',[('rect',[0,0,64,2],'#B7B7B3FF'),('rect',[0,62,64,64],'#B7B7B3FF'),('rect',[0,0,2,64],'#B7B7B3FF'),('rect',[62,0,64,64],'#B7B7B3FF'),('rect',[5,5,59,6],'#FFFFFFFF')]))
    art(a,'wallpaper',scene([400,700],'#F8F8F6FF',[('line',[0,y,400,y,1],'#EDEDEAFF') for y in range(0,700,40)]))
    art(b,'frame',scene([64,64],'#00000000',[('ring',[32,32,31,2],'#B8B8B8FF'),('ring',[32,32,27,1],'#737373FF')]))
    art(b,'ribbon',scene([64,32],'#00000000',[('rect',[2,12,62,20],'#8D8D8DFF'),('ring',[32,16,9,2],'#D3D3D3FF')]))
    art(b,'ribbon-next',scene([64,32],'#00000000',[('rect',[12,14,52,18],'#959595FF')]))
    art(b,'background',scene([256,128],'#202124FF',[('line',[0,y,256,y,1],'#292A2DFF') for y in range(16,128,16)]))
    art(b,'wait',scene([64,64],'#00000000',[('ring',[32,32,18,2],'#AFAFAFFF'),('line',[20,32,44,32,2],'#AFAFAFFF')]))
    icons={
      'copy':[('rect',[14,14,38,40],'#B8B8B8FF'),('rect',[18,18,34,36],'#27282BFF'),('line',[24,46,45,46,3],'#B8B8B8FF'),('line',[45,25,45,46,3],'#B8B8B8FF')],
      'share':[('line',[32,10,32,40,3],'#B8B8B8FF'),('line',[22,20,32,10,3],'#B8B8B8FF'),('line',[32,10,42,20,3],'#B8B8B8FF'),('line',[15,31,15,49,3],'#B8B8B8FF'),('line',[15,49,49,49,3],'#B8B8B8FF'),('line',[49,31,49,49,3],'#B8B8B8FF')],
      'send':[('line',[32,13,32,50,3],'#B8B8B8FF'),('line',[17,28,32,13,3],'#B8B8B8FF'),('line',[32,13,47,28,3],'#B8B8B8FF')],
      'more':[('ring',[x,32,3,3],'#B8B8B8FF') for x in [16,32,48]],
    }
    for k,v in icons.items():art(b,k,scene([64,64],'#00000000',v))
    manifests=[(a,dict(schema=1,id='engineering.sample-a.v1',name='Sample A',capabilities=['bubble','typography','wallpaper'],
        pax=dict(bubble=dict(text='#30302F',fill=dict(colors=['#F4F4F1','#E4E4E0'],direction='vertical',opacity=1),corners=[12,12,12,4],stroke='#C0C0BB',strokeWidth=1,shadow=dict(color='#808080',radius=2,x=0,y=1),highlight='#FFFFFF',tail='current',kerning=.2,lineSpacing=3,horizontalPadding=14,verticalPadding=8)),
        vivian=dict(bubble=dict(text='#30302F',fill=dict(colors=['#F0F0ED'],opacity=1),slice=dict(asset='bubble',caps=[10,10,10,10]),corners=[4,4,4,4],tail='none',kerning=0,lineSpacing=2,horizontalPadding=14,verticalPadding=8)),
        bubbleSpacing=5,turnSpacing=16,wallpaper='wallpaper')),
      (b,dict(schema=1,id='engineering.sample-b.v1',name='Sample B',capabilities=['bubble','typography','avatar','header','composer','icons','copy','waiting'],
        pax=dict(bubble=dict(text='#EEEEEE',fill=dict(colors=['#333438'],opacity=.95),corners=[8,8,8,8],tail='none',firstDecoration='ribbon',nextDecoration='ribbon-next'),avatar=dict(shape='circle',frame='frame')),
        vivian=dict(bubble=dict(text='#EEEEEE',fill=dict(colors=['#45464B','#37383C','#45464B'],direction='diagonal'),corners=[10,10,3,10],tail='triangle',firstDecoration='ribbon',nextDecoration='ribbon-next'),avatar=dict(shape='roundedSquare',frame='frame')),
        header=dict(fill=dict(colors=['#25262A']),image='background',decoration='ribbon'),
        composer=dict(fill=dict(colors=['#25262A'],opacity=.95),decoration='ribbon-next'),input=dict(fill=dict(colors=['#333438']),text='#EEEEEE',corner=16,stroke='#62636A',strokeWidth=1),
        palette=dict(thought='#95969D',usage='#95969D',quote='#ACADB3',timestamp='#95969D',waiting='#B8B8BE',icons='#B8B8BE'),
        copy=dict(thinkingTitle='片刻思索',composerPlaceholder='写下此刻',waitingText='稍候'),waitingImage='wait',icons={x:x for x in icons},bubbleSpacing=6,turnSpacing=18))]
    for p,m in manifests:
        kinds={'bubble':'bubble','wallpaper':'wallpaper','frame':'frame','background':'background','wait':'waiting'}
        m['assets']=[dict(id=f.stem,path=f'assets/{f.stem}.png',kind=kinds.get(f.stem,'icon' if f.stem in icons else 'decoration')) for f in sorted((p/'sources').glob('*.json'))]
        (p/'manifest.source.json').write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')

def build():
    for folder in sorted(p for p in OUT.glob('Sample-*') if p.is_dir()):
        manifest=json.loads((folder/'manifest.source.json').read_text());files={}
        for asset in manifest['assets']:
            value=json.loads((folder/'sources'/f"{asset['id']}.json").read_text());data=png(value)
            asset['sha256']=hashlib.sha256(data).hexdigest();files[asset['path']]=data
            target=folder/asset['path'];target.parent.mkdir(exist_ok=True);target.write_bytes(data)
        data=(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode();files['manifest.json']=data;(folder/'manifest.json').write_bytes(data)
        path=OUT/(folder.name+'.ecrin')
        with zipfile.ZipFile(path,'w') as z:
            for name,data in sorted(files.items()):
                entry=zipfile.ZipInfo(name,date_time=(2026,12,10,0,0,0));entry.compress_type=zipfile.ZIP_DEFLATED;entry.external_attr=0o100644<<16;z.writestr(entry,data)
        print(path.relative_to(ROOT),path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--seed',action='store_true');args=parser.parse_args()
    if args.seed:seed()
    build()
