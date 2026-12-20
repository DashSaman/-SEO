"""Fresh installation must not have any saved publishing/Telegram credentials."""
import daily
def assert_disabled():
    with daily.db() as c:
        count=c.execute("SELECT COUNT(*) FROM kv WHERE k LIKE 'private:%' OR k LIKE 'bind:%'").fetchone()[0]
        assert count==0
        assert c.execute("SELECT COUNT(*) FROM posts").fetchone()[0]==0

