import hashlib, json, tempfile, unittest
from pathlib import Path
from PIL import Image
from prepare_author_photo import prepare

class PortraitPreparationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.source=self.root/'fixture.jpg'
        # Synthetic geometric test fixture, not an author portrait.
        im=Image.new('RGB',(1000,1250),'#b6c7a4')
        exif=im.getexif(); exif[274]=6; exif[315]='Synthetic private fixture'
        im.save(self.source,exif=exif)
        self.approval=self.root/'approval.json'; self.out=self.root/'out'
        self.record={'approved':True,'source_sha256':hashlib.sha256(self.source.read_bytes()).hexdigest(),'use':'nolankido.com author portrait','slug':'author-portrait'}
        self.write()
    def write(self): self.approval.write_text(json.dumps(self.record))
    def test_metadata_orientation_and_hash(self):
        original=self.source.read_bytes(); r=prepare(self.source,self.approval,self.out)
        self.assertEqual((r['source_oriented_width'],r['source_oriented_height']),(1250,1000))
        self.assertEqual(len(r['files']),6)
        for f in r['files']:
            data=(self.out/f['file']).read_bytes(); self.assertLessEqual(len(data),250000)
            self.assertEqual(hashlib.sha256(data).hexdigest(),f['sha256'])
            with Image.open(self.out/f['file']) as im:
                self.assertEqual(im.size,(f['width'],f['height'])); self.assertFalse(im.getexif()); self.assertNotIn('xmp',im.info)
        self.assertEqual(self.source.read_bytes(),original)
    def test_missing_approval(self):
        self.record['approved']=False; self.write()
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)
        self.assertFalse(self.out.exists())
    def test_wrong_hash(self):
        self.record['source_sha256']='0'*64; self.write()
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)
        self.assertFalse(self.out.exists())
    def test_wrong_context(self):
        self.record['use']='thumbnail only'; self.write()
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)
    def test_bad_slug(self):
        self.record['slug']='../private'; self.write()
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)
    def test_no_overwrite(self):
        self.out.mkdir(); (self.out/'keep.txt').write_text('preserve')
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)
        self.assertEqual((self.out/'keep.txt').read_text(),'preserve')
    def test_no_upscaling(self):
        Image.new('RGB',(420,500)).save(self.source); self.record['source_sha256']=hashlib.sha256(self.source.read_bytes()).hexdigest(); self.write()
        r=prepare(self.source,self.approval,self.out)
        self.assertEqual({f['width'] for f in r['files']},{320,420})
        self.assertTrue(all(f['height']<=500 for f in r['files']))
    def test_transparent_source_rejected(self):
        self.source=self.root/'transparent.png'; Image.new('RGBA',(400,400)).save(self.source); self.record['source_sha256']=hashlib.sha256(self.source.read_bytes()).hexdigest(); self.write()
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)
        self.assertFalse(self.out.exists())
    def test_small_source_rejected(self):
        Image.new('RGB',(250,300)).save(self.source); self.record['source_sha256']=hashlib.sha256(self.source.read_bytes()).hexdigest(); self.write()
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)
    def test_bad_approval_record(self):
        self.approval.write_text('[]')
        with self.assertRaises(ValueError): prepare(self.source,self.approval,self.out)

if __name__=='__main__': unittest.main()
