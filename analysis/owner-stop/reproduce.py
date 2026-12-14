"""Recompute the data using only the three archives beside this script."""
import hashlib
import os
from pathlib import Path
import tempfile
import sys
import zipfile
import json

import measure
import audit

ROOT=Path(__file__).resolve().parent
def require(cond,msg):
    if not cond:raise RuntimeError(msg)

def run():
    require(__debug__,"reproduction needs Python assertions enabled")
    expected={}
    for line in (ROOT/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        val,name=line.split("  ",1)
        file=(ROOT/name).resolve()
        require(file.is_relative_to(ROOT) and file.is_file() and name not in expected,'unknown file')
        expected[name]=val
        require(hashlib.sha256(file.read_bytes()).hexdigest()==val,'digest mismatch '+name)
    archives=['observations.zip','supplement.zip','attempts.zip']
    tables=['summary.tsv','matched.tsv','steps.tsv','interruptions.tsv','audit.json','totals.json']
    require(all(n in expected for n in archives+['result/'+n for n in tables]),'input set differs')
    prev=Path.cwd()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            try:
                os.chdir(folder)
                for name in archives:
                    Path(name).write_bytes((ROOT/name).read_bytes())
                measure.run(archives[0],archives[1],"result",archives[2])
                audit.examine()
                with zipfile.ZipFile(ROOT/'Hunt_data.zip') as z:
                    require(z.testzip() is None,'broken ZIP member')
                    for k in tables:
                        output=(folder/'result'/k).read_bytes().replace(b'\r\n',b'\n')
                        published=(ROOT/'result'/k).read_bytes().replace(b'\r\n',b'\n')
                        require(output==published,'table changed '+k)
                        require(z.read('results/'+k).replace(b'\r\n',b'\n')==output,'embedded data changed '+k)
                    for name in archives:
                        with zipfile.ZipFile(name) as z0:
                            for leaf in z0.namelist():
                                require(z0.read(leaf)==z.read('sources/'+name[:-4]+'/'+leaf),'source mismatch')
                    require(z.read('README.txt')==(ROOT/'notes.txt').read_bytes(),'reading guide differs')
                print('Verified all source members and tables',len(expected),'files checked')
            finally:
                os.chdir(prev)
    finally:
        os.chdir(prev)
if __name__=='__main__':run()
