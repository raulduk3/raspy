"""The command raspy-calc through subprocess: each subcommand, the gate and one full MCP session on stdio."""
import os, sys, tempfile
sys.dont_write_bytecode = True
_STORE = tempfile.TemporaryDirectory(prefix="raspy-calc-cli-")
os.environ["RASPY_CALC_HOME"] = os.path.join(_STORE.name, "store")
import json, re, subprocess, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / "bin" / "raspy-calc"
WORK = Path(_STORE.name)
ENV = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(WORK / "home")}

def tearDownModule(): _STORE.cleanup()

MODEL = dict(schema="1", task_id="selection", source="fixture", variables=[dict(id="a", domain="binary", lb=0, ub=1), dict(id="b", domain="binary", lb=0, ub=1)],
             objective=dict(sense="min", unit="token", coeff=dict(a=120, b=80)), constraints=[dict(id="coverage", coeff=dict(a=1, b=1), sense=">=", rhs=1)])
MIXED = dict(MODEL, variables=[dict(id="a", domain="continuous", lb=0, ub=1), dict(id="b", domain="binary", lb=0, ub=1)])

def run(*args, stdin=""):
    return subprocess.run([sys.executable, str(BIN), *args], input=stdin, text=True, capture_output=True, env=ENV, timeout=60)
def js(*args, stdin=""):
    r = run(*args, stdin=stdin); return r.returncode, json.loads(r.stdout)
def write(name, text):
    p = WORK / name; p.write_text(text if isinstance(text, str) else json.dumps(text)); return str(p)
def forge(run_id):
    p = Path(os.environ["RASPY_CALC_HOME"]) / "receipts" / (run_id + ".json"); x = json.loads(p.read_text()); x["result"]["exact"] = "999"; p.write_text(json.dumps(x))

class Commands(unittest.TestCase):
    def test_evaluate(self):
        r = run("evaluate", "(0.10 + 0.20) * 3"); self.assertEqual(r.returncode, 0, r.stderr); self.assertRegex(r.stdout, r"^0\.9 \[calc:e-[0-9a-f]{16}\]\n$")
        r = run("evaluate", "2/3", "--places", "2"); self.assertEqual(r.returncode, 0); self.assertRegex(r.stdout, r"^0\.67 \[calc:e-[0-9a-f]{16}\]\nexact: 2/3\n$")
        code, a = js("evaluate", "--json", "1/3 + 1/6"); self.assertEqual((code, a["ok"], a["receipt"]["result"]["exact"], a["receipt"]["input"]["expression"]), (0, True, "0.5", "1/3 + 1/6"))
        code, a = js("--json", "evaluate", "--", "-3 + 4"); self.assertEqual((code, a["receipt"]["result"]["exact"]), (0, "1"))
        req = dict(schema="1", task_id="t", source="fixture", operation="percent", operands=[dict(value="1", unit="token"), dict(value="8", unit="token")])
        code, a = js("evaluate", "--json", json.dumps(req)); self.assertEqual((code, a["receipt"]["result"]["exact"], a["receipt"]["result"]["unit"]), (0, "12.5", "percent"))
        code, a = js("evaluate", "--json", "-", stdin=json.dumps(req)); self.assertEqual((code, a["receipt"]["result"]["exact"]), (0, "12.5"))
    def test_evaluate_refusals(self):
        r = run("evaluate", "__import__('os')"); self.assertEqual((r.returncode, r.stdout), (2, "")); self.assertIn("invalid_expression", r.stderr); self.assertIn("Withhold", r.stderr)
        code, a = js("evaluate", "--json", "1/0"); self.assertEqual((code, a["ok"], a["error"]), (2, False, "division_by_zero")); self.assertNotIn("receipt", a)
        code, a = js("evaluate", "--json", '{"schema":"1","schema":"1"}'); self.assertEqual((code, a["error"]), (2, "invalid_json"))
        self.assertEqual(run("evaluate").returncode, 2); self.assertEqual(run("nothing").returncode, 2); self.assertEqual(run().returncode, 2)
    def test_solve_verify_receipt(self):
        f = write("model.json", MODEL)
        r = run("solve", f); self.assertEqual(r.returncode, 0, r.stderr); self.assertRegex(r.stdout, r"^status: optimal \(backend exact, \d+ nodes\) \[calc:s-[0-9a-f]{16}\]\n")
        self.assertIn("objective: 80 token\nsolution: a=0 b=1\ncheck: verified\n", r.stdout); self.assertNotIn("NOT proven", r.stdout)
        code, a = js("solve", "-", "--json", "--backend", "exact", stdin=json.dumps(MODEL)); x = a["receipt"]["result"]; rid = a["receipt"]["run_id"]
        self.assertEqual((code, x["status"], x["candidate"], x["objective"], x["backend"], x["check"]["verified"], a["receipt"]["input"]["backend"]), (0, "optimal", dict(a="0", b="1"), "80", "exact", True, "exact"))
        r = run("verify", rid); self.assertEqual(r.returncode, 0, r.stderr); self.assertRegex(r.stdout, r"^verified: yes \(optimal_within_tolerances\) \[calc:v-[0-9a-f]{16}\]\n"); self.assertIn("proof of optimality is the solver status", r.stdout)
        code, v = js("verify", "--json", rid); self.assertEqual((code, v["receipt"]["result"]["verified"], v["receipt"]["result"]["proposed_objective"], v["receipt"]["solve_run_id"]), (0, True, "80", rid))
        r = run("receipt", rid); self.assertEqual(r.returncode, 0); self.assertTrue(r.stdout.startswith("state: valid\n{")); self.assertEqual(json.loads(r.stdout.split("\n", 1)[1]), a["receipt"])
        code, got = js("receipt", "--json", rid); self.assertEqual((code, got), (0, dict(state="valid", receipt=a["receipt"])))
        code, got = js("receipt", "--json", "s-" + "0" * 16); self.assertEqual((code, got), (1, dict(state="missing", receipt=None)))
    def test_solve_node_limit(self):
        n = 24; big = dict(MODEL, variables=[dict(id=f"i{k}", domain="binary", lb=0, ub=1) for k in range(n)], objective=dict(sense="max", coeff={f"i{k}": 20 + (k * 37) % 23 for k in range(n)}),
                           constraints=[dict(id="w", coeff={f"i{k}": 11 + (k * 53) % 19 for k in range(n)}, sense="<=", rhs=150)])
        f = write("big.json", big); code, a = js("solve", f, "--json", "--node-limit", "30"); x = a["receipt"]["result"]
        self.assertEqual((code, x["status"], x["optimality_proven"], x["nodes"], a["receipt"]["input"]["limits"]), (0, "limit", False, 30, dict(nodes=30)))
        r = run("solve", f, "--node-limit", "30"); self.assertEqual(r.returncode, 0); self.assertIn("status: limit", r.stdout); self.assertIn("Optimality is NOT proven.", r.stdout)
        r = run("verify", a["receipt"]["run_id"]); self.assertNotIn("optimal_within_tolerances", r.stdout)
    def test_solve_refusals(self):
        f = write("mixed.json", MIXED); r = run("solve", f, "--backend", "exact"); self.assertEqual((r.returncode, r.stdout), (2, "")); self.assertIn("needs_highs", r.stderr); self.assertIn("HiGHS", r.stderr)
        code, a = js("solve", write("float.json", dict(MODEL, objective=dict(sense="min", coeff=dict(a=0.1, b=80)))), "--json"); self.assertEqual((code, a["error"]), (2, "inexact_float"))
        code, a = js("solve", write("bad.json", "{not json"), "--json"); self.assertEqual((code, a["error"]), (2, "invalid_json"))
        code, a = js("solve", str(WORK / "absent.json"), "--json"); self.assertEqual((code, a["error"]), (2, "unreadable_file"))
        code, a = js("solve", write("list.json", "[1]"), "--json"); self.assertEqual((code, a["error"]), (2, "invalid_type"))
        self.assertEqual(run("solve", f, "--backend", "cplex").returncode, 2)
        infeasible = dict(MODEL, constraints=[dict(id="coverage", coeff=dict(a=1, b=1), sense=">=", rhs=3)]); r = run("solve", "-", stdin=json.dumps(infeasible))
        self.assertEqual(r.returncode, 0); self.assertIn("status: infeasible", r.stdout); self.assertNotIn("objective:", r.stdout)
    def test_verify_failures(self):
        code, a = js("evaluate", "--json", "5 * 5"); rid = a["receipt"]["run_id"]
        r = run("verify", rid); self.assertEqual(r.returncode, 0); self.assertIn("verified: yes (recomputed)", r.stdout); self.assertIn("value: 25\n", r.stdout)
        forge(rid); r = run("verify", rid); self.assertEqual(r.returncode, 1); self.assertIn("verified: NO", r.stdout); self.assertIn("receipt_forged", r.stdout)
        code, v = js("verify", "--json", "e-" + "0" * 16); self.assertEqual((code, v["receipt"]["result"]["failures"]), (1, ["receipt_missing"]))
        r = run("verify", "not-an-id"); self.assertEqual(r.returncode, 2); self.assertIn("invalid_id", r.stderr)
        good = dict(schema="1", task_id="selection", model=MODEL, candidate=dict(a="0", b="1"), objective="80")
        code, v = js("verify", "--json", write("v1.json", good)); x = v["receipt"]["result"]; self.assertEqual((code, x["verified"], x["claim"], x["solver_status"]), (0, True, "feasible_only", None))
        code, v = js("verify", "--json", "-", stdin=json.dumps(dict(good, objective="79"))); self.assertEqual((code, v["receipt"]["result"]["failures"]), (1, ["wrong_objective"]))
        code, v = js("verify", "--json", "-", stdin=json.dumps(dict(good, candidate=dict(a="0", b="0"), objective="0"))); self.assertEqual(code, 1); self.assertIn("constraint:coverage", v["receipt"]["result"]["failures"])
        code, v = js("verify", "--json", "-", stdin=json.dumps(dict(good, candidate=dict(a="0.5", b="0.5"), objective="100"))); self.assertEqual(code, 1); self.assertIn("integrality:a", v["receipt"]["result"]["failures"])
    def test_verify_with_the_solve_receipt(self):
        code, a = js("solve", "-", "--json", stdin=json.dumps(MODEL)); rec = a["receipt"]; req = dict(schema="1", task_id="selection", model=MODEL, solve_run_id=rec["run_id"], input_digest=rec["input_digest"], candidate=rec["result"]["candidate"], objective=rec["result"]["objective"])
        code, v = js("verify", "--json", "-", stdin=json.dumps(req)); self.assertEqual((code, v["receipt"]["result"]["claim"]), (0, "optimal_within_tolerances"))
        changed = json.loads(json.dumps(MODEL)); changed["objective"]["coeff"]["b"] = 81
        code, v = js("verify", "--json", "-", stdin=json.dumps(dict(req, model=changed))); x = v["receipt"]["result"]; self.assertEqual((code, x["claim"]), (1, "rejected")); self.assertIn("solve_receipt_mismatched", x["failures"]); self.assertIn("input_digest_mismatch", x["failures"])
        code, v = js("verify", "--json", "-", stdin=json.dumps(dict(req, candidate=dict(a="1", b="0"), objective="120"))); self.assertEqual(code, 1); self.assertIn("candidate_differs_from_receipt", v["receipt"]["result"]["failures"])
    def test_gate(self):
        ids = [js("evaluate", "--json", e)[1]["receipt"]["run_id"] for e in ("1 + 2", "10 / 4")]; solved = js("solve", "-", "--json", stdin=json.dumps(MODEL))[1]["receipt"]["run_id"]
        good = write("good.txt", f"The total is 3 [calc:{ids[0]}] and the ratio is 2.5 [calc:{ids[1]}].\nThe least cost is 80 tokens [calc:{solved}]. Again: 3 [calc:{ids[0]}].\n")
        r = run("gate", good); self.assertEqual((r.returncode, r.stdout), (0, "citations: 4, receipts: 3, bad: 0\n"))
        code, g = js("gate", "--json", good); self.assertEqual((code, g), (0, dict(ok=True, citations=4, receipts=3, bad=[])))
        r = run("gate", write("none.txt", "No number here.\n")); self.assertEqual((r.returncode, r.stdout), (0, "citations: 0, receipts: 0, bad: 0\n"))
        unknown = "e-" + "1" * 16; r = run("gate", write("unknown.txt", f"3 [calc:{ids[0]}] and 7 [calc:{unknown}] and 9 [calc:made-up] and [calc:]\n"))
        self.assertEqual(r.returncode, 1); self.assertEqual(r.stdout, f"citations: 4, receipts: 4, bad: 3\nbad: {unknown}: unknown\nbad: made-up: unknown\nbad: : unknown\n")
        forge(ids[1]); code, g = js("gate", "--json", "-", stdin=f"3 [calc:{ids[0]}], 999 [calc:{ids[1]}]"); self.assertEqual((code, g), (1, dict(ok=False, citations=2, receipts=2, bad=[dict(id=ids[1], state="forged")])))
        rejected = js("verify", "--json", "e-" + "2" * 16)[1]["receipt"]["run_id"]; r = run("gate", "-", stdin=f"[calc:{rejected}]"); self.assertEqual(r.returncode, 1); self.assertIn("the verification was rejected", r.stdout)
        r = run("gate", str(WORK / "absent.txt")); self.assertEqual(r.returncode, 2); self.assertIn("unreadable_file", r.stderr)
    def test_no_file_in_the_home_folder(self):
        run("evaluate", "1 + 1"); self.assertFalse((WORK / "home").exists()); self.assertTrue((WORK / "store" / "key").exists())

class Mcp(unittest.TestCase):
    def session(self, messages):
        r = run("mcp", stdin="\n".join(m if isinstance(m, str) else json.dumps(m) for m in messages) + "\n"); self.assertEqual(r.returncode, 0, r.stderr)
        return [json.loads(l) for l in r.stdout.splitlines()]
    def test_full_session(self):
        call = lambda i, name, arguments: dict(jsonrpc="2.0", id=i, method="tools/call", params=dict(name=name, arguments=arguments))
        o = self.session([dict(jsonrpc="2.0", id=1, method="initialize", params=dict(protocolVersion="2025-06-18", capabilities={}, clientInfo=dict(name="test", version="0"))),
                          dict(jsonrpc="2.0", method="notifications/initialized"), dict(jsonrpc="2.0", id=2, method="tools/list"),
                          call(3, "evaluate", dict(schema="1", task_id="t", source="fixture", operation="add", operands=[dict(value="0.10", unit="USD"), dict(value="0.20", unit="USD")], display=dict(places=2, rounding="ROUND_HALF_EVEN"))),
                          call(4, "solve", dict(MODEL, backend="auto")), dict(jsonrpc="2.0", id=5, method="ping")])
        self.assertEqual([x["id"] for x in o], [1, 2, 3, 4, 5]); self.assertTrue(all(x["jsonrpc"] == "2.0" and "error" not in x for x in o))
        init = o[0]["result"]; self.assertEqual((init["protocolVersion"], init["serverInfo"]["name"], init["capabilities"]), ("2025-06-18", "milp_calculator", dict(tools={}))); self.assertIn("[calc:", init["instructions"])
        tools = {t["name"]: t for t in o[1]["result"]["tools"]}; self.assertEqual(list(tools), ["evaluate", "solve", "verify"])
        for t in tools.values():
            s = t["inputSchema"]; self.assertEqual((s["type"], s["additionalProperties"]), ("object", False)); self.assertTrue(t["description"]); self.assertTrue(set(s["required"]) <= set(s["properties"]))
            self.check_schema(s, t["name"])
        ev, so, ve = (tools[n]["inputSchema"] for n in ("evaluate", "solve", "verify"))
        self.assertEqual(ev["required"], ["schema", "task_id", "source", "operation"]); self.assertIn("expression", ev["properties"]["operation"]["enum"]); self.assertIn("percent", ev["properties"]["operation"]["enum"])
        self.assertEqual(so["required"], ["schema", "task_id", "source", "variables", "objective", "constraints"]); self.assertEqual(so["properties"]["backend"]["enum"], ["auto", "exact", "highs"])
        self.assertEqual(so["properties"]["objective"]["properties"]["sense"]["enum"], ["min", "max"]); self.assertEqual(so["properties"]["constraints"]["items"]["properties"]["sense"]["enum"], ["<=", ">=", "="])
        self.assertEqual(so["properties"]["variables"]["items"]["properties"]["domain"]["enum"], ["binary", "integer", "continuous"]); self.assertEqual(so["properties"]["variables"]["items"]["required"], ["id", "domain", "lb", "ub"])
        self.assertEqual(ve["required"], ["schema", "task_id"]); self.assertTrue({"run_id", "model", "candidate", "objective"} <= set(ve["properties"])); self.assertEqual(ve["properties"]["model"]["properties"]["backend"]["enum"], ["auto", "exact", "highs"])
        a = json.loads(o[2]["result"]["content"][0]["text"]); self.assertFalse(o[2]["result"]["isError"]); self.assertEqual((a["receipt"]["result"]["exact"], a["receipt"]["result"]["display"]), ("0.3", "0.30"))
        s = json.loads(o[3]["result"]["content"][0]["text"]); self.assertFalse(o[3]["result"]["isError"]); self.assertEqual((s["receipt"]["result"]["status"], s["receipt"]["result"]["objective"], s["receipt"]["result"]["backend"]), ("optimal", "80", "exact"))
        self.assertEqual(o[4]["result"], {})
        # A second process reads the receipts of the first one: verify each of them, by id and by model.
        o = self.session([call(1, "verify", dict(schema="1", task_id="t", run_id=s["receipt"]["run_id"])), call(2, "verify", dict(schema="1", task_id="t", run_id=a["receipt"]["run_id"])),
                          call(3, "verify", dict(schema="1", task_id="selection", model=MODEL, candidate=dict(a="1", b="0"), objective="120")),
                          call(4, "evaluate", dict(schema="2")), call(5, "nothing", {}), dict(jsonrpc="2.0", id=6, method="resources/list"), "{broken", call(7, "solve", dict(MIXED, backend="exact"))])
        v = [json.loads(x["result"]["content"][0]["text"]) for x in o[:3]]; self.assertEqual([x["result"]["isError"] for x in o[:5]], [False, False, False, True, True])
        self.assertEqual([(x["receipt"]["result"]["verified"], x["receipt"]["result"]["claim"]) for x in v], [(True, "optimal_within_tolerances"), (True, "recomputed"), (True, "feasible_only")])
        self.assertIn("solver status", v[0]["receipt"]["result"]["optimality"])
        self.assertEqual(json.loads(o[3]["result"]["content"][0]["text"])["error"], "missing_field"); self.assertEqual(json.loads(o[4]["result"]["content"][0]["text"])["error"], "unknown_tool")
        self.assertEqual(o[5]["error"]["code"], -32601); self.assertEqual((o[6]["id"], o[6]["error"]["code"]), (None, -32700))
        refused = json.loads(o[7]["result"]["content"][0]["text"]); self.assertEqual((o[7]["result"]["isError"], refused["error"]), (True, "needs_highs")); self.assertNotIn("receipt", refused)
    def check_schema(self, s, where):
        """Each schema node has a type, and each object node names its properties."""
        self.assertIn("type", s, where)
        if s["type"] == "object": self.assertTrue("properties" in s or "additionalProperties" in s, where)
        for k, v in s.get("properties", {}).items(): self.check_schema(v, f"{where}.{k}")
        if isinstance(s.get("items"), dict): self.check_schema(s["items"], where + "[]")
        if isinstance(s.get("additionalProperties"), dict): self.check_schema(s["additionalProperties"], where + ".*")

if __name__ == "__main__": unittest.main()
