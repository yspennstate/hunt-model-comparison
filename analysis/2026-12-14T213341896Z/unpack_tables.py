"""Check all archived member hashes before writing any local data."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parent
NAMES = {"trials_at_stop.tsv", "decisions.tsv", "exposures.tsv", "role_census.tsv", "summary.json"}
def check(ok):
    if not ok:
        raise ValueError("archive, file or checksum mismatch")
m=json.loads((ROOT/"checksums.json").read_bytes())
path=ROOT/"tables.zip"
check(sha256(path.read_bytes()).hexdigest()==m["tables.zip"])
with ZipFile(path) as z:
    check(len(z.namelist())==5 and set(z.namelist())==NAMES==set(m["members"]))
    check(all(r.file_size<350000 for r in z.infolist()))
    bs={f:z.read(f)for f in NAMES}
new=[]
for f,b in bs.items():
    check(sha256(b).hexdigest()==m["members"][f])
    p=ROOT/f
    check(not p.is_symlink())
    if p.exists():
        check(p.read_bytes().replace(b"\r\n", b"\n")==b)
    else:
        new.append((p,b))
for p,b in new:
    with p.open("xb")as h:
        h.write(b)
print("Verified five tables")
