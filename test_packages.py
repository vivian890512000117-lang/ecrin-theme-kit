"""Runs on Linux, temp synthetic ZIPs only. These are authoring checks, not XCTest."""
import copy,json,pathlib,tempfile,unittest,zipfile,stat,hashlib,subprocess,sys,struct
from validate_package import validate
from pack_theme import pack
ROOT=pathlib.Path(__file__).resolve().parent
class PackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        with zipfile.ZipFile(ROOT/'samples/Sample-A.ecrin') as z:self.files={n:z.read(n) for n in z.namelist()}
    def packed(self,files=None,extra=(),attrs=None):
        path=pathlib.Path(self.tmp.name)/'test.ecrin'
        with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
            for name,data in (files or self.files).items():z.writestr(name,data)
            for name,data in extra:
                entry=zipfile.ZipInfo(name);entry.external_attr=(attrs or 0o100644)<<16;entry.compress_type=8;z.writestr(entry,data)
        return path
    def changed(self,edit):
        files=self.files.copy();m=json.loads(files['manifest.json']);edit(m);files['manifest.json']=json.dumps(m).encode();return self.packed(files)
    def test_samples_and_reproducible_packages(self):
        before=[p.read_bytes() for p in sorted((ROOT/'samples').glob('*.ecrin'))]
        subprocess.run([sys.executable,str(ROOT/'build_samples.py')],check=True,capture_output=True)
        after=[p.read_bytes() for p in sorted((ROOT/'samples').glob('*.ecrin'))];self.assertEqual(before,after)
        for p in sorted((ROOT/'samples').glob('*.ecrin')):
            result=validate(p);self.assertLessEqual(result['pixels'],4_000_000)
            rebuilt=pathlib.Path(self.tmp.name)/p.name;pack(p.with_suffix(''),rebuilt);self.assertEqual(p.read_bytes(),rebuilt.read_bytes())
    def test_path_escape_remote_and_executable(self):
        for name in ['../x','/tmp/x','assets/../x.png','assets/script.js','https://remote.invalid/x.png']:
            with self.subTest(name=name),self.assertRaises(ValueError):validate(self.packed(extra=[(name,b'x')]))
    def test_symlink_duplicate_and_case_collision(self):
        with self.assertRaises(ValueError):validate(self.packed(extra=[('assets/link.png',b'../../elsewhere')],attrs=stat.S_IFLNK|0o777))
        with self.assertRaises(ValueError):validate(self.packed(extra=[('assets/bubble.png',b'x')]))
        with self.assertRaises(ValueError):validate(self.packed(extra=[('assets/BUBBLE.png',b'x')]))
        # Every required Sample A file is intact; only the appended final entry
        # or the EOCD declaration is mutated. No missing-material fallback.
        path=self.packed(extra=[('assets/tail.png',self.files['assets/bubble.png'])]);raw=path.read_bytes()
        end=len(raw)-22;cursor=struct.unpack_from('<I',raw,end+16)[0];records=[]
        for _ in range(struct.unpack_from('<H',raw,end+10)[0]):
            records.append(cursor);a,b,c=struct.unpack_from('<3H',raw,cursor+28);cursor+=46+a+b+c
        last=records[-1];local=struct.unpack_from('<I',raw,last+42)[0]
        def patch(offset,value,width=4):
            result=bytearray(raw);result[offset:offset+width]=value.to_bytes(width,'little');return bytes(result)
        variants={'central tail':patch(last,0),'local tail':patch(local,0),'encrypted tail':patch(last+8,1,2)}
        for name,delta in [('over count',1),('under count',-1)]:
            result=bytearray(raw);count=len(records)+delta
            struct.pack_into('<HH',result,end+8,count,count);variants[name]=bytes(result)
        for name,bad in variants.items():
            with self.subTest(structure=name):
                self.assertEqual(bad[:local],raw[:local]) # Complete legal local-record prefix unchanged.
                path.write_bytes(bad)
                with self.assertRaises((ValueError,zipfile.BadZipFile,RuntimeError)):validate(path)

    def test_expansion_file_count_and_individual_limit(self):
        with self.assertRaises(ValueError):validate(self.packed(extra=[('assets/large.png',bytes(4*1024*1024+1))]))
        with self.assertRaises(ValueError):validate(self.packed(extra=[(f'assets/x{i}.png',b'x') for i in range(25)]))
        from _test_fixtures import build,resources,zipped
        FIXTURES=pathlib.Path(self.tmp.name)/'fixtures'
        build(FIXTURES)
        control=FIXTURES/'Review-Resource-Control.ecrin'
        self.assertEqual(validate(control)['files'],10)
        self.assertEqual(validate(FIXTURES/'Review-Descriptor-Control.ecrin')['files'],3)
        with self.assertRaisesRegex(ValueError,'ordinary ZIP only'):validate(FIXTURES/'Review-ZIP64.ecrin')
        # Same fully valid resources, only ZIP compression changes to Stored.
        path=pathlib.Path(self.tmp.name)/'stored.ecrin';path.write_bytes(zipped(resources(),compression=zipfile.ZIP_STORED))
        self.assertGreater(path.stat().st_size,8*1024*1024)
        with self.assertRaisesRegex(ValueError,'archive limit'):validate(path)
        with self.assertRaisesRegex(ValueError,'expanded limit'):validate(FIXTURES/'Review-Asset-Oversize.ecrin')
        # Confirm the PNGs themselves are ordinary complete RGBA streams and
        # manifest hashes match; a resource failure cannot be missing/bad art.
        for files in [resources(),resources(over_asset=True)]:
            manifest=json.loads(files['manifest.json'])
            for asset in manifest['assets']:
                data=files[asset['path']];self.assertEqual(hashlib.sha256(data).hexdigest(),asset['sha256'])
                offset=8;idat=bytearray();width,height=struct.unpack_from("!II",data,16)
                while offset<len(data):
                    length=struct.unpack_from('!I',data,offset)[0];kind=data[offset+4:offset+8];payload=data[offset+8:offset+8+length]
                    import zlib
                    self.assertEqual(zlib.crc32(kind+payload)&0xffffffff,struct.unpack_from('!I',data,offset+8+length)[0])
                    if kind==b'IDAT':idat.extend(payload)
                    offset+=12+length
                self.assertEqual(offset,len(data));self.assertEqual(data[-8:-4],b'IEND')
                rgba=zlib.decompress(idat);self.assertEqual(len(rgba),(width*4+1)*height)
                self.assertTrue(all(rgba[y*(width*4+1)]==0 for y in range(height)))

    def test_schema_code_fonts_identity_text_and_ranges(self):
        edits=[lambda m:m.update(schema=2),lambda m:m.update(font='x'),lambda m:m.update(identity={'name':'x'}),lambda m:m.update(capabilities=['script']),lambda m:m.update(copy={'thinkingTitle':'x'*25}),lambda m:m['pax']['bubble'].update(horizontalPadding=21),lambda m:m['pax']['bubble'].update(fill={'colors':['#fff']}),lambda m:m.update(icons={'arbitrary':'bubble'})]
        for edit in edits:
            with self.assertRaises(ValueError):validate(self.changed(edit))
    def test_hash_missing_resource_and_slice_bounds(self):
        with self.assertRaises(ValueError):validate(self.changed(lambda m:m['assets'][0].update(sha256='0'*64)))
        files=self.files.copy();files.pop('assets/bubble.png')
        with self.assertRaises(ValueError):validate(self.packed(files))
        with self.assertRaises(ValueError):validate(self.changed(lambda m:m['vivian']['bubble']['slice'].update(caps=[20,20,20,20])))
    def test_pixel_and_cumulative_bounds_before_decode(self):
        # Header-only intentionally: reject dimensions before any image decode in the helper.
        def make(w,h):return b'\x89PNG\r\n\x1a\n'+bytes(8)+w.to_bytes(4,'big')+h.to_bytes(4,'big')+bytes([8,6])+bytes(10)
        for dims,count in [((513,8),1),((1000,1500),3)]:
            d=make(*dims);kind='bubble' if count==1 else 'wallpaper';files={};m=dict(schema=1,id='test.pixels',name='T',capabilities=[],assets=[])
            for i in range(count):
                path=f'assets/a{i}.png';files[path]=d;m['assets'].append(dict(id=f'a{i}',path=path,kind=kind,sha256=hashlib.sha256(d).hexdigest()))
            files['manifest.json']=json.dumps(m).encode()
            with self.assertRaises(ValueError):validate(self.packed(files))
    def test_independent_resource_kind_validation(self):
        with self.assertRaises(ValueError):validate(self.changed(lambda m:m.update(wallpaper='bubble')))
        with self.assertRaises(ValueError):validate(self.changed(lambda m:m.update(waitingImage='missing')))
if __name__=='__main__':unittest.main(verbosity=2)
