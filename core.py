# Created and owned by Shoukhin.
import json,re,math
from pathlib import Path
def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,63}",x):raise ValueError("invalid identifier")
    return x
def num(x,lo=0,hi=10**12):
    if type(x) is not int or not lo<=x<=hi:raise ValueError("invalid integer")
    return x
def text(x,limit=2000):
    if not isinstance(x,str) or not x.strip() or len(x)>limit or "\x00" in x:raise ValueError("invalid text")
    return x
def rows(x,limit=1000):
    if not isinstance(x,list) or len(x)>limit:raise ValueError("invalid list")
    return x
import sqlite3
def run(d,db=":memory:"):
    c=sqlite3.connect(db,timeout=5);c.row_factory=sqlite3.Row
    try:
        c.executescript("CREATE TABLE IF NOT EXISTS state(resource TEXT PRIMARY KEY,owner TEXT,epoch INTEGER NOT NULL,active INTEGER NOT NULL);CREATE TABLE IF NOT EXISTS journal(seq INTEGER PRIMARY KEY,resource TEXT,action TEXT,epoch INTEGER,accepted INTEGER,reason TEXT);");out=[]
        with c:
            c.execute("BEGIN IMMEDIATE")
            for x in rows(d["operations"],1000):
                a=x["action"];r=ident(x["resource"]);e=num(x["epoch"],1,2**63-1);old=c.execute("SELECT * FROM state WHERE resource=?",(r,)).fetchone()
                if a=="grant":
                    o=ident(x["owner"]);ok=old is None or e>old["epoch"] and not old["active"];reason="granted" if ok else "active_or_stale_epoch"
                    if ok:c.execute("INSERT INTO state VALUES(?,?,?,1) ON CONFLICT(resource) DO UPDATE SET owner=excluded.owner,epoch=excluded.epoch,active=1",(r,o,e))
                elif a=="revoke":
                    ok=old is not None and e==old["epoch"] and bool(old["active"]);reason="revoked" if ok else "no_matching_active_grant"
                    if ok:c.execute("UPDATE state SET active=0 WHERE resource=?",(r,))
                elif a=="check":
                    o=ident(x["owner"]);ok=old is not None and bool(old["active"]) and old["epoch"]==e and old["owner"]==o;reason="accepted" if ok else "revoked_or_owner_epoch_mismatch"
                else:raise ValueError("unknown action")
                seq=c.execute("INSERT INTO journal(resource,action,epoch,accepted,reason) VALUES(?,?,?,?,?)",(r,a,e,int(ok),reason)).lastrowid
                out.append({"seq":seq,"action":a,"accepted":ok,"reason":reason})
            if c.execute("SELECT count(*) FROM journal").fetchone()[0]>100000:raise ValueError("journal limit")
        return {"events":out}
    finally:c.close()
