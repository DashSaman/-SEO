"""Optional, locked offline release-quality inspection of an explicitly staged HTML tree."""
from pathlib import Path
import argparse,hashlib,json,sys,tempfile,re,stat,zipfile

HERE=Path(__file__).resolve().parent
def execute(directory,site,output):
    source=Path(directory).resolve(strict=True)
    if not source.is_dir():raise ValueError("staged directory required")
    if not re.fullmatch(r"https://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,63}",site):
        raise ValueError("public site origin required")
    output=Path(output).resolve()
    if output.exists() or output.is_relative_to(source):
        raise ValueError("choose a fresh result outside the staged input")
    paths=list(source.rglob("*"))
    if len(paths)>4000 or any(p.is_symlink() or getattr(p.stat(),"st_file_attributes",0)&0x400 for p in paths):
        raise ValueError("bounded ordinary staged files required")
    files=[p for p in paths if p.is_file()]
    if sum(p.stat().st_size for p in files)>40_000_000 or len(files)>300:
        raise ValueError("staged input size limit")
    prov=json.loads((HERE/"indexgap-provenance.json").read_text("utf8"))
    wheel=HERE/prov["wheel"]
    if hashlib.sha256(wheel.read_bytes()).hexdigest()!=prov["sha256"]:raise ValueError("tool integrity")
    def guard(event,args):
        if event.startswith("socket.") or event in ("subprocess.Popen","os.system"):
            raise RuntimeError("offline quality check: network/process denied")
    sys.addaudithook(guard)
    with tempfile.TemporaryDirectory() as tmp:
        scratch=Path(tmp).resolve();library=scratch/"library"
        with zipfile.ZipFile(wheel) as archive:
            if len(set(archive.namelist()))!=len(archive.namelist()) or archive.testzip():
                raise ValueError("wheel entries")
            for member in archive.infolist():
                target=(library/member.filename).resolve()
                if not target.is_relative_to(library) or any(c in member.filename for c in (":", "\\")) or stat.S_ISLNK(member.external_attr>>16):
                    raise ValueError("wheel path")
                archive.extract(member,library)
        sys.path.insert(0,str(library))
        from indexgap.commands import check
        from indexgap import __version__
        if __version__!=prov["version"]:raise ValueError("tool version")
        config=scratch/"indexgap.json";config.write_text("{}",encoding="utf8")
        result=check.run(root=str(source),site=site,config=str(config),no_aeo=True,strict=False)
    issues=result.context["analysis"]["issues"]
    counts={}
    for issue in issues:counts[issue[2]]=counts.get(issue[2],0)+1
    receipt={"tool":"IndexGap","version":__version__,"site":site,"mode":"offline_staged",
             "findings":counts,"needsHumanReview":True,"network":"denied","externalWrites":0}
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x",encoding="utf8") as f:json.dump(receipt,f,ensure_ascii=False,indent=2)
    return receipt
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True);p.add_argument("--site",required=True);p.add_argument("--output",required=True)
    a=p.parse_args()
    print(json.dumps(execute(a.input,a.site,a.output),ensure_ascii=False))

