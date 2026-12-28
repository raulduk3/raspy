"""Local signed receipts. The HMAC finds a changed receipt and a pasted fake. It does not stop a process
of the same Unix user that reads the key: that needs a different user or a daemon."""
import datetime, hashlib, hmac, json, os, re, secrets
from pathlib import Path
from . import POLICY_REVISION, VERSION

RUN_ID = re.compile(r"[esv]-[0-9a-f]{16}")

def home():
    """The store folder (mode 0700): RASPY_CALC_HOME, else the state folder of the user."""
    base = os.environ.get("RASPY_CALC_HOME")
    h = Path(base) if base else Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "raspy" / "calc"
    for d in (h, h / "receipts"):
        d.mkdir(parents=True, exist_ok=True, mode=0o700)
        if d.stat().st_mode & 0o777 != 0o700: d.chmod(0o700)
    return h

def canon(o): return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
def digest(o): return "sha256:" + hashlib.sha256(canon(o)).hexdigest()

def key():
    """The key of the store (mode 0600). A link puts the complete new key in place in one step."""
    h = home(); p = h / "key"
    if not p.exists():
        t = h / f"key.{secrets.token_hex(8)}.tmp"
        with os.fdopen(os.open(t, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f: f.write(secrets.token_bytes(32))
        try: os.link(t, p)
        except FileExistsError: pass
        finally: t.unlink()
    return p.read_bytes()

def sign(r): return hmac.new(key(), canon({k: v for k, v in r.items() if k != "hmac"}), hashlib.sha256).hexdigest()

def issue(tool, req, result, backend, status, **extra):
    """Write one receipt: the tool version, the operation, the full input, the result, the backend, the time and the HMAC."""
    r = dict(run_id=f"{tool[0]}-{secrets.token_hex(8)}", tool=tool, task_id=req.get("task_id"), input_digest=digest(req), input=req, policy_revision=POLICY_REVISION,
             tool_version=VERSION, backend=backend, timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
             validation_status=status, result=result, **extra)
    r["hmac"] = sign(r); p = home() / "receipts" / (r["run_id"] + ".json")
    with os.fdopen(os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f: json.dump(r, f, indent=1)
    return r

def check(run_id, input_digest=None, task_id=None, max_age_s=None, tool=None):
    """-> (state, receipt). The state is one of: valid, missing, forged, stale, mismatched."""
    if not isinstance(run_id, str) or not RUN_ID.fullmatch(run_id): return "missing", None
    try: r = json.loads((home() / "receipts" / (run_id + ".json")).read_text())
    except FileNotFoundError: return "missing", None
    except (ValueError, OSError): return "forged", None
    try: good = isinstance(r, dict) and hmac.compare_digest(str(r.get("hmac")), sign(r)) and r.get("run_id") == run_id and digest(r["input"]) == r["input_digest"]
    except (KeyError, TypeError, ValueError): good = False
    if not good: return "forged", None
    if r["policy_revision"] != POLICY_REVISION: return "stale", r
    age = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(r["timestamp"])).total_seconds()
    if max_age_s is not None and age > max_age_s: return "stale", r
    if (input_digest and r["input_digest"] != input_digest) or (task_id and r["task_id"] != task_id) or (tool and r["tool"] != tool): return "mismatched", r
    return "valid", r
