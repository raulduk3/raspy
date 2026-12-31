"""ai-account: the command of the account registry, and the launch guards every launcher shares.

These commands need a machine layer. This plugin holds the reader of the registry and the resolver. It holds
no registry, no sign-in command, no writer of the usage record and no launcher (README.md, `registry.needs`).
The reader, the resolver and the usage record are registry.py. Credentials are only in the root store, and only
the sign-in command of the machine layer touches them.

  ai-account list | status [--table|--json] | monitor
  ai-account options                       each harness, then each account that serves it (for a launch menu)
  ai-account resolve --provider P --client C [--account ID] [--who NAME] [--json] [--metered-ok]
  ai-account run --client claude|codex --model M [--account ID] [--cwd DIR] -- ARGS
                                           --model is necessary: this plugin has no model file
  ai-account select ID | select --clear [--provider P]
                                           the owner names an account for a provider: every
                                           launch through this user's resolver uses it or fails
  ai-account selected | status ID          (older verbs with a JSON result; selected = the resolver's choice)
  ai-account session                       the account of the Claude session that starts the
                                           command (its email); a launch with no named account
                                           uses it before the owner's selection

`run` starts the session through the launcher of the machine layer (`agent USER CWD -- ARGS`), which hands
the session its credential: no login lives in anyone's home. USER is RASPY_LAUNCH_USER, else the user
that runs the command. With no command `agent` on PATH, `run` refuses.
"""
import argparse
import getpass
import json
import os
from pathlib import Path
import shutil
import sys

from . import registry

# The user that the launcher starts a session as. Without the variable, the user that runs ai-account.
LAUNCH_USER = 'RASPY_LAUNCH_USER'
# The launcher of a machine layer: `agent USER CWD -- ARGS`. raspy does not hold it.
LAUNCHER = 'agent'


def launch_user(env=None):
    env = os.environ if env is None else env
    return env.get(LAUNCH_USER) or getpass.getuser()


def default_model(client):
    """A session with no named model is refused: this plugin has no model file. The caller names the model."""
    raise registry.Refused(f'no model is named for {client}; name the model with --model')

CONFLICTS = ('OPENAI_API_KEY', 'OPENAI_BASE_URL', 'CODEX_API_KEY', 'CODEX_ACCESS_TOKEN',
             'OPENAI_IDENTITY_TOKEN_FILE', 'OPENAI_FEDERATION_RULE_ID', 'CLAUDE_CODE_OAUTH_TOKEN',
             'CLAUDE_CODE_API_KEY_HELPER_TTL_MS', 'CLAUDE_CODE_SESSION_ACCESS_TOKEN',
             'CLAUDE_SECURESTORAGE_CONFIG_DIR')
# Any of these words in a native config file means a routing/authentication override.
FORBIDDEN_OVERRIDES = ('apiKeyHelper', 'ANTHROPIC_', 'CLAUDE_CODE_USE_', 'CLAUDE_CODE_OAUTH_TOKEN',
                       'model_provider', 'openai_base_url', 'base_url', 'env_key', 'http_headers',
                       'forced_login_method', 'forceLoginMethod', 'experimental_bearer_token')
CLIENT_PROVIDER = {'claude': 'anthropic', 'codex': 'openai'}


def selection_path():
    """The owner's named accounts, one per provider: a plain file in his own config, as
    `ai-account select` kept it before. Naming is never a fallback: a named account that
    cannot serve the launch makes it fail."""
    # The same place as raspy_rules.paths gives (variable RASPY_ACCOUNT_SELECTION, settings folder ~/.config/raspy),
    # with no import: the account commands must give their own message where the plugin rules is absent.
    return Path(os.environ.get('RASPY_ACCOUNT_SELECTION') or Path.home() / '.config/raspy/account-selection.json')


def selection():
    path = selection_path()
    if not path.exists():
        return {}
    data = json.loads(path.read_text())   # unreadable: refuse rather than launch unnamed
    if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
        raise ValueError(f'unreadable account selection: {path}')
    return data


# Claude Code gives each session it starts the email of its account, the desktop app included.
SESSION_EMAIL = 'CLAUDE_CODE_USER_EMAIL'


def session_account(provider, data=None, env=None):
    """The account of the Claude session that starts this launch: the Claude account of the
    registry whose expected or verified identity is the email of that session (owner, 2026-12-20:
    work that a desktop session starts uses the account of that session). None when the
    session gives no email or no account of the registry has it."""
    env = os.environ if env is None else env
    email = (env.get(SESSION_EMAIL) or '').strip().lower()
    if provider != 'anthropic' or not email:
        return None
    data = data or registry.load()
    for entry in data['accounts']:
        if entry['provider'] != provider or 'claude' not in entry['clients']:
            continue
        record = registry.signin(entry['id'], registry.credential_client(entry, 'claude')) or {}
        identities = {(entry.get('expected_identity') or '').strip().lower()}
        if record.get('verified'):
            identities.add((record.get('identity') or '').strip().lower())
        if email in identities:
            return entry['id']
    return None


def select(account=None, provider=None, clear=False):
    reg = registry.load()
    saved = selection()
    if clear:
        if provider:
            saved.pop(provider, None)
        else:
            saved = {}
    else:
        entry = registry.get(reg, account)
        verified = any(registry.signed_in(account, registry.credential_client(entry, c)) for c in entry['clients'])
        if not verified:
            raise registry.Refused(f'{account} is not signed in and verified; selection refused (sign in with the '
                                   f'sign-in command of the machine layer, for example `ol-login {account}`)')
        saved[entry['provider']] = account
    path = selection_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f'.{os.getpid()}')
    tmp.write_text(json.dumps(saved, indent=2, sort_keys=True) + '\n')
    os.replace(tmp, path)
    return saved


def _ids():
    try:
        return tuple(registry.ids(registry.load()))
    except (OSError, ValueError):
        return ()


IDS = _ids()


def runtime(account):
    """The native client of a subscription account, from its registry entry: codex for an
    account with a Codex client, claude otherwise. An id the registry does not know keeps
    the old reading of its name."""
    for entry in registry.load()['accounts']:
        if entry['id'] == account:
            return 'codex' if 'codex' in entry['clients'] else 'claude'
    return 'codex' if account.partition('-')[0] == 'openai' else 'claude'


# A Claude desktop session sets the default Anthropic address. A value equal to the
# provider's own default routes nowhere else, so it is no override (a launch menu of a machine layer drops it too).
DEFAULT_ADDRESSES = {'ANTHROPIC_BASE_URL': 'https://api.anthropic.com'}


def default_address(name, value):
    return DEFAULT_ADDRESSES.get(name) == (value or '').rstrip('/')


def conflicts(env):
    return sorted(k for k, v in env.items() if v and not default_address(k, v) and (k in CONFLICTS or
                  k.startswith(('ANTHROPIC_', 'CLAUDE_CODE_USE_'))))


def configuration_check(cwd, homes=()):
    """Refuse routing overrides in project or client config, without showing their values."""
    root = Path(cwd).resolve()
    paths = [Path(h) / name for h in homes for name in ('config.toml', 'settings.json')]
    for directory in [root, *root.parents]:
        paths.extend((directory / '.codex/config.toml', directory / '.claude/settings.json',
                      directory / '.claude/settings.local.json'))
    for path in paths:
        if path.is_file() and any(word in path.read_text(errors='replace') for word in FORBIDDEN_OVERRIDES):
            raise registry.Refused(f'{path} overrides authentication or the provider; review it first')


def load(path=None):
    """The registry as older callers read it: bindings by account, verified ones only."""
    if path and Path(path).is_file():
        try:
            old = json.loads(Path(path).read_text())
            if old.get('version') == 1:
                return old
        except ValueError:
            pass
    data = registry.load()
    bindings = {}
    for entry in data['accounts']:
        for client in entry['clients']:
            record = registry.signin(entry['id'], registry.credential_client(entry, client))
            if record and record.get('verified'):
                bindings[entry['id']] = {'expected_email': record.get('identity'), 'clients': entry['clients']}
    return {'version': 1, 'selected': None, 'bindings': bindings, 'registry': data}


def status(data, account, usage=False):
    """One account as older callers read it."""
    reg = data.get('registry') or registry.load()
    entry = registry.get(reg, account)
    client = registry.credential_client(entry, registry.first_client(entry))
    record = registry.signin(account, client) or {}
    reading = registry.reading(account)
    return {'id': account, 'runtime': runtime(account), 'provider': entry['provider'],
            'identity': ('verified' if record.get('identity_checked', record.get('identity')) else 'unchecked')
                        if record.get('verified') else 'unverified',
            'remaining_percent': registry.remaining(reading), 'quota': registry.describe(reading),
            'reason': record.get('note'), 'selected': selection().get(entry['provider']) == account}


def _resolve(args):
    data = registry.load()
    provider = args.provider or CLIENT_PROVIDER.get(args.client)
    if not provider:
        raise registry.Refused('name the provider: --provider')
    # An account named for this launch wins; then the account of the Claude session that
    # starts it; then the owner's saved name for the provider. Each one is used or the
    # launch fails: never substituted.
    followed = None if args.account else session_account(provider, data)
    named = args.account or followed or selection().get(provider)
    result = registry.resolve(data, provider, args.client, named, args.who,
                              metered_ok=getattr(args, 'metered_ok', False))
    if followed:
        result['reason'] = 'the account of the Claude session that starts it'
    elif not args.account and named:
        result['reason'] = 'selected by the owner (ai-account select)'
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(prog='ai-account', description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('list')
    st = sub.add_parser('status')
    st.add_argument('account', nargs='?')
    st.add_argument('--table', action='store_true')
    st.add_argument('--json', action='store_true')
    sub.add_parser('monitor').add_argument('--table', action='store_true')
    sub.add_parser('options', help='every harness, then each account that serves it, with billing and state')
    sub.add_parser('session', help='the account of the Claude session that starts this command, or nothing')
    sel = sub.add_parser('select')
    sel.add_argument('account', nargs='?')
    sel.add_argument('--clear', action='store_true')
    sel.add_argument('--provider')
    for name in ('resolve', 'selected', 'run'):
        p = sub.add_parser(name)
        p.add_argument('--provider')
        p.add_argument('--client', default='claude', choices=('claude', 'codex', 'pi', 'gh'))
        p.add_argument('--account')
        p.add_argument('--who')
        p.add_argument('--json', action='store_true')
        p.add_argument('--metered-ok', action='store_true',
                       help='a metered option, named, confirmed for this one launch')
        if name == 'run':
            p.add_argument('--model')
            p.add_argument('--cwd', type=Path, default=Path.cwd())
            p.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    try:
        if args.command == 'list':
            for entry in registry.load()['accounts']:
                print(f'{entry["id"]:<17}{entry["provider"]:<12}{entry["kind"]:<14}'
                      f'{",".join(entry["clients"]):<12}{"default" if entry.get("default") else ""}')
            return 0
        if args.command == 'session':
            account = session_account('anthropic')
            if account:
                print(account)
            return 0
        if args.command == 'options':
            print(json.dumps(registry.options(registry.load()), indent=2))
            return 0
        if args.command in ('status', 'monitor'):
            if getattr(args, 'account', None):
                print(json.dumps(status(load(), args.account), indent=2))
                return 0
            rows = registry.status(registry.load())
            print(json.dumps(rows, indent=2) if getattr(args, 'json', False) else registry.table(rows))
            return 0
        if args.command == 'select':
            if args.clear == bool(args.account):
                raise registry.Refused('name one account, or --clear [--provider P]')
            print(json.dumps({'selected': select(args.account, args.provider, args.clear)}, indent=2))
            return 0
        if args.command == 'selected':
            result = _resolve(args)
            print(json.dumps({'selected': result['account'], 'reason': result['reason']}))
            return 0
        if args.command == 'resolve':
            result = _resolve(args)
            print(json.dumps(result, indent=2) if args.json else result['account'])
            return 0
        # run: the launcher hands the credential; this only names the account and model.
        if args.client not in ('claude', 'codex'):
            raise registry.Refused('ai-account run starts claude or codex; a different client starts through the '
                                   'launcher of the machine layer (for example `ai-role` for a Pi role)')
        bad = conflicts(os.environ)
        if bad:
            raise registry.Refused('inherited provider settings would override the account: ' + ', '.join(bad))
        configuration_check(args.cwd)
        # The launcher resolves (and announces a switch) once; a named account is passed on.
        model = args.model or default_model(args.client)
        if not shutil.which(LAUNCHER):
            raise registry.Refused(f'no command `{LAUNCHER}` is on PATH: ai-account run only names the account and '
                                   'the model, and the launcher of a machine layer starts the client with its '
                                   'credential. ' + registry.needs())
        arguments = args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments
        env = {k: v for k, v in os.environ.items() if not default_address(k, v)}
        # For the launcher: RASPY_LAUNCH_MODEL and RASPY_LAUNCH_ACCOUNT, and the older names OL_MODEL and OL_ACCOUNT.
        env['RASPY_LAUNCH_MODEL'] = env['OL_MODEL'] = model
        env.pop('OL_ACCOUNT', None)
        env.pop('RASPY_LAUNCH_ACCOUNT', None)
        account = args.account or session_account(CLIENT_PROVIDER[args.client])
        if account:
            env['RASPY_LAUNCH_ACCOUNT'] = env['OL_ACCOUNT'] = account
            env['RASPY_SESSION_ACCOUNT'] = account
        # Naming context for hooks in the child session. See docs/session-naming.md.
        env['RASPY_SESSION_PROVIDER'] = 'openai' if args.client == 'codex' else 'anthropic'
        env['RASPY_SESSION_MODEL'] = model
        os.execvpe(LAUNCHER, [LAUNCHER, launch_user(env), str(args.cwd.resolve()), '--', *arguments], env)
    except registry.Refused as error:
        print(f'ai-account: {error}', file=sys.stderr)
        return 2
    except (OSError, ValueError) as error:
        print(f'ai-account: {error}', file=sys.stderr)
        return 2
    return 0
