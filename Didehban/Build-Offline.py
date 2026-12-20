"""Reproduce the Windows x64 release from source and pinned publisher artifacts."""
from pathlib import Path
import argparse,base64,hashlib,io,json,re,stat,tarfile,urllib.request,zipfile
ROOT=Path(__file__).resolve().parent

def sha(data):return hashlib.sha256(data).hexdigest()
def download(url,digest,cache,name,algorithm="sha256"):
    if not url.startswith("https://"):raise ValueError("HTTPS required")
    target=cache/name
    if target.is_file():data=target.read_bytes()
    else:
        with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"Didehban-Reproducible-Build"}),timeout=45)as r:
            data=r.read(30_000_001)
    if len(data)>30_000_000:raise ValueError("artifact too large")
    actual=sha(data)if algorithm=="sha256"else "sha512-"+base64.b64encode(hashlib.sha512(data).digest()).decode()
    if actual!=digest:raise ValueError("publisher digest mismatch: "+name)
    if not target.exists():
        with target.open("xb")as f:f.write(data)
    return data

def unpack(data,directory):
    with zipfile.ZipFile(io.BytesIO(data))as z:
        if len(set(z.namelist()))!=len(z.namelist())or z.testzip():raise ValueError("invalid archive")
        for m in z.infolist():
            p=(directory/m.filename).resolve()
            if not p.is_relative_to(directory.resolve()) or re.search(r"[:\\]",m.filename) or stat.S_ISLNK(m.external_attr>>16):
                raise ValueError("unsafe archive entry")
            if p.exists()and not m.is_dir():raise FileExistsError(p)
            z.extract(m,directory)

def build(cache):
    runtime=ROOT/"Runtime"
    if runtime.exists():raise FileExistsError("Runtime exists; use a clean source checkout.")
    lock=json.loads((ROOT/"Runtime-SBOM.json").read_text("utf8"))
    info=lock["python"]
    unpack(download(info["source"],info["sha256"],cache,"runtime.zip"),runtime)
    for wheel in lock["wheels"]:
        unpack(download(wheel["source"],wheel["sha256"],cache,wheel["filename"]),runtime/"Lib/site-packages")
    (runtime/"python313._pth").write_text("python313.zip\n.\nLib/site-packages\n../Desk\n..\nimport site\n",encoding="ascii")
    tools=ROOT/"Tools"
    index=json.loads((tools/"indexgap-provenance.json").read_text("utf8"))
    data=download(index["source"],index["sha256"],cache,index["wheel"])
    with (tools/index["wheel"]).open("xb")as f:f.write(data)
    axe=tools/"axe-core";a=json.loads((axe/"provenance.json").read_text("utf8"))
    data=download(a["source"],a["integrity"],cache,"axe-core-"+a["version"]+".tgz","sha512")
    with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz")as t:
        entry=t.getmember("package/axe.min.js")
        if not entry.isfile() or entry.size>5_000_000:raise ValueError("axe entry")
        script=t.extractfile(entry).read()
    if sha(script)!=a["sha256"]:raise ValueError("axe script digest")
    with (axe/"axe.min.js").open("xb")as f:f.write(script)

def verify(output=None):
    manifest=json.loads((ROOT/"Package.json").read_text("utf8"))
    files=manifest["files"]
    for name,digest in files.items():
        path=(ROOT/name).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file()or sha(path.read_bytes())!=digest:raise ValueError("manifest mismatch: "+name)
    if output:
        output=Path(output).resolve()
        if output.exists():raise FileExistsError(output)
        with zipfile.ZipFile(output,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
            for n in list(files)+["Package.json"]:z.write(ROOT/n,n)
        print("ZIP SHA256",sha(output.read_bytes()))
    print("Verified",manifest["version"],len(files),"files")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,required=True)
    p.add_argument("--output",type=Path)
    p.add_argument("--verify-only",action="store_true")
    args=p.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    if not args.verify_only:build(args.cache.resolve())
    verify(args.output)

