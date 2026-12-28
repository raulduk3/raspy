"""The receipt store: a valid receipt, a forged one, a changed input, an unknown id and the file modes."""
import os, sys, tempfile
sys.dont_write_bytecode = True
_STORE = tempfile.TemporaryDirectory(prefix="raspy-calc-receipts-")
os.environ["RASPY_CALC_HOME"] = os.path.join(_STORE.name, "deep", "store")
import json, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lib"))
from raspy_calc import VERSION, api, receipts

def tearDownModule(): _STORE.cleanup()

REQ = dict(schema="1", task_id="t", source="fixture", operation="add", operands=[dict(value="1", unit="1"), dict(value="2", unit="1")])
MODEL = dict(schema="1", task_id="m", source="fixture", variables=[dict(id="a", domain="binary", lb=0, ub=1), dict(id="b", domain="binary", lb=0, ub=1)],
             objective=dict(sense="min", coeff=dict(a=120, b=80)), constraints=[dict(id="cover", coeff=dict(a=1, b=1), sense=">=", rhs=1)])

def new(): return api.call("evaluate", REQ)["receipt"]
def path(i): return receipts.home() / "receipts" / (i + ".json")
def rewrite(i, edit):
    x = json.loads(path(i).read_text()); edit(x); path(i).write_text(json.dumps(x))

class Receipts(unittest.TestCase):
    def test_store_is_the_temporary_folder(self):
        self.assertEqual(receipts.home(), Path(os.environ["RASPY_CALC_HOME"])); self.assertTrue(str(receipts.home()).startswith(_STORE.name))
    def test_default_store_follows_the_state_folder(self):
        old = os.environ.pop("RASPY_CALC_HOME"); state = os.environ.get("XDG_STATE_HOME"); os.environ["XDG_STATE_HOME"] = os.path.join(_STORE.name, "state")
        try: self.assertEqual(receipts.home(), Path(_STORE.name) / "state" / "raspy" / "calc")
        finally:
            os.environ["RASPY_CALC_HOME"] = old
            if state is None: del os.environ["XDG_STATE_HOME"]
            else: os.environ["XDG_STATE_HOME"] = state
    def test_valid_receipt_and_its_fields(self):
        r = new(); s, got = receipts.check(r["run_id"]); self.assertEqual(s, "valid"); self.assertEqual(got, r)
        self.assertEqual((r["tool"], r["tool_version"], r["input"], r["result"]["exact"], r["result"]["operation"]), ("evaluate", VERSION, REQ, "3", "add"))
        self.assertEqual(r["input_digest"], receipts.digest(REQ)); self.assertRegex(r["timestamp"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00$"); self.assertRegex(r["hmac"], r"^[0-9a-f]{64}$")
    def test_solve_receipt_has_backend_and_status(self):
        r = api.call("solve", MODEL)["receipt"]
        self.assertEqual((r["backend"], r["result"]["backend"], r["result"]["status"], r["validation_status"], r["input"]), ("exact", "exact", "optimal", "verified", MODEL))
        self.assertEqual(receipts.check(r["run_id"], tool="solve")[0], "valid")
    def test_forged_result(self):
        r = new(); rewrite(r["run_id"], lambda x: x["result"].update(exact="4")); self.assertEqual(receipts.check(r["run_id"]), ("forged", None))
    def test_forged_hmac_and_new_receipt(self):
        r = new(); rewrite(r["run_id"], lambda x: x.update(hmac="0" * 64)); self.assertEqual(receipts.check(r["run_id"])[0], "forged")
        fake = dict(new(), run_id="e-" + "ab" * 8); path(fake["run_id"]).write_text(json.dumps(fake)); self.assertEqual(receipts.check(fake["run_id"])[0], "forged")
        path("e-" + "cd" * 8).write_text("not json"); self.assertEqual(receipts.check("e-" + "cd" * 8)[0], "forged")
        path("e-" + "ef" * 8).write_text("[1]"); self.assertEqual(receipts.check("e-" + "ef" * 8)[0], "forged")
    def test_changed_input(self):
        r = new(); rewrite(r["run_id"], lambda x: x["input"]["operands"][0].update(value="5")); self.assertEqual(receipts.check(r["run_id"])[0], "forged")
        r = new(); self.assertEqual(receipts.check(r["run_id"], input_digest=receipts.digest(dict(REQ, task_id="other")))[0], "mismatched")
        self.assertEqual(receipts.check(r["run_id"], task_id="other")[0], "mismatched"); self.assertEqual(receipts.check(r["run_id"], tool="solve")[0], "mismatched")
    def test_other_key(self):
        r = new(); k = receipts.home() / "key"; old = k.read_bytes(); k.write_bytes(b"x" * 32)
        try: self.assertEqual(receipts.check(r["run_id"])[0], "forged")
        finally: k.write_bytes(old)
        self.assertEqual(receipts.check(r["run_id"])[0], "valid")
    def test_unknown_id(self):
        for i in ["e-" + "0" * 16, "../key", "key", "", "e-xyz", None, 5, "e-" + "0" * 16 + "/../x"]: self.assertEqual(receipts.check(i), ("missing", None), i)
    def test_stale(self):
        r = new(); self.assertEqual(receipts.check(r["run_id"], max_age_s=-1)[0], "stale"); self.assertEqual(receipts.check(r["run_id"], max_age_s=3600)[0], "valid")
        old = receipts.POLICY_REVISION; receipts.POLICY_REVISION = "numeric-policy-2"
        try: self.assertEqual(receipts.check(r["run_id"])[0], "stale")
        finally: receipts.POLICY_REVISION = old
    def test_file_modes(self):
        r = new(); h = receipts.home(); mode = lambda p: p.stat().st_mode & 0o777
        self.assertEqual((mode(h), mode(h / "receipts"), mode(h / "key"), mode(path(r["run_id"]))), (0o700, 0o700, 0o600, 0o600))
        self.assertEqual(len((h / "key").read_bytes()), 32); self.assertEqual([p.name for p in h.iterdir() if p.name.endswith(".tmp")], [])
        h.chmod(0o755); receipts.home(); self.assertEqual(mode(h), 0o700)
    def test_verify_confirms_the_signature(self):
        r = new(); v = api.call("verify", dict(run_id=r["run_id"]))["receipt"]["result"]; self.assertEqual((v["verified"], v["claim"], v["exact"]), (True, "recomputed", "3"))
        rewrite(r["run_id"], lambda x: x["result"].update(exact="4")); v = api.call("verify", dict(run_id=r["run_id"]))["receipt"]
        self.assertEqual((v["result"]["verified"], v["result"]["failures"], v["validation_status"]), (False, ["receipt_forged"], "rejected"))
        v = api.call("verify", dict(run_id="s-" + "1" * 16))["receipt"]["result"]; self.assertEqual((v["verified"], v["failures"]), (False, ["receipt_missing"]))

if __name__ == "__main__": unittest.main()
