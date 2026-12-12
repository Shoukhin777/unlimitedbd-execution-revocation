# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_accepted(self):
        self.assertTrue(run(E)["events"][1]["accepted"])
    def test_revoked(self):
        self.assertFalse(run(E)["events"][3]["accepted"])
    def test_new_epoch(self):
        self.assertTrue(run(E)["events"][-1]["accepted"])
    def test_no_grant_while_active(self):
        d=copy.deepcopy(E);d["operations"].pop(2);self.assertFalse(run(d)["events"][-1]["accepted"])
    def test_stale(self):
        d=copy.deepcopy(E);d["operations"][4]["epoch"]=1;self.assertFalse(run(d)["events"][4]["accepted"])
    def test_persist(self):
        with tempfile.TemporaryDirectory() as td:
            db=str(Path(td)/"gate.sqlite");run(dict(E,operations=E["operations"][:3]),db);self.assertFalse(run(dict(E,operations=E["operations"][3:4]),db)["events"][0]["accepted"])
