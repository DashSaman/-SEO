"""Install smoke test. All persistent state goes to the isolated test directory."""
import os,sys,sqlite3
from pathlib import Path
assert os.environ.get("PERSIAN_DESK_TEST_DATA")
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root/"Desk"))
import daily,execution,desk,publication_check
daily.init()
assert daily.directory() and all(not row["active"] for row in daily.directory())
assert desk.state()["mode"]=="paused"
assert execution.summary()["integrity"]=="ok"
import autopilot
assert autopilot.status()['counts']=={}
publication_check.assert_disabled()
print("SQLite, initial project list, inactive publication, offline queue OK")

