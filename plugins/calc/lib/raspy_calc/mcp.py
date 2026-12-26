"""The MCP server on stdio: one JSON-RPC message for each line. It uses only the standard library."""
import json, sys
from . import VERSION, api, core

def strict(s):
    """JSON with no duplicate key and no NaN or Infinity."""
    def no_dup(p):
        d = dict(p)
        if len(d) != len(p): raise ValueError("duplicate key")
        return d
    def bad(c): raise ValueError("nonfinite " + c)
    return json.loads(s, object_pairs_hook=no_dup, parse_constant=bad)

INSTRUCTIONS = "Send each derived number to evaluate, solve or verify. Cite the receipt as [calc:<run_id>] next to the number. If a tool fails, withhold the number."
DESC = {
    "evaluate": "Exact arithmetic, counts, comparisons, percentages, rounding and unit conversion. Use it for each derived number. Values are numeric strings with units. "
                "Example: {\"schema\":\"1\",\"task_id\":\"t\",\"source\":\"file.csv\",\"operation\":\"add\",\"operands\":[{\"value\":\"0.10\",\"unit\":\"USD\"},{\"value\":\"0.20\",\"unit\":\"USD\"}],"
                "\"display\":{\"places\":2,\"rounding\":\"ROUND_HALF_EVEN\"}}. The operation expression takes the field expression, for example \"(1/3 + 0.25) * 12\". "
                "count takes items (strings). set_compare takes left and right. The answer has a signed receipt.",
    "solve": "Solve a linear model with integer or continuous variables. The exact backend solves a pure integer model with finite bounds and proves optimality. "
             "The highs backend solves a model with a continuous variable and needs scipy. The answer has a signed receipt with the exact check of the solution. "
             "The status limit means that optimality is NOT proven.",
    "verify": "Repeat the exact check. Form 1: give run_id, the id of a receipt; the tool confirms its signature and calculates again from the stored input. "
              "Form 2: give model, candidate and objective. The check proves feasibility and the objective value. The proof of optimality is the solver status.",
}

S = dict(type="string")
NUM = dict(type="string", description="A decimal string such as 0.10, or n/d. Never a JSON number, never an expression.")
MNUM = dict(type=["string", "integer"], description="An integer, or an exact number as a string such as \"0.10\" or \"1/3\". A float that is not an integer value is refused.")
BOUND = dict(type=["string", "integer", "null"], description="A bound as an integer or a numeric string. null means no bound, and only a continuous variable can have it.")
def obj(req, **p): return dict(type="object", properties=p, required=req, additionalProperties=False)
BASE = dict(schema=dict(type="string", enum=["1"], description="The version of the request shape."), task_id=dict(type="string", description="The task that needs the number."),
            source=dict(type="string", description="The file, line or URL of the values."))
DISP = obj(["places", "rounding"], places=dict(type="integer", minimum=0, maximum=1000, description="Decimal places of the display value."), rounding=dict(type="string", enum=sorted(core.ROUNDINGS)))
LIST = dict(type="array", items=S)
COEFF = dict(type="object", additionalProperties=MNUM, description="Variable id to coefficient.")
MODEL = dict(
    **BASE, notes=S,
    backend=dict(type="string", enum=list(core.BACKENDS), description="auto (default): exact for a pure integer model with finite bounds, else highs."),
    variables=dict(type="array", minItems=1, description="The decision variables.", items=obj(
        ["id", "domain", "lb", "ub"], id=S, unit=S, domain=dict(type="string", enum=["binary", "integer", "continuous"]), lb=BOUND, ub=BOUND)),
    objective=obj(["sense", "coeff"], sense=dict(type="string", enum=["min", "max"], description="min or max."), unit=dict(type="string", description="Default: 1."), coeff=COEFF),
    constraints=dict(type="array", description="The linear constraints. An empty list is permitted.", items=obj(
        ["id", "coeff", "sense", "rhs"], id=S, coeff=COEFF, sense=dict(type="string", enum=["<=", ">=", "="]), rhs=MNUM, unit=S, hard=dict(type="boolean"))),
    limits=obj([], seconds=dict(type=["integer", "string"], description="Time limit. Default: none for exact, 60 for highs."), relative_gap=MNUM,
               nodes=dict(type="integer", minimum=1, description="Node limit. Default for exact: 2000000.")),
    tolerances=obj([], feasibility=MNUM, integrality=MNUM))
MREQ = ["schema", "task_id", "source", "variables", "objective", "constraints"]
POINT = dict(type="object", additionalProperties=NUM, description="Variable id to value, as numeric strings.")
IN = {
    "evaluate": obj(
        ["schema", "task_id", "source", "operation"], **BASE, operation=dict(type="string", enum=sorted(core.OPS)),
        operands=dict(type="array", description="For percent: [part, whole]. For percent_change: [new, old].", items=obj(
            ["value", "unit"], value=dict(type=["string", "null"], description=NUM["description"]), unit=dict(type="string", description="For example USD, token, ms, 1."), ref=S)),
        expression=dict(type="string", description="For the operation expression: numbers, + - * /, parentheses."),
        display=DISP, missing=dict(type="string", enum=["reject", "exclude"]), denominator=dict(type="string", enum=["observed", "all"]), to_unit=S,
        precision=dict(type="integer", minimum=1, maximum=500, description="Decimal places of sqrt."), items=LIST, left=LIST, right=LIST, distinct=dict(type="boolean"),
        rate=obj(["value", "from", "to", "source", "effective_date"], **{"value": NUM, "from": S, "to": S, "source": S, "effective_date": S}),
        price=obj(["currency", "billing_unit", "price_source", "effective_date"], currency=S, billing_unit=S, price_source=S, effective_date=S)),
    "solve": obj(MREQ, **MODEL),
    "verify": obj(
        ["schema", "task_id"], schema=BASE["schema"], task_id=BASE["task_id"],
        run_id=dict(type="string", pattern="^[esv]-[0-9a-f]{16}$", description="Form 1: the id of a stored receipt. Give no other field of form 2."),
        model=dict(obj(MREQ, **MODEL), description="Form 2: the model. Give also candidate and objective."), candidate=POINT, objective=NUM,
        input_digest=dict(type="string", description="Optional: the digest of the model."), solve_run_id=dict(type="string", description="Optional: the solve receipt of the candidate."),
        proposed=POINT, displayed=dict(type="object", additionalProperties=obj(["value", "places", "rounding"], value=NUM, places=dict(type="integer"), rounding=S))),
}

def reply(q):
    me = q.get("method"); p = q.get("params") or {}
    if me == "initialize": return dict(protocolVersion=p.get("protocolVersion", "2025-06-18"), capabilities=dict(tools={}), serverInfo=dict(name="milp_calculator", version=VERSION), instructions=INSTRUCTIONS)
    if me == "tools/list": return dict(tools=[dict(name=n, description=d, inputSchema=IN[n]) for n, d in DESC.items()])
    if me == "tools/call": a = api.call(p.get("name"), p.get("arguments")); return dict(content=[dict(type="text", text=json.dumps(a))], isError=not a["ok"])
    if me == "ping": return {}
    return None

def serve(stdin=None, stdout=None):
    stdin = stdin or sys.stdin; stdout = stdout or sys.stdout
    def send(o): stdout.write(json.dumps(o) + "\n"); stdout.flush()
    for line in stdin:
        if not line.strip(): continue
        try: q = strict(line)
        except ValueError: send(dict(jsonrpc="2.0", id=None, error=dict(code=-32700, message="parse error"))); continue
        if not isinstance(q, dict) or "id" not in q: continue
        r = reply(q) if isinstance(q.get("params") or {}, dict) else None
        send(dict(jsonrpc="2.0", id=q["id"], **(dict(error=dict(code=-32601, message="method not found")) if r is None else dict(result=r))))
    return 0
