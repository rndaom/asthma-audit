"""Reproduce numeric outputs with just the pinned files and standalone dependencies."""
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from context import scratch
from review import cases

def test_copy():
    with TemporaryDirectory(dir=scratch) as copy:
        root=Path(copy)
        here=root/'remainder'
        cache=here/'scratch'
        cache.mkdir(parents=True)
        for name in ('content','content-next'):(root/name).mkdir()
        for name in ['content/static_cells.py','content-next/batch.csv','content-next/status.csv']:
            shutil.copyfile(Path('..')/name,root/name)
        for path in [*Path().glob('*.py'),*Path().glob('*.csv')]:
            shutil.copyfile(path,here/path.name)
        for i in cases:
            shutil.copyfile(scratch/f'{i}.bin',cache/f'{i}.bin')
        for args in [['-m','unittest','test_checks'],['validate.py']]:
            subprocess.run([sys.executable,'-B',*args],check=True,cwd=here)

if __name__=='__main__':test_copy()
