"""One session title format for every client. See docs/session-naming.md.

    [host/project] purpose(area): Description #ref · who · client · provider/model · type · YYYY-MM-DD

`what` is `purpose(area): Description #ref`. `who` is the person or agent that started the
session. `client` is the program, with `:account` when a launcher names an account. `model` is
information only: the provider and the model that the client reports. Each client, each provider and
each model is permitted. When the client reports no provider, the field is the model. When it reports
no model, the field is absent. `type` says how the session runs.

That is the full form, and it is the default. A person selects fewer fields with the variable
RASPY_TITLE_FIELDS or the file ~/.config/raspy/title.json (`title_fields`). `what` is in each form.
"""
import datetime
import getpass
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys

SEP = ' · '
WHAT_MAX = 80
# ASCII, not U+2026: a client can store `…` as `...`, and a title that changes when the client
# stores it never becomes stable.
ELLIPSIS = '...'
UNTITLED = 'chat(misc): Untitled session'
PURPOSES = ('feat', 'fix', 'refactor', 'docs', 'test', 'chore', 'loop', 'review', 'spike', 'forensics', 'ops',
            'chat', 'plan', 'research', 'write', 'admin', 'learn', 'personal')
TYPES = ('interactive', 'headless', 'subagent', 'seat', 'loop', 'scheduled', 'web', 'cloud')
_TOKEN = r'[A-Za-z0-9][A-Za-z0-9._@#:+-]*'
_MODEL = r'[A-Za-z0-9][A-Za-z0-9._:+-]*(?:/[A-Za-z0-9][A-Za-z0-9._:+-]*)?'
TITLE = re.compile(rf'^\[(?P<host>{_TOKEN})/(?P<project>{_TOKEN})\] (?P<what>.+?) · (?P<who>{_TOKEN}) · '
                   rf'(?P<client>{_TOKEN})(?: · (?P<model>{_MODEL}))? · (?P<type>[a-z]+) · (?P<date>\d{{4}}-\d{{2}}-\d{{2}})$')
WHAT = re.compile(r'^(?P<purpose>[a-z]+)\((?P<area>[a-z0-9][a-z0-9-]*)\): (?P<description>\S.*?)(?: (?P<ref>#\d+))?$')
# The fields that a setting can select, in the sequence of the title. `what` is always there.
FIELDS = ('host', 'project', 'who', 'client', 'model', 'type', 'date')
PRESETS = {'full': FIELDS, 'short': ('project',), 'none': ()}
FIELDS_VARIABLE = 'RASPY_TITLE_FIELDS'
SETTINGS_FILE = '.config/raspy/title.json'
WHO_SIGNS = str.maketrans({'\uff20': '@'})    # a client can store the full-width sign for `@` in worker@parent
_SECRET = re.compile(r'(sk-[A-Za-z0-9_-]{12,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[abp]-|AKIA[0-9A-Z]{16}|'
                     r'-----BEGIN|eyJ[A-Za-z0-9_-]{20,}\.)')


def title_settings():
    """The settings file of the titles of one user as a dict; empty when it is absent or not valid."""
    try:
        found = json.loads((Path.home() / SETTINGS_FILE).read_text(encoding='utf-8'))
    except (OSError, ValueError, RuntimeError):
        return {}
    return found if isinstance(found, dict) else {}


def title_fields():
    """The fields of a title on this machine, in the sequence of FIELDS.

    The variable RASPY_TITLE_FIELDS wins over `fields` of the settings file. A value is `full`, `short`
    (the project only), `none`, or names of FIELDS with commas. A name that is no field is ignored.
    No setting, or a setting with no good name, gives the full form: a title hook must never fail."""
    value = os.environ.get(FIELDS_VARIABLE) or title_settings().get('fields')
    if isinstance(value, (list, tuple)):
        value = ','.join(str(name) for name in value)
    if not isinstance(value, str) or not value.strip():
        return FIELDS
    value = value.strip().lower()
    if value in PRESETS:
        return PRESETS[value]
    names = {name.strip() for name in value.split(',')}
    return tuple(name for name in FIELDS if name in names) or FIELDS


_PARTS = {'who': _TOKEN, 'client': _TOKEN, 'type': '[a-z]+', 'date': r'\d{4}-\d{2}-\d{2}'}
_PATTERNS = {FIELDS: TITLE}


def title_pattern(fields=None):
    """The pattern of a title that has these fields."""
    fields = tuple(fields) if fields is not None else title_fields()
    if fields not in _PATTERNS:
        head = '/'.join(f'(?P<{name}>{_TOKEN})' for name in ('host', 'project') if name in fields)
        tail = ''.join(f'(?: · (?P<model>{_MODEL}))?' if name == 'model' else f' · (?P<{name}>{_PARTS[name]})'
                       for name in FIELDS[2:] if name in fields)
        _PATTERNS[fields] = re.compile((rf'^\[{head}\] ' if head else '^') + r'(?P<what>.+?)' + tail + '$')
    return _PATTERNS[fields]


def title_form(fields=None):
    """The form of a title with these fields, in words for a message."""
    fields = tuple(fields) if fields is not None else title_fields()
    head = '/'.join(name for name in ('host', 'project') if name in fields)
    names = {'model': 'provider/model', 'date': 'YYYY-MM-DD'}
    return ((f'[{head}] ' if head else '') + 'purpose(area): Description #ref'
            + ''.join(SEP + names.get(name, name) for name in FIELDS[2:] if name in fields))


# The first guess of the purpose from the words of a prompt, a title or a branch. The model of the
# session knows the task and corrects the guess.
_PURPOSE_RULES = (
    ('review', r'\b(review|pr #?\d+|pull request|audit)\b'),
    ('forensics', r'\b(diagnos\w*|root cause|forensic\w*|incident|outage|why (is|does|did)|logs?)\b'),
    ('fix', r'\b(fix\w*|bug\w*|broken|error\w*|crash\w*|fail\w*|regression|repair|stuck|not working)\b'),
    ('ops', r'\b(deploy\w*|release\w*|restart\w*|install\w*|configur\w*|dns|ssh|webhook|credential\w*|'
            r'login|backup\w*|upgrade\w*|provision\w*)\b'),
    ('test', r'\b(tests?|testing|coverage|e2e|qa)\b'),
    ('refactor', r'\b(refactor\w*|clean ?up|consolidat\w*|restructur\w*|rename\w*|simplif\w*)\b'),
    ('docs', r'\b(docs?|documentation|readme|runbook)\b'),
    ('plan', r'\b(plan\w*|design\w*|architect\w*|roadmap|spec\w*|proposal|scope)\b'),
    ('research', r'\b(research\w*|compar\w*|evaluat\w*|options|inventory|investigat\w*|explor\w*)\b'),
    ('write', r'\b(draft\w*|letter|announcement|blog post|reply to|write (an?|the) \w+|writing)\b'),
    ('admin', r'\b(invoice\w*|billing|tax\w*|payment\w*|subscription\w*)\b'),
    ('learn', r'^(how|what|explain|teach)\b|\b(how do i|what is)\b'),
    ('feat', r'\b(add\w*|build\w*|implement\w*|creat\w*|support\w*|new|feature|enable\w*|automat\w*|'
             r'improv\w*)\b'),
    ('chat', r'\b(status|question|update|check)\b'),
)
_VERBS = re.compile(r'(fix|add|build|make|implement|create|support|review|investigate|plan|design|research|'
                    r'refactor|rename|update|check|write|draft|improve|enable)\w*')
_BRANCH_PREFIX = re.compile(r'^(?:claude|codex|wip|worktree|agent|users?/[^/]+)/')
_STOP = set('a an the and or for to of in on with from into via by at as is are be my our this that it its '
            'new use using session sessions app task ok please only'.split())


def infer_purpose(text, branch=None, default='chat'):
    """Return (purpose, area) guessed from a title, prompt or branch name."""
    branch = _BRANCH_PREFIX.sub('', branch or '')
    head = branch.split('/', 1)[0] if '/' in branch else ''
    words = ' '.join(filter(None, [text or '', re.sub(r'[-_/]+', ' ', re.sub(r'-[0-9a-f]{6}$', '', branch))])).lower()
    purpose = head if head in PURPOSES else None
    if not purpose:
        purpose = next((name for name, rule in _PURPOSE_RULES if re.search(rule, words)), default)
    area = 'misc'
    slug = re.sub(r'[-_/]+', ' ', re.sub(r'-[0-9a-f]{6}$', '', branch.split('/', 1)[1])) if head else ''
    for word in re.findall(r'[a-z][a-z0-9.-]{1,30}', f'{slug} {words}'.lower()):
        word = word.strip('.-')
        if len(word) > 2 and word not in _STOP and word not in PURPOSES and not re.fullmatch(_VERBS, word):
            area = word
            break
    return purpose, token(area.lower(), 'misc')[:24]


# Text a client puts in front of the first prompt; it never describes the task.
_INJECTED = re.compile(r'^(you are operating in a git worktree|caveat:|warmup\b|this session is being continued|'
                       r'base directory for this skill|\[request interrupted|contents of /|<command-|'
                       r'the user hasn.t heard from you)', re.I)
_TAGGED = re.compile(r'<(system-reminder|command-[a-z-]+|local-command-[a-z-]+|pasted_content)[^>]*>.*?</\1>', re.S)
_ANY_TAG = re.compile(r'<[^>]{1,80}>')
_PASSWORD = re.compile(r'(?i)\b(?:password|passwd|secret|token|api[_-]?key|bearer)\b\s*[=:]?\s*\S+|\b[A-Za-z0-9+/_-]{32,}\b')


def describe_prompt(text, limit=60):     # 60 is DESCRIPTION_MAX: one limit for each client
    """First line of a prompt that describes the task: no injected text, markup, URLs or secrets."""
    if not isinstance(text, str):
        return None
    text = _ANY_TAG.sub(' ', _TAGGED.sub(' ', text))
    for line in text.splitlines():
        line = re.sub(r'https?://\S+', ' ', line)
        line = _PASSWORD.sub('[redacted]', _SECRET.sub('[redacted]', line))
        line = ' '.join(re.sub(r'^[\s#>*\-•`]+', '', line).replace('·', '-').split())
        if len(re.findall(r'[A-Za-z0-9]', line)) < 3 or _INJECTED.match(line):
            continue
        if len(line) > limit:
            cut = line[:limit - len(ELLIPSIS)]
            line = (cut[:cut.rfind(' ')] if cut.rfind(' ') > limit // 2 else cut).rstrip(' ,.;:-') + ELLIPSIS
        return line[0].upper() + line[1:]
    return None


def contextual_part(title):
    """The part a model writes, taken from any title: (what, who) or None.

    Accepts `purpose(area): Description #ref`, the same with ` · who` after it (a spawned worker
    names its parent this way), and a full or damaged title with a valid `what`. The model never
    has to write host, project, client, model, type or date; `format_title` adds them."""
    if not isinstance(title, str):
        return None
    title = title.translate(WHO_SIGNS)
    parsed = parse(title)
    if parsed and parsed['purpose'] and title_fields() != FIELDS:
        return parsed['what'], parsed['who']     # a title in the selected form: its who is the field who, or none
    text = re.sub(r'^\[[^\]]*\]\s*', '', title.strip())
    parts = [part.strip() for part in text.split(SEP)]
    if not WHAT.match(parts[0]):
        return None
    who = parts[1] if len(parts) > 1 and re.fullmatch(_TOKEN, parts[1]) else None
    return parts[0], who


def token(value, fallback):
    value = str(value or '').translate(WHO_SIGNS)
    value = re.sub(r'[^A-Za-z0-9._@#:+-]+', '-', str(value or '')).strip('-.')
    return value[:40] or fallback


def clean_what(text, default_purpose=None, branch=None):
    """Normalise free text into the `what` field; never raise on untrusted input."""
    if not isinstance(text, str):
        return UNTITLED
    parsed = TITLE.match(text.strip()) or title_pattern().match(text.strip())
    if parsed:
        text = parsed['what']
    text = ' '.join(text.replace('·', '-').split())
    text = _SECRET.sub('[redacted]', text)
    if not text:
        return UNTITLED
    if not WHAT.match(text):
        purpose, area = infer_purpose(text, branch)
        if default_purpose and purpose == 'chat':
            purpose = default_purpose
        text = f'{purpose}({area}): {text[0].upper()}{text[1:]}'
    if len(text) > WHAT_MAX:
        text = text[:WHAT_MAX - len(ELLIPSIS)].rstrip() + ELLIPSIS
    return text


def project_of(cwd, home=None):
    home = Path(home or Path.home())
    if not cwd:
        return 'none'
    path = Path(cwd)
    try:
        common = subprocess.run(['git', '-C', str(path), 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                                capture_output=True, text=True, timeout=3, stdin=subprocess.DEVNULL)
        if common.returncode == 0 and common.stdout.strip():
            git_dir = Path(common.stdout.strip())
            return token(git_dir.parent.name if git_dir.name == '.git' else git_dir.name.removesuffix('.git'), 'repo')
    except (OSError, subprocess.SubprocessError):
        pass
    # Worktree paths that no longer exist still name their repository.
    parts = path.parts
    if '.claude' in parts and 'worktrees' in parts:
        return token(parts[parts.index('.claude') - 1], 'repo')
    if path == home:
        return 'home'
    try:
        rel = path.relative_to(home)
    except ValueError:
        return token(path.name, 'none')
    if rel.parts and rel.parts[0] in ('dev', 'Dev', 'src', 'code', 'projects') and len(rel.parts) > 1:
        return token(rel.parts[1], 'none')
    return token(rel.parts[0] if rel.parts else 'home', 'home')


def default_who():
    return token(os.environ.get('RASPY_SESSION_WHO') or getpass.getuser(), 'unknown')


def client_label(client, account=None):
    client = token(client, 'unknown')
    account = account if account is not None else os.environ.get('RASPY_SESSION_ACCOUNT')
    return f'{client}:{token(account, "")}' if account and token(account, '') else client


def model_label(provider=None, model=None):
    """`provider/model`, the model only, the provider only, or None: only what the client reports.
    The title shows the two values as information. No provider and no model is a default."""
    provider = provider or os.environ.get('RASPY_SESSION_PROVIDER')
    model = model or os.environ.get('RASPY_SESSION_MODEL')
    if not provider and model and '/' in model:
        provider, model = model.split('/', 1)
    provider = re.sub(r'[^a-z0-9.-]+', '-', (provider or '').lower()).strip('-.')
    if model:
        model = re.sub(r'^(claude-|models/)', '', model.rsplit('/', 1)[-1])
        model = token(re.sub(r'-\d{8}$', '', model), '')
    return '/'.join(part for part in (provider, model) if part) or None


def format_title(what, *, client, cwd=None, who=None, host=None, project=None, date=None, account=None,
                 provider=None, model=None, kind=None, purpose=None, branch=None, fields=None):
    """One title. `fields` names the fields; None means the setting of this machine (`title_fields`)."""
    date = date or datetime.date.today().isoformat()
    if isinstance(date, (int, float)):
        date = datetime.datetime.fromtimestamp(date / 1000 if date > 1e11 else date).date().isoformat()
    date = str(date)[:10]
    kind = kind or os.environ.get('RASPY_SESSION_TYPE') or 'interactive'
    if kind not in TYPES:
        kind = 'interactive'
    fields = tuple(fields) if fields is not None else title_fields()
    value = {'host': lambda: token((host or socket.gethostname().split(".")[0]).lower(), "host"),
             'project': lambda: token(project or project_of(cwd), "none"),
             'who': lambda: token(who or default_who(), "unknown"),
             'client': lambda: client_label(client, account),
             'model': lambda: model_label(provider, model), 'type': lambda: kind, 'date': lambda: date}
    head = '/'.join(value[name]() for name in ('host', 'project') if name in fields)
    tail = [value[name]() for name in FIELDS[2:] if name in fields]
    return ((f'[{head}] ' if head else '') + clean_what(what, purpose, branch)
            + ''.join(SEP + part for part in tail if part))       # no model that is known: no model field


def parse(title, fields=None):
    """The fields of a title in the form of this machine, or None. A field that the form does not hold is None."""
    selected = tuple(fields) if fields is not None else title_fields()
    match = title_pattern(selected).match(title.translate(WHO_SIGNS)) if isinstance(title, str) else None
    if not match or (selected != FIELDS and SEP.strip() in match['what']):
        return None
    fields = dict(dict.fromkeys(('host', 'project', 'what', 'who', 'client', 'model', 'type', 'date')), **match.groupdict())
    what = WHAT.match(fields['what'])
    fields.update(what.groupdict() if what else {'purpose': None, 'area': None, 'description': None, 'ref': None})
    return fields


DESCRIPTION_MAX = 60
STYLE = ('`purpose(area): Description #ref`. purpose: one of ' + ', '.join(PURPOSES) + '. area: the part of the '
         'project the work changes or studies, one lowercase word or a hyphenated slug (for example ui, auth, '
         'naming, platform); never misc unless no part fits. Description: what the session does, as an instruction '
         'with a verb first, sentence case, 2 to 10 words, at most 60 characters, no full stop, no ellipsis, no '
         'raw prompt text. #ref: the issue or task number only when it exists. Example: '
         '`fix(naming): Keep a rename when the app restores an old title #12`.')


def style_problems(what):
    """Why a model-written `purpose(area): Description #ref` is not standard; empty when it is."""
    if not isinstance(what, str):
        return ['the title is missing']
    what = what.strip()
    if SEP.strip() in what:
        return ['write only purpose(area): Description #ref; the hook adds every other field']
    match = WHAT.match(what)
    if not match:
        return ['the title is not purpose(area): Description #ref']
    found = []
    if match['purpose'] not in PURPOSES:
        found.append(f"purpose {match['purpose']} is not one of {', '.join(PURPOSES)}")
    if len(match['area']) > 24:
        found.append('area is longer than 24 characters')
    if match['area'] == 'misc' and match['purpose'] != 'chat':
        found.append('area misc says nothing; name the part of the project')
    words = match['description'].split()
    first = words[0]
    if not first[:1].isupper():
        found.append('Description must start with a capital letter')
    if first.lower().endswith('ing') and len(first) > 5:
        found.append(f'Description must start with a verb as an instruction, not "{first}"')
    if not 2 <= len(words) <= 10:
        found.append('Description must have 2 to 10 words')
    if len(match['description']) > DESCRIPTION_MAX:
        found.append(f'Description is longer than {DESCRIPTION_MAX} characters')
    if match['description'].endswith(('.', ELLIPSIS, '\u2026')):
        found.append('Description must not end with a full stop or an ellipsis')
    if len(what) > WHAT_MAX:
        found.append(f'the title is longer than {WHAT_MAX} characters')
    if _SECRET.search(what):
        found.append('the title looks like it contains a secret')
    return found


def problems(title):
    found = []
    parsed = parse(title)
    if not parsed:
        return ['does not match ' + title_form()]
    if not parsed['purpose']:
        found.append('what is not purpose(area): Description')
    elif parsed['purpose'] not in PURPOSES:
        found.append(f"purpose {parsed['purpose']} is not one of {', '.join(PURPOSES)}")
    if parsed['type'] is not None and parsed['type'] not in TYPES:
        found.append(f"type {parsed['type']} is not one of {', '.join(TYPES)}")
    if parsed['what'] == UNTITLED:
        found.append('what is still a placeholder')
    if _SECRET.search(title):
        found.append('looks like it contains a secret')
    if len(parsed['what']) > WHAT_MAX:
        found.append(f'what is longer than {WHAT_MAX} characters')
    try:
        datetime.date.fromisoformat(parsed['date'] or '2000-01-01')
    except ValueError:
        found.append('date is not a real date')
    return found


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(prog='ai-title', description='Format and check unified session titles.')
    sub = p.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('format', help='print a title for the current or given context')
    f.add_argument('what', nargs='?', default=UNTITLED)
    f.add_argument('--client', required=True, help='the name of the program; each name is permitted')
    f.add_argument('--cwd', default=None)
    for name in ('who', 'host', 'project', 'date', 'account', 'provider', 'model'):
        f.add_argument(f'--{name}')
    f.add_argument('--type', dest='kind', choices=TYPES)
    f.add_argument('--purpose', choices=PURPOSES, help='used when what has no purpose(area): prefix and no guess fits')
    f.add_argument('--branch', help='git branch; its kind and slug help guess purpose and area')
    f.add_argument('--from-prompt', action='store_true',
                   help='what is the raw text of a prompt: use its first line that describes the task')
    g = sub.add_parser('guess', help='print the guessed purpose and area for a text and branch')
    g.add_argument('text')
    g.add_argument('--branch')
    c = sub.add_parser('check', help='exit 1 and list problems when a title does not conform')
    c.add_argument('title')
    c.add_argument('--json', action='store_true')
    a = sub.add_parser('parse', help='print the fields of a conforming title as JSON')
    a.add_argument('title')
    sub.add_parser('fields', help='print the fields that a title has on this machine (RASPY_TITLE_FIELDS)')
    n = sub.add_parser('name', help='set the title of the Antigravity conversation of this shell')
    n.add_argument('what', help='purpose(area): Description #ref')
    n.add_argument('--model', help='the model of the conversation, when you know it')
    n.add_argument('--who')
    for name, text in (('install', 'put the title hooks and the title rule into the homes of the clients'),
                       ('status', 'show the title parts of those homes; exit 1 when a part is not correct')):
        i = sub.add_parser(name, help=text)
        i.add_argument('--home', help='the home folder to change or to examine (default: your home)')
        i.add_argument('--client', action='append', choices=('claude', 'codex', 'pi', 'antigravity'),
                       help='one client only; you can give the option more than one time')
    args = p.parse_args(argv)
    if args.cmd == 'format':
        if args.from_prompt:
            args.what = describe_prompt(args.what, DESCRIPTION_MAX) or UNTITLED
        print(format_title(args.what, client=args.client, cwd=args.cwd or os.getcwd(), who=args.who,
                           host=args.host, project=args.project, date=args.date, account=args.account,
                           provider=args.provider, model=args.model, kind=args.kind, purpose=args.purpose,
                           branch=args.branch))
        return 0
    if args.cmd == 'name':
        from raspy_sessions import antigravity_control
        code, line = antigravity_control.name_command(args.what, model=args.model, who=args.who)
        print(line, file=sys.stderr if code else sys.stdout)
        return code
    if args.cmd in ('install', 'status'):
        from raspy_sessions import install
        return install.main(args.cmd, args.home, args.client)
    if args.cmd == 'fields':
        print(','.join(title_fields()) or 'none')
        return 0
    if args.cmd == 'guess':
        print(json.dumps(dict(zip(('purpose', 'area'), infer_purpose(args.text, args.branch)))))
        return 0
    if args.cmd == 'parse':
        parsed = parse(args.title)
        print(json.dumps(parsed))
        return 0 if parsed else 1
    issues = problems(args.title)
    if args.json:
        print(json.dumps({'ok': not issues, 'problems': issues}))
    else:
        for issue in issues:
            print(issue, file=sys.stderr)
    return 1 if issues else 0
