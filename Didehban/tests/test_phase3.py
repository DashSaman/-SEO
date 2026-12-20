from pathlib import Path
import tempfile,sys,os,time,json,sqlite3,unittest,zipfile,hashlib
from contextlib import closing
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT
sys.path[:0]=[str(SRC/'Desk'),str(SRC)]
TEMP=tempfile.TemporaryDirectory()
os.environ['PERSIAN_DESK_TEST_DATA']=TEMP.name
import daily,execution as q,autopilot as au,desk,growth30,portable,Migrate

def task(i,site="mytel.one",suffix="/example/"):
    return dict(id="OBS-"+i,site=site, title="fixture",action="review",acceptance="evidence",
                sources=["fixture"],priority=2,impact=3,risk=1,state="READY",reason="fixture",
                depends=[],destination="https://"+site+suffix)

def claim(t,n=100,flag="a"):
    with q.db() as c:
        rev=c.execute("SELECT revision FROM tasks WHERE id=?",(t["id"],)).fetchone()[0]
        return au.claim(c,t,rev,"catalog",q.digest(flag),n)

class Phase3(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=TEMP.name)
        self.old=q.DATA
        q.DATA=Path(self.temp.name)
    def tearDown(self):
        q.DATA=self.old
        self.temp.cleanup()
    def test_lease_and_receipt(self):
        t=task("lease");q.ingest([t])
        key,owner=claim(t)
        self.assertIsNone(claim(t,101))
        key2,owner2=claim(t,401)
        self.assertEqual(key,key2)
        self.assertNotEqual(owner,owner2)
        with q.db() as c:self.assertFalse(au.finish(c,key,owner,{"reason":"stale"},402))
        with q.db() as c:self.assertTrue(au.finish(c,key,owner2,{"reason":"fixture"},402))
        self.assertIsNone(claim(t,900))
        self.assertEqual(au.status()["counts"],{"done":1})
        self.assertEqual(au.status("tehnet.ir")["counts"],{})
    def test_bounded_failures(self):
        t=task("retry");q.ingest([t])
        for now in (100,1000,2800):
            key,owner=claim(t,now)
            with q.db() as c:self.assertFalse(au.finish(c,key,owner,{"reason":"fixture"},now,True))
        self.assertIsNone(claim(t,99999))
        self.assertEqual(au.status()["counts"],{"dead":1})
    def test_changed_task_blocks_stale_completion(self):
        t=task("changed");q.ingest([t]);key,owner=claim(t)
        q.mark(t["id"],"DONE","human evidence fixture")
        with q.db() as c:self.assertFalse(au.finish(c,key,owner,{"reason":"fixture"},101))
        self.assertEqual(q.worklist()[0]["state"],"DONE")
    def test_cache_scope_and_freshness(self):
        t=task("catalog","tehnet.ir","/product/fixture/")
        page=dict(url=t["destination"],kind="کالا",ok=True,status=200,at=100,title="fixture",heading="fixture",digest="0"*64,sitemap=True,gaps=["fixture"],peers=["https://mytel.one/"],verify=["model"])
        e=au.source(t,dict(rows=[page]),{},100)
        self.assertEqual(e["kind"],"catalog")
        self.assertEqual(e["peers"],[])
        self.assertEqual(au.assess(e)["publicWrites"],0)
        self.assertIsNone(au.source(t,dict(rows=[page]),{},100+au.CACHE_AGE+1))
    def test_cycle_dedup_and_no_publication(self):
        daily.init()
        site="tehnet.ir"
        t=task("cycle",site,"/product/fixture/")
        q.ingest([t])
        now=int(time.time())
        daily.save("catalog:"+site,{"rows":[dict(url=t["destination"],kind="کالا",ok=True,status=200,at=now,title="fixture",heading="fixture",digest="0"*64,sitemap=True,gaps=["fixture"],peers=[],verify=["model"])]})
        self.assertEqual(len(au.cycle([site],now=now)),1)
        self.assertEqual(au.cycle([site],now=now+10),[])
        receipt=au.status(site)["recent"][0]
        self.assertEqual(receipt["classLevel"],"A")
        self.assertEqual(receipt["publicWrites"],0)
        self.assertEqual(q.worklist()[0]["state"],"READY")
    def test_transfer_sanitizes_leases_and_preserves_ledger(self):
        daily.init();desk.put(desk.initial())
        daily.save("private:fixture","discard")
        daily.save("bind:fixture","discard")
        t=task("transfer");q.ingest([t]);claim(t)
        with growth30.db() as c:
            c.execute("INSERT OR REPLACE INTO jobs VALUES(?,?,?,?,?,?,?)",("fixture","mytel.one","working",100,1,"owner-fixture",""))
            c.execute("INSERT OR REPLACE INTO expense VALUES(?,?)",("1"*64,1000))
        data=portable.bundle()
        archive=Path(self.temp.name)/"private.zip"
        archive.write_bytes(data)
        destination=Path(self.temp.name)/"migrated";(destination/"Desk").mkdir(parents=True)
        (destination/"Package.json").write_text("{}")
        (destination/"Desk/execution.py").write_text("# fixture")
        imported=Migrate.migrate(archive,destination)
        self.assertIn("Desk/Data/Growth30/ledger.sqlite3",imported)
        with closing(sqlite3.connect(destination/"Desk/Data/Growth30/ledger.sqlite3")) as c:
            self.assertEqual(c.execute("SELECT paid FROM expense").fetchone()[0],1000)
            self.assertEqual(c.execute("SELECT state,owner FROM jobs WHERE k='fixture'").fetchone(),("error",""))
            self.assertEqual(c.execute("SELECT COUNT(*) FROM pause").fetchone()[0],2)
        with closing(sqlite3.connect(destination/"Desk/Data/Execution/queue.sqlite3")) as c:
            self.assertEqual(c.execute("SELECT state,owner FROM local_action").fetchone(),("retry",""))
        with self.assertRaises(FileExistsError):Migrate.migrate(archive,destination)
        with zipfile.ZipFile(archive) as original:
            tampered=archive.with_name("tampered.zip")
            with zipfile.ZipFile(tampered,"w") as new:
                for n in original.namelist():
                    raw=original.read(n)
                    new.writestr(n,raw+b"tamper" if n.endswith("ledger.sqlite3") else raw)
        dest2=Path(self.temp.name)/"tampered";(dest2/"Desk").mkdir(parents=True)
        (dest2/"Package.json").write_text("{}");(dest2/"Desk/execution.py").write_text("# fixture")
        with self.assertRaises(ValueError):Migrate.migrate(tampered,dest2)
        self.assertFalse((dest2/"Desk/Data").exists())
if __name__=="__main__":
    try:unittest.main()
    finally:TEMP.cleanup()

