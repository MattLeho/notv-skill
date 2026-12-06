#!/usr/bin/env python3
"""Build the installable skill and original-style distribution bundle."""
from io import BytesIO
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def archive(entries):
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    return buffer.getvalue()


def build(root=ROOT):
    skill = root / 'skills' / 'notv'
    files = {p.relative_to(skill).as_posix(): p.read_bytes()
             for p in skill.rglob('*') if p.is_file()
             and '__pycache__' not in p.parts and p.suffix != '.pyc'}
    if 'SKILL.md' not in files:
        raise ValueError('Missing SKILL.md')
    installable = archive({'notv/' + name: data for name, data in files.items()})
    (root / 'notv.skill').write_bytes(installable)
    # Same installable content for clients whose picker requires a .zip extension.
    (root / 'notv-upload.zip').write_bytes(installable)
    bundle = {'skills/notv/' + name: data for name, data in files.items()}
    bundle['notv.skill'] = installable
    bundle['README.md'] = (root / 'README.md').read_bytes()
    (root / 'notv.zip').write_bytes(archive(bundle))
    return len(files)


if __name__ == '__main__':
    print(f'Packaged {build()} skill files into notv.skill, notv-upload.zip and notv.zip.')
