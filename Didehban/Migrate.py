"""Import verified private local data into a fresh, verified installation.
Only recognized SQLite snapshots are copied. Publication credentials and active leases stay disabled."""
from pathlib import Path
import argparse,hashlib,json,os,sqlite3,tempfile,zipfile
from contextlib import closing

ALLOWED={
    "Desk/Data/daily.sqlite3",
    "Desk/Data/local.sqlite3",
    "Desk/Data/Execution/queue.sqlite3",
    "Desk/Data/Growth30/ledger.sqlite3",
}
LIMIT=128_000_000

def validate(path,name):
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise ValueError("integrity")
        tables={x[0]for x in db.execute("select name from sqlite_master where type='table'")}
        if name.endswith("/daily.sqlite3"):
            if not {"projects","kv"}<=tables:raise ValueError("daily schema")
            if db.execute("select count(*) from projects where active<>0 or lease<>0").fetchone()[0]:raise ValueError("active source")
            if db.execute("select count(*) from kv where k like 'private:%' or k like 'bind:%'").fetchone()[0]:raise ValueError("private bindings")
        elif name.endswith("/local.sqlite3"):
            state=json.loads(db.execute("select value from state where key='main'").fetchone()[0])
            if state.get("mode")!="paused":raise ValueError("local state must be paused")
        elif name.endswith("/Growth30/ledger.sqlite3"):
            required={"jobs","entries","closed","expense","pause","reports","history","policy"}
            if not required<=tables:raise ValueError("ledger schema")
            if db.execute("SELECT COUNT(*) FROM jobs WHERE state='working' OR owner<>''").fetchone()[0]:
                raise ValueError("active ledger leases")
            if not {"mytel.one","tehnet.ir"}<={r[0] for r in db.execute("SELECT site FROM pause")}:
                raise ValueError("ledger must be paused")
        else:
            if not {"tasks","history"}<=tables:raise ValueError("queue schema")
            if "local_action" in tables and db.execute("SELECT COUNT(*) FROM local_action WHERE state='working' OR owner<>''").fetchone()[0]:
                raise ValueError("active queue leases")

def migrate(archive,destination):
    destination=Path(destination).resolve()
    if not (destination/"Package.json").is_file() or not (destination/"Desk/execution.py").is_file():
        raise ValueError("verified installation required")
    with zipfile.ZipFile(archive)as z, tempfile.TemporaryDirectory(dir=destination)as temp:
        names=z.namelist()
        if len(names)!=len(set(names)) or len(names)>20000 or "SHA256.json" not in names:raise ValueError("archive entries")
        for name in names:
            if name.startswith("/")or "\\"in name or ":"in name or ".."in name.split("/"):raise ValueError("archive path")
        if z.getinfo("SHA256.json").file_size>2_000_000:raise ValueError("manifest size")
        manifest=json.loads(z.read("SHA256.json"))
        selected=sorted(ALLOWED & set(names))
        if not {"Desk/Data/daily.sqlite3","Desk/Data/local.sqlite3"}<=set(selected):raise ValueError("missing snapshots")
        if sum(z.getinfo(n).file_size for n in selected)>LIMIT:raise ValueError("snapshot size")
        stage=Path(temp);targets=[]
        for name in selected:
            raw=z.read(name)
            if hashlib.sha256(raw).hexdigest()!=manifest.get(name):raise ValueError("checksum")
            target=(destination/name).resolve()
            if not target.is_relative_to(destination) or target.exists():raise FileExistsError(name)
            p=stage/(Path(name).parent.name+"-"+Path(name).name)
            with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
            validate(p,name);targets.append((p,target,name))
        # All files validated before installing any. An existing target is never overwritten.
        for _,target,_ in targets:
            if target.exists():raise FileExistsError(target.name)
        completed=[]
        try:
            for p,target,name in targets:
                target.parent.mkdir(parents=True,exist_ok=True)
                os.link(p,target);completed.append((target,name))
        except Exception:
            # Remove only newly created hard links after confirming identity.
            for target,name in reversed(completed):
                candidate=next(p for p,t,n in targets if n==name)
                if target.is_file()and os.path.samefile(candidate,target):target.unlink()
            raise
        return [name for _,_,name in targets]
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--archive",required=True)
    parser.add_argument("--destination",required=True)
    p=parser.parse_args()
    print(json.dumps({"imported":migrate(p.archive,p.destination),"active":False}))

