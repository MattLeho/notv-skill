from pathlib import Path
from io import BytesIO
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]

class Packaging(unittest.TestCase):
    def test_distribution_contains_installable_and_sources(self):
        with zipfile.ZipFile(ROOT / 'notv.zip') as bundle:
            self.assertEqual(bundle.read('notv.skill'), (ROOT / 'notv.skill').read_bytes())
            self.assertEqual(bundle.read('README.md'), (ROOT / 'README.md').read_bytes())
            with zipfile.ZipFile(BytesIO(bundle.read('notv.skill'))) as skill:
                for p in (ROOT / 'skills/notv').rglob('*'):
                    if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc':
                        name = p.relative_to(ROOT / 'skills/notv').as_posix()
                        self.assertEqual(p.read_bytes(), bundle.read('skills/notv/' + name))
                        self.assertEqual(p.read_bytes(), skill.read('notv/' + name))
                self.assertTrue(all(n.startswith('notv/') and '..' not in n.split('/') for n in skill.namelist()))
    def test_upload_zip_is_same_installable(self):
        self.assertEqual((ROOT / 'notv-upload.zip').read_bytes(), (ROOT / 'notv.skill').read_bytes())

if __name__ == '__main__': unittest.main()
