"""Fetch 8 entire recordings directly from the cited record. No raw files in Git."""
import hashlib,json,urllib.request as net
from pathlib import Path
from time import sleep
root=Path("build/six")
root.mkdir(parents=True,exist_ok=True)
src="https://zenodo.org/api/records/17035193"
meta=json.load(net.urlopen(src,timeout=30))
assert meta["metadata"]["license"]["id"]=="cc-by-4.0"
files={e["key"]:e for e in meta["files"]}
manifest=[]
for pose in ["15_t70","60_t70","15_t140","60_t140"]:
    for shape in ["circle","squared"]:
        name=f"left_{shape}_p{pose}.csv"
        dest=root/name
        item=files[name]
        assert 0<item["size"]<4000000
        if not dest.exists():
            for attempt in range(3):
                try:
                    url=f"https://zenodo.org/records/17035193/files/{name}?download=1"
                    with net.urlopen(url,timeout=45) as stream:
                        b=stream.read(item["size"]+1)
                    assert len(b)==item["size"] and "md5:"+hashlib.md5(b).hexdigest()==item["checksum"]
                    dest.write_bytes(b)
                    break
                except Exception:
                    if attempt==2:raise
                    sleep(3)
        b=dest.read_bytes()
        assert "md5:"+hashlib.md5(b).hexdigest()==item["checksum"]
        print(name,len(b),flush=True)
        manifest.append(dict(file=name,split="test" if pose=="60_t140" else "train",
                             md5=item["checksum"][4:],sha256=hashlib.sha256(b).hexdigest(),size=len(b)))
assert len(set(e["sha256"] for e in manifest))==8
p=Path("six/manifest.json")
if p.exists():
    assert json.loads(p.read_text())==manifest
else:
    p.write_text(json.dumps(manifest,indent=2)+"\n")
